from geoai.paths import safe,digest
from PIL import Image
import numpy as np
for name,bg in [('overview',(255,255,255)),('dark',(7,26,51))]:
    a=np.asarray(Image.open(safe('docs/images/'+name+'.png')).convert('RGB'))
    assert (a==bg).all(2).sum()>5000
    print(name,a.shape)
    if name=='overview':light=a
    else:
        # Interior of the two source panels at this workstation's 125% scaling.
        assert a.shape==light.shape
        for x in (90,680):
            crop=np.s_[410:870,x:x+420]
            print('identical RGB fraction',float((a[crop]==light[crop]).all(2).mean()))
for n in ['web/app.js','web/style.css','web/index.html','web/FloodSense.ico','GeoRescueAI.exe']:
    assert digest(safe('dist/windows/GeoRescueAI/'+n))==digest(safe('installed/FloodSense-0.1.5/'+n))
    if n.startswith('web'):assert digest(safe(n))==digest(safe('dist/windows/GeoRescueAI/'+n))

