import unittest,json,urllib.request as web,urllib.error,uuid
from geoai.paths import safe,digest
from geoai.service import latest,server,review,theme
from geoai.pilot import status,unique
from shapely.geometry import shape
from shapely.ops import unary_union,linemerge,substring
class Germany(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d,cls.path=latest()
        cls.raw=json.loads(safe('data/raw/0_41_59.geojson').read_bytes())['features']
    def test_G0_paths(self):
        for path in (r'C:\temp',r'\\remote\x','../data','data/raw:other','CON','a/../b','..','D:/other','foo.'):
            with self.assertRaises(ValueError):safe(path)
    def test_01_assets(self):
        for a in self.d['assets']:
            self.assertEqual(digest(safe(a['path'])),a['sha256'])
            self.assertIsNone(a['acquired_at'])
        self.assertEqual(self.d['associations'][0]['chronology'],'provider order only')
        with self.assertRaises(ValueError):unique([('tile',1),('tile',1)])
    def test_02_unknown(self):
        p=dict(next(i['properties'] for i in self.raw if i['properties']['highway'] and i['properties']['flooded']=='yes'))
        self.assertEqual(status(p),'flooded')
        del p['flooded']
        self.assertEqual(status(p),'unknown')
    def test_05_bridge(self):
        bridge=[r for r in self.d['features'] if r['bridge']=='yes']
        self.assertEqual(len(bridge),1)
        self.assertTrue(bridge[0]['review'])
        self.assertEqual(bridge[0]['status'],'unknown')
        self.assertNotIn('closed',bridge[0])
    def test_05_seam(self):
        line=shape(self.raw[0]['geometry'])
        parts=[substring(line,0,.5,normalized=True),substring(line,.5,1,normalized=True)]
        merged=linemerge(unary_union(parts+parts))
        self.assertEqual(merged.geom_type,'LineString')
        self.assertAlmostEqual(merged.length,line.length,10)
        self.assertLess(abs(sum(self.d['road_m'].values())-self.d['total_m']),.001)
        ids={i['properties']['id'] for i in self.raw*2 if i['properties']['building']}
        self.assertEqual(len(ids),len([r for r in self.d['features'] if r['kind']=='building']))
    def test_06_exports(self):
        for n,h in self.d['checksums'].items(): self.assertEqual(digest(type(self).path(n)),h)
        self.assertEqual(len(self.d['features']),102)
    def test_G6_notes(self):
        r=next(x for x in self.d['features'] if x['bridge'])
        change=dict(id=r['id'],v=0,note=r['status'])
        run=self.d['run']
        file='test-'+uuid.uuid4().hex+'.db'
        review(run,change,file)
        self.assertEqual(review(run,None,file)[0]['note'],r['status'])
        with self.assertRaises(ValueError):review(run,change,file)
        self.assertEqual(review(run,dict(change,v=1,note='[withdrawn]'),file)[0]['v'],2)
    def test_G6_service(self):
        http,url=server()
        client=web.build_opener(web.ProxyHandler({}))
        try:
            self.assertEqual(json.load(client.open(url+'event'))['run'],self.d['run'])
            self.assertIn(theme().encode(),client.open(url).read())
            for n in ['app.js','theme.js','style.css','HOW_TO_USE.md','before.png','after.png','reviews']:
                self.assertTrue(client.open(url+n).read())
            with self.assertRaises(urllib.error.HTTPError):client.open(url+'../config')
            with self.assertRaises(urllib.error.HTTPError):client.open(web.Request(url+'theme',data=b'dark',headers={'Origin':'null'}))
        finally:http.shutdown();http.server_close()

