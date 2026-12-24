import sqlite3,struct,ctypes as c,sys
from pathlib import Path
import shapely
from pyproj import CRS

def export(path,rows):
    db=sqlite3.connect(path)
    db.executescript("""
    PRAGMA application_id=1196444487;
    PRAGMA user_version=10300;
    CREATE TABLE gpkg_spatial_ref_sys(srs_name TEXT NOT NULL,srs_id INTEGER PRIMARY KEY,organization TEXT NOT NULL,organization_coordsys_id INTEGER NOT NULL,definition TEXT NOT NULL,description TEXT);
    CREATE TABLE gpkg_contents(table_name TEXT PRIMARY KEY,data_type TEXT NOT NULL,identifier TEXT UNIQUE,description TEXT DEFAULT '',last_change DATETIME NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')),min_x DOUBLE,min_y DOUBLE,max_x DOUBLE,max_y DOUBLE,srs_id INTEGER REFERENCES gpkg_spatial_ref_sys);
    CREATE TABLE gpkg_geometry_columns(table_name TEXT REFERENCES gpkg_contents,column_name TEXT NOT NULL,geometry_type_name TEXT NOT NULL,srs_id INTEGER NOT NULL REFERENCES gpkg_spatial_ref_sys,z TINYINT NOT NULL,m TINYINT NOT NULL,PRIMARY KEY(table_name,column_name));
    CREATE TABLE exposure(fid INTEGER PRIMARY KEY,asset_id TEXT UNIQUE NOT NULL,kind TEXT,status TEXT,bridge TEXT,level TEXT,length_m REAL,area_m2 REAL,geom BLOB NOT NULL);
    """)
    for code in [-1,0,4326,32632]:
        crs=CRS.from_epsg(code) if code>0 else None
        db.execute("INSERT INTO gpkg_spatial_ref_sys VALUES(?,?,?,?,?,NULL)",(crs.name if crs else 'Undefined '+str(code),code,'EPSG' if crs else 'NONE',code,crs.to_wkt('WKT1_GDAL') if crs else 'undefined'))
    bounds=shapely.total_bounds([g for r,g in rows])
    db.execute("INSERT INTO gpkg_contents(table_name,data_type,identifier,min_x,min_y,max_x,max_y,srs_id) VALUES('exposure','features','exposure',?,?,?,?,32632)",tuple(bounds))
    db.execute("INSERT INTO gpkg_geometry_columns VALUES('exposure','geom','GEOMETRY',32632,0,0)")
    for r,g in rows:
        db.execute('INSERT INTO exposure VALUES(NULL,?,?,?,?,?,?,?,?)',(*[r[k] for k in ('id','kind','status','bridge','level','length_m','area_m2')],b'GP\0\1'+struct.pack('<i',32632)+g.wkb))
    db.commit()
    check(db.execute('PRAGMA integrity_check').fetchone()==('ok',))
    db.close()
    # Independent GDAL driver read through the bundled C API
    dll=c.CDLL(str(next((Path(sys.executable).parent/'packages/rasterio.libs').glob('gdal-*.dll'))))
    P,I,S=c.c_void_p,c.c_int,c.c_char_p
    def api(name,out,*args):
        fn=getattr(dll,name)
        fn.restype,fn.argtypes=out,args
        return fn
    api('GDALAllRegister',None)()
    ds=api('GDALOpenEx',P,S,I,P,P,P)(str(path).encode(),4,None,None,None)
    check(ds)
    try:
        layer=api('GDALDatasetGetLayer',P,P,I)(ds,0)
        check(layer and api('OGR_L_GetFeatureCount',c.c_longlong,P,I)(layer,1)==len(rows))
        srs=api('OGR_L_GetSpatialRef',P,P)(layer)
        check(srs and api('OSRGetAuthorityCode',S,P,S)(srs,None)==b'32632')
        for r,g in rows:
            f=api('OGR_L_GetNextFeature',P,P)(layer)
            check(f and api('OGR_F_GetFieldAsString',S,P,I)(f,0).decode()==r['id'])
            geom=api('OGR_F_GetGeometryRef',P,P)(f)
            metric='OGR_G_Length' if r['kind']=='road' else 'OGR_G_Area'
            check(geom and abs(api(metric,c.c_double,P)(geom)-(r['length_m'] or r['area_m2']))<1e-5)
            api('OGR_F_Destroy',None,P)(f)
    finally: api('GDALClose',I,P)(ds)
def check(ok):
    if not ok: raise ValueError('GIS verification failed')

