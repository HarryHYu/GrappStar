"""Fills POINT_OF_NO_RETURN.md and the one page test sheet from dig.json. Run: python3 dig.py > dig.txt; python3 page.py; node print.js"""
import json,pathlib
H=pathlib.Path(__file__).resolve().parent; J=json.load(open(H/"dig.json"))
def rng(a,k=1,d=0): a=sorted(a); return f"{a[1]*k:.{d}f} ({a[0]*k:.{d}f} to {a[2]*k:.{d}f})"
def tab(q,n,w):
    v=J[f"{q}|{n}|{w}"]; s="| Turns | Sinkage in mm, sum 1 | Sinkage in mm, sum 2 | Pull / weight, sum 1 | Pull / weight, sum 2 |\n|---|---|---|---|---|\n"
    for x in v["rows"]: s+=f"| {x['N']} | {rng(x['z1'],1e3)} | {rng(x['z2'],1e3)} | {rng(x['f1'],1,1)} | {rng(x['f2'],1,1)} |\n"
    return s
def nr(q):
    a=[J[f"{q}|{n}|{w}"]["nr"]["2"] for n in ("cart 95 x 14","wide 100 x 50") for w in (5,10)]
    return min(x[1] for x in a),max(x[1] for x in a),min(min(x) for x in a),max(max(x) for x in a)
V={}
for q in ("smooth","ribbed"):
    for n,t in (("cart 95 x 14","C"),("wide 100 x 50","W")):
        for w in (5,10): V[f"{t}{w}{q[0]}"]=tab(q,n,w)
    a,b,c,d=nr(q); V[f"NR{q[0]}"]=f"{a:.1f} to {b:.1f}"; V[f"NRR{q[0]}"]=f"{c:.2f} to {d:.1f}"
s1max=max(max(v["nr"]["1"]) for k,v in J.items() if "|" in k and not k.startswith("cart2kg")); V["S1MAX"]=f"{s1max:.1f}"
P="| Turns | Sum 1 says | Sum 2 says | Lowest to highest of both | All four wheels, sum 1 | All four wheels, sum 2 |\n|---|---|---|---|---|---|\n"
c=J["cart2kg|smooth"]
for N,a,g in c: P+=f"| {N} | {a[1]:.1f} | {g[1]:.1f} | {min(g):.1f} to {max(a):.1f} | {2*a[1]-c[0][1][1]:.1f} | {2*g[1]-c[0][2][1]:.1f} |\n"
V["PRED"]=P
def fill(s):
    for k,v in V.items(): s=s.replace("{{"+k+"}}",v)
    assert "{{" not in s,s[s.index("{{"):][:30]
    return s
(H.parent/"POINT_OF_NO_RETURN.md").write_text(fill((H/"page.template.md").read_text()))
rows="".join(f"<tr><td>{N}</td><td>{a[1]:.1f}</td><td>{g[1]:.1f}</td><td></td><td></td><td></td><td></td><td></td><td></td></tr>" for N,a,g in c if N!=5)
(H/"sheet_full.tmp.html").write_text((H/"sheet.html").read_text().replace("<!--ROWS-->",rows))
print({k:v for k,v in V.items() if k.startswith(("NR","S1"))}); print(P)
