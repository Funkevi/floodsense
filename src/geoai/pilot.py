from .paths import safe,digest
from .gis import export
import csv,json,uuid,datetime as dt,shutil
from collections import Counter
import rasterio as rio,numpy as np
from rasterio.warp import reproject,Resampling
from shapely.geometry import shape,box
from shapely.ops import transform,unary_union
from pyproj import Transformer
from PIL import Image,ImageDraw
tile='0_41_59'
area='Germany_Training_Public'
pre='10500500C4DD7000'
post='10500500E6DD3C00'
base='https://spacenet-dataset.s3.amazonaws.com/spacenet/SN8_floods/'+area+'/'
names=[area+'_reference.csv',area+'_label_image_mapping.csv',tile+'.geojson',pre+'_'+tile+'.tif',post+'_'+tile+'.tif']
def require(ok,reason):
    if not ok: raise ValueError(reason)
def status(properties):
    return {'yes':'flooded','no':'dry','obscured':'obscured'}.get(properties.get('flooded'),'unknown')
def unique(items):
    require(len(dict(items))==len(items),'duplicate key')
    return dict(items)
def build():
    config=safe('configs/pilot.yaml')
    hashes=json.loads(config.read_text(),object_pairs_hook=unique)
    require(set(hashes)==set(names),'inventory')
    require(shutil.disk_usage(safe('data')).free>200*1024**2,'disk')
    date=lambda t:dt.datetime.fromtimestamp(t,dt.timezone.utc).isoformat()
    files=[safe('data/raw/'+n) for n in names]
    assets=[]
    for n,p,folder in zip(names,files,['','','annotations/','PRE-event/','POST-event/']):
        require(digest(p)==hashes[n],'hash '+n)
        assets.append(dict(asset_id=n,url=base+folder+n,sha256=hashes[n],bytes=p.stat().st_size,path='data/raw/'+n,ingested=date(p.stat().st_ctime),acquired_at=None,precision='unavailable',vertical_datum=None))
    with files[1].open() as f: mapping=[r for r in csv.reader(f) if r[0]==names[2]]
    require(mapping==[[*names[2:],'']],'pair mismatch')
    labels=json.loads(files[2].read_bytes())
    require(labels['crs']['properties']['name'].endswith(':CRS84'),'missing CRS')
    run=uuid.uuid4().hex
    out=safe('runs/'+run+'.partial')
    out.mkdir(parents=True)
    with rio.open(files[3]) as a,rio.open(files[4]) as b:
        for d,asset in zip([a,b],assets[3:]):
            require(d.crs and d.crs.to_epsg()==4326 and [i.name for i in d.colorinterp]==['red','green','blue'] and d.dtypes==('uint8',)*3,'grid or bands')
            asset.update(crs='EPSG:4326',bounds=list(d.bounds),affine=list(d.transform)[:6],shape=list(d.shape),bands='RGB',units='DN',scale=d.scales,offset=d.offsets,nodata=d.nodata,sensor='Maxar RGB, instrument unverified')
        extent=box(*a.bounds)
        require(extent.intersects(box(*b.bounds)),'footprint')
        before=a.read()
        after=np.zeros_like(before)
        def warp(arr,target,method):
            reproject(arr,target,src_transform=b.transform,src_crs=b.crs,dst_transform=a.transform,dst_crs=a.crs,resampling=method,num_threads=1)
        warp(b.read(),after,Resampling.bilinear)
        mask=np.zeros(a.shape,np.uint8)
        warp(b.dataset_mask(),mask,Resampling.nearest)
        valid=(mask>0)&(a.dataset_mask()>0)
        Image.fromarray(valid.astype('uint8')*255).save(out/'valid.png')
        for name,arr in [('before',before),('after',after)]:
            Image.fromarray(arr.transpose(1,2,0)).save(out/(name+'.png'))
        inv=~a.transform
        project=Transformer.from_crs(4326,32632,always_xy=True).transform
        rows=[]
        for feat in labels['features']:
            p=feat['properties']
            g=shape(feat['geometry'])
            require(g.is_valid and extent.intersects(g) and p['image_id']==pre and p['location']==area,'source')
            road=g.geom_type=='LineString'
            require(bool(p['highway'])==road and bool(p['building'])!=road,'asset')
            points=list(g.coords if road else g.exterior.coords)
            m=transform(project,g)
            r=dict(id=p['id'],kind='road' if road else 'building',status=status(p),bridge=p['bridge'],level=p['layer'],review=bool(p['bridge']) or status(p) in ('unknown','obscured'),length_m=m.length if road else None,area_m2=None if road else m.area,xy=[inv*pt for pt in points])
            rows.append((r,m))
        require(len(set(r['id'] for r,g in rows))==len(rows),'duplicate feature')
        overlay=Image.new('RGBA',(a.width,a.height))
        draw=ImageDraw.Draw(overlay)
        for r,g in rows:
            draw.line(r['xy'],fill={'unknown':'#FF973D','dry':'#FFFFFF','flooded':'#66AEFF','obscured':'#BCD7FF'}[r['status']],width=5 if r['kind']=='road' else 2)
        Image.alpha_composite(Image.open(out/'after.png').convert('RGBA'),overlay).convert('RGB').resize((650,650)).save(out/'overlay.png')
        scale=[transform(project,extent).bounds[i+2]-transform(project,extent).bounds[i] for i in (0,1)]
    export(out/'exposure.gpkg',rows)
    roads=[(r,g) for r,g in rows if r['kind']=='road']
    length=lambda states:unary_union([g for r,g in roads if r['status'] in states]).length
    totals={k:length([k]) for k in ['flooded','dry','unknown','obscured']}
    total=length(totals)
    require(abs(sum(totals.values())-total)<0.001,'overlap conflict')
    counts=Counter(r['kind']+'_'+r['status'] for r,g in rows)
    doc=dict(schema=1,stage='inspect',run=run,event_id='SN8-DE-2021',tile=tile,source='SpaceNet Partners / Maxar',license='CC BY-SA 4.0',assets=assets,associations=[dict(pre=names[3],post=names[4],labels=names[2],chronology='provider order only')],config=digest(config),code={p.name:digest(p) for p in safe('src/geoai').glob('*.py')},model=None,counts=counts,road_m=totals,total_m=total,valid_pixels=int(valid.sum()),pixels=valid.size,extent_m=scale,features=[r for r,g in rows],checksums={p.name:digest(p) for p in out.iterdir()})
    (out/'event_manifest.json').write_text(json.dumps(doc,indent=2))
    out.rename(safe('runs/'+run))
    print(run,counts,totals,total,doc['valid_pixels'],valid.size)



