"""Audit the public reference graph without interpreting it as observed access."""
import csv,json,uuid
from datetime import datetime

from shapely import from_wkt,LineString,union_all

from pyproj import Transformer
from affine import Affine
from .paths import safe,digest
from .pilot import names,require
from .service import latest
from .research import components

def chronology(pre, post, cutoff):
    if not pre or not post:
        return 'missing acquisition time'
    if not cutoff:
        return 'missing review cutoff'
    values = (pre, post, cutoff)
    if not all(isinstance(value, str) for value in values):
        return 'invalid timestamp'
    try:
        pre_time, post_time, cutoff_time = (datetime.fromisoformat(value) for value in values)
    except ValueError:
        return 'invalid timestamp'
    if any(t.utcoffset() is None for t in (pre_time, post_time, cutoff_time)):
        return 'timezone missing'
    if post_time <= pre_time:
        return 'invalid order'
    return 'eligible' if post_time <= cutoff_time else 'future excluded'


def partitions(nodes,edges):
    parent={n:n for n in nodes}
    def root(x):
        while parent[x]!=x:
            parent[x]=parent[parent[x]]
            x=parent[x]
        return x
    for a,b in edges:parent[root(a)]=root(b)
    groups={}
    for n in nodes:groups.setdefault(root(n),set()).add(n)
    return set(map(frozenset,groups.values()))

def count(groups):return sum(len(g)*(len(g)-1)//2 for g in groups)

def inspect():
    d,_=latest()
    for a in d['assets']:require(digest(safe(a['path']))==a['sha256'],'changed source')
    aff=Affine(*d['assets'][3]['affine'])
    project=Transformer.from_crs(4326,32632,always_xy=True).transform
    def metric(points):return LineString([project(*(aff@pt)) for pt in points])
    with safe('data/raw/'+names[0]).open() as f:
        rows=[r for r in csv.DictReader(f) if r['ImageId']+'.tif'==names[3] and r['Object']=='Road']
    edges=[tuple(from_wkt(r['Wkt_Pix']).coords) for r in rows]
    nodes=set().union(*edges)
    require(len(nodes)==117 and len(set(map(frozenset,edges)))==115,'topology')
    groups=partitions(nodes,edges)
    require(sorted(map(len,groups),reverse=True)==components(edges)==[113,4],'components')
    base=count(groups)
    results=[]
    for i,(a,b) in enumerate(edges):
        remaining=edges[:i]+edges[i+1:]
        cut=partitions(nodes,remaining)
        require(len(cut)==3 and count(cut)<base,'edge deletion')
        mid=tuple((x+y)/2 for x,y in zip(a,b))
        split=partitions(nodes|{mid},remaining+[(a,mid),(mid,b)])
        require({s&nodes for s in split}==groups,'seam')
        results.append(dict(segment=i,disconnected_endpoint_pairs=base-count(cut)))
    ref=union_all([metric(e) for e in edges])
    original=union_all([metric(r['xy']) for r in d['features'] if r['kind']=='road'])
    require(abs(ref.length-original.length)<.001,'geometry mismatch')
    pre,post=d['assets'][3:]
    return dict(run=d['run'],nodes=len(nodes),segments=len(edges),components=components(edges),connected_pairs=base,source_m=original.length,reprojected_csv_m=ref.length,published_csv_m=sum(float(r['length_m']) for r in rows),chronology=chronology(pre['acquired_at'],post['acquired_at'],None),method='Undirected exact endpoints. No closure or facility evidence.',cuts=results,code=digest(safe('src/geoai/network.py')))

def publish():
    result=inspect()
    name='reports/network-'+uuid.uuid4().hex
    temp=safe(name+'.partial')
    temp.write_text(json.dumps(result,indent=2))
    temp.rename(safe(name+'.json'))
    print(name,{k:v for k,v in result.items() if k!='cuts'})


