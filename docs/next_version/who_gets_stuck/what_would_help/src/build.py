"""What would have helped the 25 stuck robots? Judgement table, counts and sums. Run: python3 build.py, then node print.js"""
import csv, math, pathlib, collections
H=pathlib.Path(__file__).resolve().parent; OUT=H.parent; G=9.81
cases=list(csv.DictReader(open(OUT.parent/"cases.csv",encoding="utf-8")))
IDEAS=dict(B="Notice slipping early, back off",R="Second robot with a hook or rope",L="Line laid before entering, kept tight",W="Winch on the robot, a person sets the anchor",
 F="Wide foot or board under the wheels",S="Screw set at the edge",G="Grab hook for rails and pipes",T="Tail float",C="Scoop")
O="BRLWFSGTC"
# y likely, m maybe, n no, x can not be judged; order as in O. Reason = what the source gives.
J={1:("ymnmmxnxx","Source: tyres slipped, most of all in turns, before it dug in. 500 m from camp. A group went there"),
2:("ymymmmnxn","Source blames slack rope: wheels dug in while the winch gave no pull. It had a second rover at the other end, so 'second robot' alone did not save it"),
3:("ymmmmmxxn","Source: turning on the spot dug it in, driving straight freed it. 470 kg needs a very big helper"),
4:("mmnmmxxxn","Bogged in mud, kilometres away. Soldiers can reach it, in danger"),
5:("mmnnxnxxn","Tracks spun, then it came out by itself. The cause was not seen"),
6:("xmnymmxxn","Source: three people and a rope were enough. So a pull was the missing thing"),
7:("xynnxnxxn","Source: a second robot with a rope did it. People were not allowed near"),
8:("xmmxmxxxn","Mud 20 to 30 cm deep in a tunnel. How it was freed is not told"),
9:("ymnmmmxxn","Source: tracks dig in; after an update it stops when it slips and the owner can steer it out. A line would lie in the way of the mower"),
10:("mmmmymnxx","Source: slip grew as the soil got wetter. The version on tracks did better in the same soil"),
11:("ymmmnxnnx","Source: just after riding up it could still move, driving on made it worse. It already has floats front and rear"),
12:("ynnnnnnnn","Source: some of the 69 stops ended by backing out, others needed lifting. Vines and logs. True for part of the stops only"),
13:("xmnnmnnnn","Snow in a street. It worked itself free"),
14:("mmnnmnnnn","Wheels were spinning on ice. A push was enough"),
15:("nnnnnnnnn","A broken track, 2,435 m deep"),
16:("nnnnnnnnn","The hole moved overnight. It was on a cable and even a 400 pound chisel did not help"),
17:("nxmnnnnnn","It had a rope, and the rope broke. A stronger one: maybe"),
18:("nxnnnnnnn","Its own cable was the trap. One more line could be one more trap"),
19:("xxxnnnxnn","A gap in a grating. Whether anybody pulled at its cable is not told"),
20:("xxxnnnxnn","One track jammed. Whether anybody pulled at its cable is not told"),
21:("nmmnnnnxn","Tipped over between two pipes. A line may drag it back, or wedge it"),
22:("nynnnnmnn","Source: bumped free by another robot. Belly on the beam, wheels in the air"),
23:("xxxxxxxmx","A water hole it could not sense. No more is told"),
24:("mxnnnnnnn","A foot was caught and it went on pushing until it shut down. Stopping sooner: maybe"),
25:("nnnnnnnnn","The track came off. No pull puts it back on")}
assert len(J)==25 and all(len(v[0])==9 for v in J.values())
A={k:dict(zip(O,v[0])) for k,v in J.items()}
def cnt(f): return collections.Counter(f(k) for k in J)
rows=[]
for c in cases:
    k=int(c["no"]); rows.append({"no":k,"who":c["who"],"ground_group":c["ground_group"],"mass_group":c["mass_group"],**{IDEAS[o]:{"y":"likely","m":"maybe","n":"no","x":"can not be judged"}[A[k][o]] for o in O},"why":J[k][1]})
with open(OUT/"helps.csv","w",newline="",encoding="utf-8") as f: w=csv.DictWriter(f,rows[0]); w.writeheader(); w.writerows(rows)
tot={o:cnt(lambda k:A[k][o]) for o in O}
T1="| Idea | Likely | Maybe | No | Can not be judged |\n|---|---|---|---|---|\n"+"".join(f"| {IDEAS[o]} | **{tot[o]['y']}** | {tot[o]['m']} | {tot[o]['n']} | {tot[o]['x']} |\n" for o in O)
def by(key,order):
    n=collections.Counter(c[key] for c in cases); assert set(n)<=set(order)
    s="| | Cases | "+" | ".join(IDEAS[o] for o in "BRLWF")+" |\n|---|---|"+"---|"*5+"\n"
    for g in order:
        if not n[g]: continue
        ks=[int(c["no"]) for c in cases if c[key]==g]
        s+=f"| {g} | {n[g]} | "+" | ".join(f"{sum(A[k][o]=='y' for k in ks)} + {sum(A[k][o]=='m' for k in ks)}" for o in "BRLWF")+" |\n"
    return s
