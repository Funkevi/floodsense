from geoai.paths import safe
from PIL import Image, ImageDraw
im=Image.new("RGBA",(256,256),"#071A33")
pen=ImageDraw.Draw(im)
for y in [74,132,190]:
    pen.line([(20,y),(84,y-36),(172,y),(236,y-36)],"#90C5FF",18,joint="curve")
for y in range(18,238,43):
    pen.line([(128,y),(128,y+23)],"#FF973D",18)
im.save(safe("web/FloodSense.ico"),sizes=[(s,s) for s in [16,32,48,64,128,256]])
