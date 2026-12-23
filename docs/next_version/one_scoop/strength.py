"""Stress across the layers in the standing print, by a small 3D beam model. python strength.py
Beams: arm (fixed where it is grown together with the blade), two hoop legs (fixed at the rear bar), strut. E 2300 MPa. Allowed across the layers 25 MPa (careful number for solid PLA).
All stress is counted as if it stood square to the layers (worst case). Drop: 1 m, the hit point carries its effective mass, its energy goes into bending and into 5 mm of loose ground."""
from scoop_cad import *
E_,G_,OK,GIVE=2300.,850.,25.,5.      # GIVE: mm the loose ground gives way under a hit (GUESSED; dry sand gives more, a floor gives nothing)
def beam_k(L,A,Iy,Iz,J):
    k=np.zeros((12,12)); a=E_*A/L; t=G_*J/L
    for i,j,v in ((0,0,a),(6,6,a),(0,6,-a),(3,3,t),(9,9,t),(3,9,-t)): k[i,j]=k[j,i]=v
    for I,w,q,s in ((Iz,1,5,1),(Iy,2,4,-1)):
        b=E_*I/L**3; D=[w,q,w+6,q+6]; M=np.array([[12,6*L*s,-12,6*L*s],[6*L*s,4*L*L,-6*L*s,2*L*L],[-12,-6*L*s,12,-6*L*s],[6*L*s,2*L*L,-6*L*s,4*L*L]])*b; k[np.ix_(D,D)]+=M
    return k