GO=["loose soil","mud or soft wet soil","snow or ice","under water in a field or mine","soft sea floor","forest plants and logs","hard things: rubble, rails, pipes, gratings","not stated"]
MO=["under 10","10 to 60","over 60 to 100","over 100","not stated"]
SY=dict(y="**yes**",m="maybe",n="no",x="?")
M="| | Who | "+" | ".join(["Notice, back off","2nd robot","Line laid before","Winch + person","Board","Screw","Grab hook","Float","Scoop"])+" | Why, from the source |\n|---|---|"+"---|"*10+"\n"
for c in cases:
    k=int(c["no"]); M+=f"| {k} | {c['who']} | "+" | ".join(SY[A[k][o]] for o in O)+f" | {J[k][1]} |\n"
none=[k for k in J if "y" not in J[k][0] and "m" not in J[k][0]]
rope=[k for k in J if "y" in (A[k]["L"],A[k]["W"])]; ropem=[k for k in J if k not in rope and "m" in (A[k]["L"],A[k]["W"])]
best=[k for k in J if "y" in (A[k]["B"],A[k]["R"])]
anylikely=[k for k in J if "y" in J[k][0]]
# ---- sums
def P(m,R,deg): b=math.radians(deg); return m*G*(R*math.cos(b)+math.sin(b))
DEAD={5:(.8,1.3,2.3),10:(.8,1.2,2.1),40:(.8,1.0,1.8)}; TURN=(0,.3,.8); EARLY=(.05,.1,.2)
f=lambda m,t,d=0:f"{P(m,t[1],d):.0f} ({P(m,t[0],d):.0f} to {P(m,t[2],d):.0f})"
P1="| Pull needed, level ground, in N | 5 kg | 10 kg | 40 kg |\n|---|---|---|---|\n"
for n,t in (("Just starting to slip, not dug in",EARLY),("Dug in to the axles, wheels turn slowly",TURN),("Dug in to the axles, wheels dead",None)): P1+=f"| {n} | "+" | ".join(f(m,t or DEAD[m]) for m in (5,10,40))+" |\n"
P2="| Helper stands on | Its grip, share of its weight | Stuck one turns its wheels | Stuck one has dead wheels |\n|---|---|---|---|\n"
for n,mu in (("the same loose sand",(.2,.26,.35)),("firm ground beside it",(.35,.5,.7))):
    P2+=f"| {n} | {mu[1]} ({mu[0]} to {mu[2]}) | {TURN[1]/mu[1]:.1f} (0 to {TURN[2]/mu[0]:.0f}) | {1.2/mu[1]:.1f} ({.8/mu[2]:.1f} to {2.1/mu[0]:.0f}) |\n"
cap=lambda a:f"{math.exp(.3*a):.1f} ({math.exp(.2*a):.1f} to {math.exp(.5*a):.1f})"
P3="| The rope goes round corners | You must pull this many times harder |\n|---|---|\n"+f"| straight | 1 |\n| 90 degrees in all | {cap(math.pi/2)} |\n| 180 degrees in all | {cap(math.pi)} |\n"
E=dict(e=f(40,EARLY,28),t=f(40,TURN,28),d=f(40,DEAD[40],28))
tip=lambda h:5*G*.15/h
t=(H/"HELP.template.md").read_text()
V=dict(TOTALS=T1,GROUND=by("ground_group",GO),MASS=by("mass_group",MO),MATRIX=M,NONE=", ".join(map(str,none)),NN=len(none),P1=P1,P2=P2,P3=P3,E1=E["e"],E2=E["t"],E3=E["d"],TIPH=f"{tip(.55):.0f}",TIPL=f"{tip(.05):.0f}",
 BY=tot["B"]["y"],BM=tot["B"]["m"],RY=tot["R"]["y"],RM=tot["R"]["m"],PY=len(rope),PM=len(ropem),FY=tot["F"]["y"],FM=tot["F"]["m"],ALL=len(anylikely),TOP=len(best),S1=f"{.3*2.2:.1f}",S2=f"{.3*3.6:.1f}")
def fill(s):
    for k,v in V.items(): s=s.replace("{{"+k+"}}",str(v))
    assert "{{" not in s, s[s.index("{{"):][:40]
    return s
(OUT/"WHAT_WOULD_HELP.md").write_text(fill(t))
import re
def md(x):  # small tables to html
    r=[l.strip("| ").split(" | ") for l in x.strip().split("\n") if not l.startswith("|---")]
    b=lambda s:re.sub(r"\*\*(.+?)\*\*",r"<b>\1</b>",s)
    return "<table>"+"".join("<tr>"+"".join(f"<{'th' if i==0 else 'td'}>{b(c)}</{'th' if i==0 else 'td'}>" for c in l)+"</tr>" for i,l in enumerate(r))+"</table>"
V.update({k:md(V[k]) for k in ("P1","P2","P3")})
bars=""
for n,y,m in (("Notice slipping early, back off",V["BY"],V["BM"]),("Second robot with a rope",V["RY"],V["RM"]),("Rope, with a person at the firm end",V["PY"],V["PM"]),("Board or wide foot",V["FY"],V["FM"]),("Scoop, our anchor's kind",tot["C"]["y"],tot["C"]["m"])):
    bars+=f'<div class="r"><span>{n}</span><i style="width:{y*5.5}mm"></i><u style="width:{m*5.5}mm"></u>{y} likely, {m} maybe</div>'
V["BARS"]=bars
(H/"pages_full.tmp.html").write_text(fill((H/"pages.html").read_text()))
print({o:dict(tot[o]) for o in O}); print("none",none,"rope",rope,ropem,"any",anylikely,"top",best); print(E,V["TIPH"],V["TIPL"],V["S1"],V["S2"]); print(P1,P2,P3)
