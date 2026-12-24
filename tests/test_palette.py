import re,unittest
from geoai.paths import safe

def contrast(a,b):
    def luminance(h):
        rgb=[int(h[i:i+2],16)/255 for i in (1,3,5)]
        return .05+sum(w*(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4) for w,v in zip((.2126,.7152,.0722),rgb))
    x,y=sorted(map(luminance,(a,b)))
    return y/x

class Palette(unittest.TestCase):
    def test_tokens(self):
        rows=safe('web/style.css').read_text().splitlines()
        palettes=[dict(re.findall(r'--([a-z]+):(#[a-fA-F0-9]{6})',r)) for r in rows[:3]]
        self.assertEqual(palettes[1],palettes[2])
        for p in palettes[:2]:
            for a,b in [('on','primary'),('text','hover'),('error','surface'),('muted','bg'),('text','surface'),('primary','surface'),('muted','surface')]:
                self.assertGreaterEqual(contrast(p[a],p[b]),4.5,(a,b))
            for a in ('focus','line','map','orange'):
                for b in ('surface','bg'):
                    self.assertGreaterEqual(contrast(p[a],p[b]),3,(a,b))
            print('primary %.2f status %.2f focus %.2f'%(contrast(p['primary'],p['on']),contrast(p['error'],p['surface']),contrast(p['focus'],p['bg'])))
    def test_header_and_overlay(self):
        for color in ['#FF973D','#66AEFF','#FFFFFF']:
            self.assertGreaterEqual(contrast(color,'#071A33'),4.5)
        self.assertGreaterEqual(contrast('#FFFFFF','#285174'),4.5)
        self.assertGreaterEqual(contrast('#FF973D','#132e4e'),3)
