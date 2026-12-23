"""Makes middle_scoop_PLA.3mf with all settings and slices it with the real Bambu Studio (BAMBU_STUDIO as in base/tools/ready_to_print.py).  python slice.py"""
import os,sys,json,tempfile,zipfile
from scoop_cad import *
H=os.path.dirname(os.path.abspath(__file__)); R=os.path.abspath(H+'/../../..'); sys.path.insert(0,R+'/base'); from tools import ready_to_print as T
res={}
SET=(('middle_scoop',.8125),('quick_scoop',.47)) if 'small' not in sys.argv else (('scoop_3kg_rover',.60),('scoop_5kg_rover',.70))      # python slice.py small
for name,s in SET:
    p=par(s,keelx=1.5 if 'rover' in name else 1.); m,_=piece(p); c=(m.bounds[0]+m.bounds[1])/2; m.apply_translation([128-c[0],128-c[1],-m.bounds[0][2]]); m.export(f'{H}/{name}.stl')
    with tempfile.TemporaryDirectory(dir=R) as d:
        f=f'{d}/{name}_PLA.3mf'; T.write(f,[(name,m.vertices,m.faces)],None)
        with zipfile.ZipFile(f,'a') as z: z.writestr('Metadata/model_settings.config',f'<config><object id="2"><metadata key="name" value="{name}"/></object></config>')
        j=T.Job(os.path.relpath(f,R),'PLA',brim='plate',brim_mm=8.,walls=4 if s>.5 else 2,infill=100,out=os.path.relpath(H,R),more={} if s>.5 else {'layer_height':'0.28'}); T.make(j); r=T.check(j,pictures=H+'/img')
    res[name]=r; print(name,{k:r.get(k) for k in ('time_h','grams','printed_box','brim','on_the_plate_mm2','filled','supports','warnings','notes','bad','program')})
json.dump(res,open(H+('/slicer_small.json' if 'small' in sys.argv else '/slicer.json'),'w'),indent=1)
