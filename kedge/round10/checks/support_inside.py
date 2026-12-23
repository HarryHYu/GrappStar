"""slices one part (prusa-slicer, 0.2 layers, 100 %, tree supports from the bed only, threshold 30 deg, bridges get support too: what a default
slicer setting does) and says how much support material lies in the places that are hard to clean.
   python support_inside.py OUT_FOLDER PART        writes slices/<folder>_<part>.gcode      env BR=1: "no support under bridges" switched on"""
import sys, os, json, re, math, subprocess, numpy as np, trimesh
HERE=os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode=True
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","..")+"/../base")
from tools import stage_kit as K
from trimesh.transformations import rotation_matrix as RM
X,Y=[1,0,0],[0,1,0]
ORI={"frame":np.eye(4),"drill_leg_L":RM(math.pi/2,X),"drill_leg_R":RM(-math.pi/2,X),"drill_leg_L_auger":RM(-math.pi/2,Y),"drill_leg_R_auger":RM(-math.pi/2,Y),"righting_leg":RM(math.pi,X),"leg_carrier":np.eye(4),"tail_plate":RM(-math.pi/2,Y)}
def cut(out,n,dst):
    z=np.load(os.path.join(out,n+".npz")); m=trimesh.Trimesh(z["v"],z["f"],process=False); m.apply_transform(ORI[n]); lo,hi=m.bounds
    T=np.eye(4); T[:3,3]=[128-(lo[0]+hi[0])/2,128-(lo[1]+hi[1])/2,-lo[2]]; m.apply_transform(T); M=T@ORI[n]; m.export(dst+".stl")
    cfg=dict(K.SLICE_CFG,**K.MATERIAL["PLA"]); cfg.update(fill_density="100%",fill_pattern="rectilinear",perimeters=2,perimeter_generator="arachne",bottom_solid_layers=3,solid_infill_below_area=15,
        extrusion_width=0.45,external_perimeter_extrusion_width=0.42,perimeter_extrusion_width=0.45,infill_extrusion_width=0.45,solid_infill_extrusion_width=0.42,top_infill_extrusion_width=0.42,first_layer_extrusion_width=0.5,
        elefant_foot_compensation=0.15,seam_position="aligned",support_material=1,support_material_auto=1,support_material_buildplate_only=1,support_material_style="organic",support_material_threshold=30,
        dont_support_bridges=int(os.environ.get("BR","0")),support_material_contact_distance=0.2,support_material_xy_spacing=0.35,support_material_interface_layers=2,infill_overlap="15%",brim_width=8,brim_type="outer_only")
    open(dst+".ini","w").write("\n".join("%s = %s"%kv for kv in cfg.items())+"\n")
    r=subprocess.run(["nice","-n","10","taskset","-c","3","prusa-slicer","-g","--load",dst+".ini","--dont-arrange","--output",dst+".gcode",dst+".stl"],capture_output=True,text=True)
    if not os.path.exists(dst+".gcode"): sys.exit((r.stdout+r.stderr)[-800:])
    return M
def support(gcode,M):
    out=[]; typ=""; z=x=y=0.; w=.45; h=.2
    for ln in open(gcode):
        if ln[0]==";":
            if ln.startswith(";TYPE:"): typ=ln[6:].strip()
            elif ln.startswith(";WIDTH:"): w=float(ln[7:])
            elif ln.startswith(";Z:"): z=float(ln[3:])
            elif ln.startswith(";HEIGHT:"): h=float(ln[8:])
        elif ln.startswith("G1 "):
            e=None; nx,ny=x,y
            for t in ln.split(";")[0].split()[1:]:
                if t[0]=="X": nx=float(t[1:])
                elif t[0]=="Y": ny=float(t[1:])
                elif t[0]=="E": e=float(t[1:])
            if e and e>0 and typ.startswith("Support") and (nx!=x or ny!=y):
                l=math.hypot(nx-x,ny-y); k=max(1,int(l/.2)); s=(np.arange(k)+.5)/k; out.append(np.c_[x+(nx-x)*s,y+(ny-y)*s,np.full(k,z),np.full(k,l/k*w*h)])
            x,y=nx,ny
    if not out: return np.zeros((0,4))
    q=np.vstack(out); I=np.linalg.inv(M); p=np.c_[q[:,:3],np.ones(len(q))]@I.T; return np.c_[p[:,:3],q[:,3]]        # back in the part's own frame
if __name__=="__main__":
    out,n=sys.argv[1:3]; os.makedirs(HERE+"/slices",exist_ok=True); tag=os.path.basename(os.path.abspath(out)); dst=f"{HERE}/slices/{tag}_{n}"+("_br" if os.environ.get("BR")=="1" else "")
    M=cut(out,n,dst); q=support(dst+".gcode",M); P=json.load(open(os.path.join(out,"parts.json")))["P"] if os.path.exists(out+"/parts.json") else {}
    r=dict(part=n,folder=tag,support_all_mm3=round(q[:,3].sum(),1))
    if "auger" in n:
        rr=np.hypot(q[:,1],q[:,2]); s0=8.2 if not P else P["POD_S0"]
        r["inside_the_hub_mm3"]=round(q[rr<8.85,3].sum(),1); r["in_the_wire_groove_mm3"]=round(q[(rr>8.2)&(rr<8.85),3].sum(),1); r["deepest_mm"]=round(float(q[rr<8.0,0].max()-s0),1) if (rr<8.0).any() else 0
    if n in ("drill_leg_L","drill_leg_R"):
        i=(np.hypot(q[:,1],q[:,2])<6.3)&(np.abs(q[:,1])<6.4)&(q[:,0]>9); t=i&(np.abs(q[:,1])>4.75)&(np.abs(q[:,1])<5.35)&(np.abs(q[:,2])<3.4)&(q[:,0]>14); r["in_the_motor_tube_mm3"]=round(q[i,3].sum(),1)
    if n=="frame":
        i=(np.abs(q[:,0]-33)<6.3)&(np.abs(q[:,1])<5.3)&(q[:,2]>-18.5); r["in_the_leg_motor_well_mm3"]=round(q[i,3].sum(),1); r["well_top_z"]=round(float(q[i,2].max()),1) if i.any() else None
        c=(q[:,0]<20.5+20)&(np.abs(q[:,1])<7.4)&(np.abs(q[:,2]+2.4)<7.6)&(q[:,0]<26.5); r["in_the_camera_pocket_mm3"]=round(q[c,3].sum(),1)
    g=open(dst+".gcode").read(); t=re.search(r"estimated printing time \(normal mode\) = (.*)",g); r["time"]=t.group(1) if t else ""
    print(json.dumps(r)); json.dump(r,open(dst+".json","w"))
