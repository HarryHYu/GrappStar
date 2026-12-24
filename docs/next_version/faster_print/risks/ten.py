"""Every piece of the zip, of the spare dart pieces and of the launcher plates: how firmly it stands, how long and flat, its longest bridge. All CALCULATED from the files and the real program's G-code.
   python risks/ten.py       (BAMBU_STUDIO, BAMBU_WORK as in ../make_plates.py; about 4 minutes) writes ten.json and prints the plates by risk: fall + curl + bridge. The weights are GUESSED, see TEN_RISKIEST.md"""
import sys,os,json,re,glob,zipfile,collections,math; F=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+"/..")+"/"; sys.path[:0]=[F,F+"risks",F+"attack",F+"../../../base"]
import numpy as np, manifold3d as m3, trimesh, attack as A, risks as K; from attack import R,ROOT; from tools import print_only as O
def files():
    P=json.load(open(F+"print_these_next/list.json"))["plates"]; f=[("zip",F+"print_these_next/"+(p["folder"]+"/" if p["folder"] else "")+p["file"]) for p in P]
    f+=[("spare",x) for x in sorted(glob.glob(F+"spares/ready/*.3mf"))]+[("launcher",R.outer(j)) for j,_ in O.plates()]; return f
def one(q):
    k,f=q; r=A.cut(os.path.relpath(f,ROOT)); z=zipfile.ZipFile(f); c=json.loads(z.read("Metadata/project_settings.config")); m=z.read("Metadata/model_settings.config").decode(); own={}
    for o in re.findall(r'<object id="\d+">(.*?)</object>',m,re.S):
        h=o.split("<part")[0]; g=dict(re.findall(r'key="(\w+)" value="([^"]*)"',h)); own[g.get("name")]=g
    out=[]
    for n,v,t in R.read(f):
        T=trimesh.Trimesh(v,t,process=True); M=m3.Manifold(m3.Mesh(np.asarray(T.vertices,np.float32),np.asarray(T.faces,np.uint32))); s=M.slice(v[:,2].min()+.1); h=float(np.ptp(v[:,2])); g=own.get(n,{}); kind=g.get("brim_type",c["brim_type"]); w=0 if kind=="no_brim" else float(g.get("brim_width",c["brim_width"])); b=s.offset(w) if w else s
        p=np.vstack([np.asarray(x) for x in s.to_polygons()]); hull=trimesh.convex.hull_points(p) if False else p; L=max(np.ptp(p@np.array([math.cos(a),math.sin(a)])) for a in np.radians(range(0,180,5)))
        out.append(dict(group=k,file=os.path.basename(f),piece=n,plastic=c["filament_type"][0],minutes=round(r["h"]*60),high=round(h,1),foot=round(s.area()),hold=round(.1*K.mod(b)/h,1),long=round(float(L)),rim=w,bridge=(r.get("longest_bridge") or {}).get(n,0),overhang=(r.get("overhang_wall_mm") or {}).get(n,0),vol=round(M.volume()/1000,1),bends=round(float(K.D.bend(M,v.min(0),v.max(0),60. if c["filament_type"][0]=="TPU" else 2500.)),2) if h>25 else 0,warn=r["warnings"]))
    return out,{k:c.get(k) for k in("close_fan_the_first_x_layers","close_additional_fan_first_x_layers","initial_layer_speed","initial_layer_infill_speed","initial_layer_print_height","textured_plate_temp_initial_layer","filament_type","elefant_foot_compensation","brim_object_gap","additional_cooling_fan_speed")}
if __name__=="__main__":
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(3) as e: D=list(e.map(one,files()))
    X=[x for a,_ in D for x in a]; json.dump(X,open(F+"risks/ten.json","w"),indent=0)
    fall=lambda x: 10/max(x["hold"],.1)*(1 if x["high"]>12 else .4); curl=lambda x: x["long"]/100*(1 if x["rim"]==0 else .5)*min(1,x["high"]/5) if x["plastic"]!="TPU" and x["foot"]>1000 else 0; br=lambda x: max(0,(x["bridge"]-10)/20); P=collections.defaultdict(list)
    for x in X: P[x["group"],x["file"]].append(x)
    for s_,k,a,b,c in sorted(((max(map(fall,q))+max(map(curl,q))+max(map(br,q)),k,max(q,key=fall),max(q,key=curl),max(q,key=br)) for k,q in P.items()),key=lambda t:-t[0])[:25]: print(round(s_,1),*k,"| falls",a["piece"],a["hold"],"N",a["high"],"mm high, foot",a["foot"],"| curls",b["piece"],b["long"],"mm, rim",b["rim"],"| bridge",c["piece"],c["bridge"],"|",a["minutes"],"min")
