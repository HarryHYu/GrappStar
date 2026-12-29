import fe,numpy as np,trimesh,tetgen,sys,manifold3d as mf
h=float(sys.argv[1]); CUT=float(sys.argv[2])
import os
m=trimesh.load(os.environ.get('AUGER', fe.OUT+'/drill_leg_L_auger.stl'))
M=mf.Manifold(mf.Mesh(vert_properties=np.asarray(m.vertices,np.float32),tri_verts=np.asarray(m.faces,np.uint32))).trim_by_plane((-1,0,0),-CUT).simplify(0.02).to_mesh()
v,f=np.asarray(M.vert_properties)[:,:3].astype(float),np.asarray(M.tri_verts).astype(np.int32)
print('faces',len(f))
r=tetgen.TetGen(v,f).tetrahedralize(order=1,mindihedral=5,minratio=1.8,maxvolume=h**3/3,quality=True)
X,T=np.asarray(r[0]),np.asarray(r[1]).astype(int)
vv=np.einsum("ij,ij->i",np.cross(X[T[:,1]]-X[T[:,0]],X[T[:,2]]-X[T[:,0]]),X[T[:,3]]-X[T[:,0]])
T[vv<0]=T[vv<0][:,[0,2,1,3]]; T=T[np.abs(vv)>1e-7]
E=[(0,1),(1,2),(2,0),(0,3),(1,3),(2,3)]
ed=np.sort(np.concatenate([T[:,list(e)] for e in E]),1); u,inv=np.unique(ed,axis=0,return_inverse=True)
T10=np.c_[T,(len(X)+inv.reshape(6,-1)).T]; X=np.r_[X,(X[u[:,0]]+X[u[:,1]])/2]
used,i2=np.unique(T10,return_inverse=True); X=X[used]; T10=i2.reshape(-1,10)
np.savez_compressed(f"{fe.WORK}/drill_leg_L_auger_{h:g}_0.npz",X=X,T=T10)
print('nodes',len(X),'tets',len(T10),'vol',np.abs(vv).sum()/6,np.round(X.min(0),1),np.round(X.max(0),1))
