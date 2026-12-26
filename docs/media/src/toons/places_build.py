# places of parts that the stored marks do not have -> over_build_places.json {picture: {name: [x, y], name.l/.t/.r/.b}}
import sys,json; T,out=sys.argv[1:3]; sys.path[:0]=[T,T+'/toons']; sys.argv=['film.py','render','bu1b_dart']
import film,bpy,toon as K,gs_render as Rr,numpy as np; from mathutils import Vector; from bpy_extras.object_utils import world_to_camera_view as wc; film.load()
Rr.clean(); K._m.clear(); sc=Rr.setup(1920,1080,1,threads=2); fr=film.SHOTS['bu1b_dart']['f'](dict(w=1920,h=1080)); cam=sc.camera; R={}
J=dict(clamps='dart_cell_pad_1',clamps2='dart_cell_pad_2',drv='dart_drv8833_1',drv2='dart_drv8833_2',drm='dart_drill_leg_L_motor',drm2='dart_drill_leg_R_motor',plug='dart_jst_plug',wifi='dart_xiao_antenna')
at={}
def seen(o):
    c=cam.matrix_world.translation; dep=bpy.context.evaluated_depsgraph_get(); r=[]
    for v in list(o.data.vertices):
        p=o.matrix_world@v.co; h=sc.ray_cast(dep,c,(p-c).normalized(),distance=(p-c).length*1.02)
        if h[0] and h[4].name==o.name: r.append(v.co[:])
    return np.array(r)
fr(600); sc.frame_set(610)
for q in bpy.data.objects: q.hide_viewport=q.hide_render
bpy.context.view_layer.update(); s=seen(bpy.data.objects[J['plug']]); print('plug seen',len(s),s.min(0),s.max(0)); at['plug']=Vector((s.min(0)+s.max(0))/2)
for q in bpy.data.objects: q.hide_viewport=False
for a,b,ks in ((118,182,('clamps','clamps2')),(358,418,('drv','drv2')),(425,500,('drm','drm2')),(214,286,('wifi',)),(572,634,('plug',))):
    for i in range(a,b):
        fr(i); sc.frame_set(i+10); bpy.context.view_layer.update(); r=R.setdefault(str(i),{})
        for k in ks:
            o=bpy.data.objects[J[k]]; v=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',v); v=v.reshape(-1,3); P=np.array([(lambda s:(s.x,1-s.y))(wc(sc,cam,o.matrix_world@Vector(x))) for x in v[::max(1,len(v)//300)]])
            s=wc(sc,cam,o.matrix_world@(at.get(k) or Vector((v.min(0)+v.max(0))/2))); f=lambda x:round(float(x),4)
            r[k]=[f(s.x),f(1-s.y)]
            for q,z in (('l',0),('r',1)): j=(np.argmin if q=='l' else np.argmax)(P[:,0]); r[k+'.'+q]=[f(P[j,0]),f(P[j,1])]
            for q in 'tb': j=(np.argmin if q=='t' else np.argmax)(P[:,1]); r[k+'.'+q]=[f(P[j,0]),f(P[j,1])]
json.dump(R,open(out,'w'),separators=(',',':')); print(R['600'],R['120']['clamps'],R['480']['drm'],R['480']['drm2'])
