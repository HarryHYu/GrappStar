"""Two short versions of the map, level sand only: what_works.png (film, 1920 x 1080, lowest 170 px and top left 900 x 120 px empty) and map-ways.webp (website, readable 360 px wide).  python small.py"""
import os; from PIL import Image, ImageDraw, ImageFont; import matplotlib.font_manager as fm
H = os.path.dirname(os.path.abspath(__file__)); FB, FR = (fm.findfont(fm.FontProperties(family='Liberation Sans', weight=w)) for w in ('bold', 'normal')); INK = '#191919'; EDGE = '#2370cd'
M = [2, 3, 5, 7, 10, 15, 20]; ROWS = [('Stuck,\nwheels dead', [(0, 7, 'Nothing of ours', '#2370cd', 'white')]), ('Stuck,\nwheels turn', [(0, 3, 'Throw a scoop\nby our sums it holds after\nonly 12 to 17 of 100 throws', 'white', INK), (3, 7, 'Helper rover', 'white', INK)]), ('Not stuck\nyet', [(0, 7, 'Drive back', '#0e3d7e', 'white')])]
def dashed(d, b, w):
    x0, y0, x1, y1 = b; s = 5*w
    for x in range(int(x0), int(x1), 2*s): [d.line((x, y, min(x+s, x1), y), fill=EDGE, width=w) for y in (y0, y1)]
    for y in range(int(y0), int(y1), 2*s): [d.line((x, y, x, min(y+s, y1)), fill=EDGE, width=w) for x in (x0, x1)]
def make(size, box, left, big, side, out, foot=None, marks=(0, 2, 6)):
    im = Image.new('RGB', size, 'white'); d = ImageDraw.Draw(im); X0, Y0, X1, Y1 = box; X0 += left; F = lambda p, s: ImageFont.truetype(p, s); h = (Y1-Y0-side*1.6)/3; c = (X1-X0)/7
    for i, (nm, cells) in enumerate(ROWS):
        y = Y0+i*h; d.multiline_text((X0-22, y+h/2), nm, font=F(FB, side), fill=INK, anchor='rm', align='right', spacing=6)
        for a, b, t, fc, ink in cells:
            q = (X0+a*c+5, y+6, X0+b*c-5, y+h-6); d.rectangle(q, fill=fc); dashed(d, q, 4) if fc == 'white' else None; f = big
            t, _, less = t.partition('\n'); g = min(side, int(h*(.2 if size[0] > size[1] else .155))); f = min(f, int(h*.33)) if less else f; less = less if size[0] > size[1] else 'our sums: holds\nafter only 12 to\n17 of 100 throws' if less else ''                   # less: smaller words under the big ones
            while d.textlength(t, font=F(FB, f)) > (b-a)*c-26: f -= 2
            while less and max(d.textlength(x, font=F(FR, g)) for x in less.split('\n')) > (b-a)*c-30: g -= 1
            d.text(((q[0]+q[2])/2, y+h*(.25 if less else .5)), t, font=F(FB, f), fill=ink, anchor='mm'); print(out, t, f, less and g, 'px')
            if less: d.multiline_text(((q[0]+q[2])/2, y+h*(.68 if size[0] > size[1] else .66)), less, font=F(FR, g), fill=ink, anchor='mm', align='center', spacing=g*.25)
    [d.text((X0+(k+.5)*c, Y1-side*.7), f'{M[k]} kg', font=F(FR, side), fill=INK, anchor='mm') for k in marks]
    if foot: [d.text((box[0]+10, Y1+30+k*(side+12)), t, font=F(FR, side-4), fill='#555555') for k, t in enumerate(foot)]
    im.save(H+'/'+out, **(dict(quality=88) if out.endswith('webp') else {}))
make((1920, 1080), (50, 140, 1880, 895), 400, 84, 58, 'what_works.png')
make((1080, 1180), (10, 20, 1070, 930), 270, 62, 42, 'map-ways.webp', ['Level, dry sand, nobody near. Blue: we are fairly sure.', 'Dashed: rests on a guess, the wheel test decides.', 'Helper rover: about as heavy as the stuck one.'])
