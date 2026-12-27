"""does any wire or cable run through something? Builds the scene as it stands in one picture and measures, in the machine's own millimetres, how deep every point of every wire sits in every other part.
  ~/gs_render/venv/bin/python -B check_wires.py bu3b_drop 0        shot and picture; no picture is made. Ends in their own plug or socket are meant to be inside."""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); shot, i = sys.argv[1], int(sys.argv[2]); flt = ""; sys.path[:0] = [os.path.dirname(HERE), HERE]; sys.argv = ["film.py", "render", shot]
import film,bpy,toon as K,gs_render as Rr,numpy as np,math; from mathutils import Vector,Matrix; from mathutils.bvhtree import BVHTree; film.load(); import film_build as FB
Rr.clean(); K._m.clear(); sc=Rr.setup(480,270,1,threads=2); fr=film.SHOTS[shot]['f'](dict(w=480,h=270)); fr(i); sc.frame_set(i+10); bpy.context.view_layer.update()
isw=lambda n:n in('el_av','el_red','el_blk') or 'wire' in n or n.startswith(('rope','dart_rope','drill_lead','dart_drill_lead','base_winch_line','line')) or 'lead' in n or 'cable' in n or 'cord' in n
dep=bpy.context.evaluated_depsgraph_get(); O=[o for o in bpy.data.objects if o.type=='MESH' and not o.hide_render and (o.name.startswith(('base_','el_','frame_','launch','winch','dart','d_','rope')) or isw(o.name))]
def under(o,name):
    while o: 
        if o.name==name: return True
        o=o.parent
    return False
O=[o for o in bpy.data.objects if o.type=='MESH' and not o.hide_render and under(o,'size')]
# into the launcher's own mm: parent of el_base
ref=next((o for o in bpy.data.objects if o.name.startswith('el_base')),None) if shot!='bu1b_dart' else next(o for o in bpy.data.objects if o.name=='dart_frame')
inv=ref.matrix_world.inverted(); M={}
for o in O:
    e=o.evaluated_get(dep); me=e.to_mesh(); 
    if not len(me.vertices): continue
    v=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',v); m=np.array(inv@o.matrix_world); v=v.reshape(-1,3)@m[:3,:3].T+m[:3,3]; v*=1000
    M[o.name]=(v,[tuple(p.vertices) for p in me.polygons])
print('SCALE base', [round(x) for x in (M.get(ref.name)[0].min(0))],[round(x) for x in M.get(ref.name)[0].max(0)])
W=[n for n in M if isw(n)]; print('WIRES',W); print('OTHERS',[ (n,[int(round(x)) for x in M[n][0].min(0)],[int(round(x)) for x in M[n][0].max(0)]) for n in M if not isw(n)] if flt=='list' else len(M)-len(W))
B={n:BVHTree.FromPolygons([tuple(x) for x in v],f) for n,(v,f) in M.items()}
D=[Vector((.31,.52,.795)).normalized(),Vector((-.63,.21,-.747)).normalized(),Vector((.11,-.93,.35)).normalized()]
def inside(b,p):
    c=0
    for d in D:
        k=0; q=p
        while k<200:
            h=b.ray_cast(q,d)
            if h[0] is None: break
            k+=1; q=h[0]+d*1e-3
        c+=k&1
    return c>=2
for n in W:
    v=M[n][0]; bad={}
    for m_ in M:
        if m_==n: continue
        w=M[m_][0]; lo,hi=w.min(0)-1,w.max(0)+1; k=np.where(((v>lo)&(v<hi)).all(1))[0]
        for j in k:
            p=Vector(v[j]); h=B[m_].find_nearest(p)
            if h[0] is not None and inside(B[m_],p): bad.setdefault(m_,[]).append((h[3],j))
    print('WIRE',n,len(v),'verts', '; '.join('%s: %d verts, deepest %.1f mm at (%d %d %d)'%(m_,len(l),max(l)[0],*v[max(l)[1]]) for m_,l in sorted(bad.items(),key=lambda x:-max(x[1])[0]) if max(l)[0]>.15) or 'clean')
for n in ('el_av','el_av_end','el_red','el_blk'):
    if n not in M: continue
    v=M[n][0]; rad={'el_av':2.0,'el_av_end':3.1}.get(n); c=v.reshape(-1,10,3).mean(1) if len(v)%10==0 else None
    if c is None or rad is None: continue
    row=[]
    for q in c:
        best=min(((B[m].find_nearest(Vector(q))[3] or 9e9,m) for m in M if m not in(n,'el_av','el_av_end')),key=lambda x:x[0]); row.append((best[0]-rad,best[1],q))
    print('WIRE CLEAR',n,'smallest gap %.2f to %s at (%d %d %d)'%(min(row,key=lambda x:x[0])[:2]+tuple(min(row,key=lambda x:x[0])[2])),' '.join('%.0f,%.0f,%.0f:%.1f %s;'%(*q,g,m.replace('base_','')) for g,m,q in row[::4]))
