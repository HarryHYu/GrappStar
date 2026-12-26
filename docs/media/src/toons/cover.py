# The cover picture for YouTube (1280 x 720): one picture of the Moon scene, closer, with one line.
# Use: python cover.py OUT.jpg   (needs the parts of mo5_far, see join.py fetch)
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import join
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
n=415; a,b,p=max((q for q in join.parts('mo5_far') if q[0]<=n<=q[1]), key=lambda q: q[0])
im=next(Image.fromarray(x) for j,x in enumerate(join.read(p)) if a+j==n)
w=1410; h=w*9//16; x0,y0=245,60; im=im.crop((x0,y0,x0+w,y0+h)).resize((1280,720),Image.LANCZOS); im=ImageEnhance.Brightness(im).enhance(1.18); im=ImageEnhance.Contrast(im).enhance(1.08); im=ImageEnhance.Color(im).enhance(1.15)
d=ImageDraw.Draw(im); B='/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'
for t,y,s,c in (("AN ANCHOR",330,86,(255,255,255)),("THAT THROWS",424,72,(255,255,255)),("ITSELF",502,128,(255,122,40))): d.text((44,y),t,font=ImageFont.truetype(B,s),fill=c,stroke_width=8,stroke_fill=(0,0,0))
d.text((46,672),"Computer animation",font=ImageFont.truetype(B,22),fill=(225,225,225),stroke_width=2,stroke_fill=(0,0,0))
im.save(sys.argv[1], quality=93)