class Frame:
    def __init__(s): s.N=[];s.El=[];s.fix=set()
    def node(s,x): s.N.append(np.array(x,float)); return len(s.N)-1
    def add(s,i,j,h,w,up,name,round_=False):      # h along up, w sideways
        d=s.N[j]-s.N[i];L=np.linalg.norm(d);x=d/L;z=np.array(up,float);z-=z@x*x;z/=np.linalg.norm(z);y=np.cross(z,x); R=np.array([x,y,z])
        if round_: A=np.pi*h*h/4;I=np.pi*h**4/64;P=(A,I,I,2*I,I/(h/2),I/(h/2))
        else: A=h*w;b,a_=sorted((h,w));P=(A,w*h**3/12,h*w**3/12,a_*b**3*(1/3-.21*b/a_),w*h*h/6,h*w*w/6)
        T=np.kron(np.eye(4),R); s.El.append((i,j,L,P,T,name))
    def solve(s,F):
        n=6*len(s.N);K=np.zeros((n,n));f=np.zeros(n)
        for i,j,L,P,T,_ in s.El: D=[6*i+q for q in range(6)]+[6*j+q for q in range(6)]; K[np.ix_(D,D)]+=T.T@beam_k(L,*P[:4])@T
        for i,v in F.items(): f[6*i:6*i+3]+=v
        fr=[q for q in range(n) if q//6 not in s.fix]; u=np.zeros(n);u[fr]=np.linalg.solve(K[np.ix_(fr,fr)],f[fr]); o={}
        for i,j,L,P,T,name in s.El:
            D=[6*i+q for q in range(6)]+[6*j+q for q in range(6)]; g=beam_k(L,*P[:4])@T@u[D]
            for e in (g[:6],g[6:]): st=abs(e[0])/P[0]+abs(e[4])/P[4]+abs(e[5])/P[5]; o[name]=max(o.get(name,0),st)
        return u,o
def frame(p):
    a=math.radians(p['ang']); d=np.array([math.cos(a),0,math.sin(a)]); n=np.array([-d[2],0,d[0]]); h=np.array([p['hinge'],0,0.]); f=Frame(); K=12
    X=np.linspace(p['web']/p['Ls'],1,K+1); si=int(np.argmin(abs(X-p['sat']))); X[si]=p['sat']; I=[f.node(h+d*p['Ls']*x) for x in X]; f.fix.add(I[0])
    for q in range(K):
        x=(X[q]+X[q+1])/2; w=p['ts']+(p['tw']-p['ts'])*(x*p['Ls']-p['web'])/(p['Ls']-p['web']); f.add(I[q],I[q+1],p['h0']+(p['h1']-p['h0'])*x,w,n,'arm root' if q==0 else 'arm, line end' if q==K-1 else 'arm')
    fo=math.radians(p['hoop']+p['lean']); H=p['hoopz']/math.cos(math.radians(p['hoop'])); ap=f.node((H*math.cos(fo),0,H*math.sin(fo))); W=p['W']/2-p['bar']/2-.5
    for s in (-1,1):
        q0=f.node((0,s*W,0)); f.fix.add(q0); m=f.node((f.N[q0]+f.N[ap])/2); f.add(q0,m,p['bar'],0,[1,0,.3],'hoop ends',True); f.add(m,ap,p['bar'],0,[1,0,.3],'hoop peak',True)
    if p['strut']: m=f.node((f.N[ap]+f.N[I[si]])/2); f.add(ap,m,p['strut'],0,[0,1,0],'strut',True); f.add(m,I[si],p['strut'],0,[0,1,0],'strut',True)
    return f,I[-1],ap,d,n
def unit(v): return v/np.linalg.norm(v)
def cases(p,F=78.5):
    f,eye_,ap,d,n=frame(p); y=np.array([0,1.,0]); m,g,M,c,W=masses(p); q=m.copy(); q.density=RHO; I=np.zeros((3,3))
    for w,x,J in [(g,q.center_mass,q.moment_inertia)]+[(w,np.array(x),np.zeros((3,3))) for w,x in W[1:]]: r=x-c; I+=J+w*((r@r)*np.eye(3)-np.outer(r,r))
    tip=np.array([p['L'],0,0.]); dig=unit(d*math.cos(math.radians(20))-n*math.sin(math.radians(20))); stone=unit(f.N[eye_]-tip)      # caught nose: the cord pulls along the line from nose to line end
    side=lambda v,k:v*math.cos(math.radians(k))+y*math.sin(math.radians(k)); R={}
    R['digging, 8 kg']=f.solve({eye_:F*dig})[1]; R['nose caught, 8 kg']=f.solve({eye_:F*stone})[1]; R['nose caught, 15 deg side']=f.solve({eye_:F*side(stone,15)})[1]
    for nm,nd,v in (('drop on line end, sideways',eye_,y),('drop on line end, flat',eye_,n),('drop on line end, from below',eye_,-n),('drop on line end, end on',eye_,-d),('drop on hoop peak, front',ap,unit(np.array([-1.,0,0]))),('drop on hoop peak, side',ap,y),('drop on hoop peak, top',ap,np.array([0,0,-1.]))):
        r=f.N[nd]-c; x=np.cross(r,v); me=1/(1/M+x@np.linalg.solve(I,x)); En=me/1000*9.81*1000.                 # N mm for 1 m
        u,o=f.solve({nd:v}); dl=u[6*nd:6*nd+3]@v; Fd=(-GIVE+math.sqrt(GIVE**2+2*dl*En))/dl; R[nm]={k:s*Fd for k,s in o.items()}; R[nm]['N']=Fd
    u,_=f.solve({eye_:y}); k1=1/u[6*eye_+1]; u,_=f.solve({eye_:n}); k2=1/(u[6*eye_:6*eye_+3]@n); return R,(k1,k2)
def show(p):
    R,k=cases(p)
    for c,o in R.items(): w=max((q for q in o if q!='N'),key=lambda q:o[q]); print(f"  {c:30s} worst: {w:14s} {o[w]:5.1f} MPa, factor {OK/o[w]:4.1f} | arm root {o['arm root']:5.1f}, hoop ends {o['hoop ends']:5.1f}"+(f" | hit {o['N']:.0f} N" if 'N' in o else ''))
    print('  line end gives way %.2f mm per N sideways, %.2f mm per N up and down'%(1/k[0],1/k[1]))
if __name__=='__main__':
    print('old drawing'); show(par(ts=6.4*.8125**.5*1.05,tw=6.4*.8125**.5*1.05,bar=5.4*.8125**.5,strut=0,web=78*.8125)); print('new drawing'); show(par())
