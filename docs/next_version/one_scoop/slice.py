"""Makes middle_scoop_PLA.3mf with all settings and slices it with the real Bambu Studio (BAMBU_STUDIO as in base/tools/ready_to_print.py).  python slice.py"""
import os,sys,json,tempfile,zipfile
from scoop_cad import *
H=os.path.dirname(os.path.abspath(__file__)); R=os.path.abspath(H+'/../../..'); sys.path.insert(0,R+'/base'); from tools import ready_to_print as T
p=par(); m,_=piece(p); c=(m.bounds[0]+m.bounds[1])/2; m.apply_translation([128-c[0],128-c[1],-m.bounds[0][2]]); m.export(H+'/middle_scoop.stl')
with tempfile.TemporaryDirectory(dir=R) as d:
    f=d+'/middle_scoop_PLA.3mf'; T.write(f,[('middle_scoop',m.vertices,m.faces)],None)
    with zipfile.ZipFile(f,'a') as z: z.writestr('Metadata/model_settings.config','<config><object id="2"><metadata key="name" value="middle_scoop"/></object></config>')
    j=T.Job(os.path.relpath(f,R),'PLA',brim='plate',brim_mm=8.,walls=4,infill=100,out=os.path.relpath(H,R)); T.make(j); r=T.check(j,pictures=H+'/img')
print({k:r.get(k) for k in ('time_h','grams','printed_box','brim','filled','supports','on_the_plate_mm2','warnings','notes','bad','program')}); json.dump(r,open(H+'/slicer.json','w'),indent=1)
