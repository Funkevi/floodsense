"""Single-scene engineering checks. Never promotes a model."""
from .paths import safe,digest
from .service import latest
from .pilot import names,require
import numpy as np, json,csv,uuid,hashlib
from shapely import from_wkt,Point,Polygon,LineString,contains_xy,union_all
from PIL import Image

def components(edges):
    adj={}
    for a,b in edges:
        adj.setdefault(a,set()).add(b)
        adj.setdefault(b,set()).add(a)
    remaining=set(adj)
    sizes=[]
    while remaining:
        todo=[remaining.pop()]
        size=0
        while todo:
            n=todo.pop()
            size+=1
            new=adj[n]&remaining
            remaining-=new
            todo.extend(new)
        sizes.append(size)
    return sorted(sizes,reverse=True)

def audit(d):
    roads={r['id']:LineString(r['xy']) for r in d['features'] if r['kind']=='road'}
    buildings={r['id']:Polygon(r['xy']) for r in d['features'] if r['kind']=='building'}
    labels={r['id']:r['status'] for r in d['features']}
    pieces=[]
    matches=[]
    with safe('data/raw/'+names[0]).open() as f:
        for row in csv.DictReader(f):
            if row['ImageId']+'.tif'!=names[3]:continue
            g=from_wkt(row['Wkt_Pix'])
            if row['Object']=='Road':
                pieces.append(g)
                key=min(roads,key=lambda k:g.difference(roads[k].buffer(.01)).length)
                error=g.difference(roads[key].buffer(.01)).length
            else:
                key=min(buildings,key=lambda k:g.hausdorff_distance(buildings[k]))
                error=g.hausdorff_distance(buildings[key])
            matches.append((key,row['Flooded'],labels[key],error,float(row['length_m']) if row['Object']=='Road' else None))
    edges=[(g.coords[0],g.coords[-1]) for g in pieces]
    split=[]
    for a,b in edges:
        mid=tuple((x+y)/2 for x,y in zip(a,b))
        split.extend([(a,mid),(mid,b)])
    require(len(components(split))==len(components(edges)),'seam')
    from collections import Counter
    summary=dict(rows=len(matches),ids=len(set(m[0] for m in matches)),max_error=max(x[3] for x in matches),crosswalk=dict(Counter(m[1]+'='+m[2] for m in matches)),components=components(edges),edges=len(edges),length=sum(m[-1] or 0 for m in matches))
    print(summary)
    return summary,matches,buildings

def run():
    d,asset=latest()
    for a in d['assets']:require(digest(safe(a['path']))==a['sha256'],'changed input')
    summary,matches,buildings=audit(d)

    require(summary['ids']==102 and summary['max_error']<1e-5,'crosswalk')
    require(summary['components']==[113,4],'topology change')
    # Train a tiny nonlinear RGB classifier on a single development group.
    # Pixel centres only. No post-event covariate or time ordering assumed.
    y,x=np.mgrid[0:1300:5,0:1300:5]
    labels=contains_xy(union_all(list(buildings.values())),x+.5,y+.5).reshape(-1,1).astype(float)
    rgb=np.asarray(Image.open(asset('before.png')))[y,x].reshape(-1,3)/255.
    require(np.isfinite(rgb).all() and 0<labels.sum()<len(labels),'input')
    rng=np.random.default_rng(37)
    weights=[rng.normal(0,.25,(3,8)),np.zeros(8),rng.normal(0,.25,(8,1)),np.zeros(1)]
    balance=np.where(labels,0.5/labels.mean(),0.5/(1-labels.mean()))
    def forward(params):
        a,b,c,e=params
        h=np.tanh(rgb@a+b)
        logits=h@c+e
        loss=np.mean(balance*(np.logaddexp(0,logits)-labels*logits))
        return h,logits,float(loss)
    def step(params):
        h,z,loss=forward(params)
        delta=balance*(1/(1+np.exp(-z))-labels)/len(labels)
        dh=(delta@params[2].T)*(1-h*h)
        gradients=[rgb.T@dh,dh.sum(0),h.T@delta,delta.sum(0)]
        require(all(np.isfinite(g).all() and np.linalg.norm(g)>0 for g in gradients),'gradient')
        return [w-.5*g for w,g in zip(params,gradients)]
    tag=uuid.uuid4().hex
    out=safe('reports/'+tag+'.partial')
    out.mkdir()
    initial=forward(weights)[2]
    for i in range(120):weights=step(weights)
    checkpoint=out/'building.npz'
    np.savez(checkpoint,*weights,steps=120,seed=37,run=d['run'],schema='rgb-building-v1')
    with np.load(checkpoint,allow_pickle=False) as saved:
        require(str(saved['run'])==d['run'] and str(saved['schema'])=='rgb-building-v1','checkpoint')
        restored=[saved['arr_'+str(i)] for i in range(4)]
    require(all(np.array_equal(a,b) for a,b in zip(step(weights),step(restored))),'resume')
    loss=forward(restored)[2]
    require(loss<initial,'no fit')
    with (out/'crosswalk.csv').open('w',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['asset_id','reference','source','geometry_residual','csv_m'])
        writer.writerows(matches)
    summary.update(parent=d['run'],stage='pre-building-development',seed=37,lr=.5,steps=120,samples=len(labels),positive=int(labels.sum()),initial=initial,loss=loss,resume=True,source=digest(safe('src/geoai/research.py')),outputs={p.name:digest(p) for p in out.iterdir()})
    (out/'audit.json').write_text(json.dumps(summary,indent=2))
    out.rename(safe('reports/'+tag))
    print(tag,initial,loss,len(labels),int(labels.sum()))
