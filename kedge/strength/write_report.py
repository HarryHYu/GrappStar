"""Puts RESULT.md together from results.json and the repair results.  python write_report.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); os.chdir(H)
rows = json.load(open("results.json"))["rows"]
names = dict(frame="frame with rope post", drill_leg_L="arm (holds the drill motor)", drill_leg_L_auger="drill", cap_L="hinge cap", leg_carrier="leg motor holder", righting_leg="leg", cover_top="top cover", cover_belly="belly cover", tail_plate="tail cover", hatch="hatch")
def fmt(x): return ">20" if x > 20 else f"{x:.2f}" if x < 3 else f"{x:.1f}"
table = ["| part (material) | load | force N | along MPa | across MPa | SF along | SF across | PLA along / across |", "|---|---|---|---|---|---|---|---|"]
for r in rows:
    f = r["force"] if isinstance(r["force"], str) else f"{r['force']:.0f}"
    table.append(f"| {names[r['part']]} ({r['material']}) | {r['load']} | {f} | {r['along']:.0f} | {r['across']:.0f} | {fmt(r['sf_along'])} | {fmt(r['sf_across'])} | {fmt(r['pla_along'])} / {fmt(r['pla_across'])} |")
rep = []
for f in ("repairs_drill", "repairs_arm_drill", "repairs_arm_covers", "repairs_keel", "repairs_frame_walls_1", "repairs_frame_walls_2"):
    for o in json.load(open(f + ".json")):
        if "side walls" in o["tag"] and o["tag"].startswith("arm with"): continue        # wrong model, see the text
        if f == "repairs_arm_drill" and o["tag"].startswith("drill"): continue                   # read again without the cut face in repairs_drill
        rep.append(f"| {o['tag']} | {o['along']:.0f} | {o['across']:.0f} | {fmt(o['sf_along'])} | {fmt(o['sf_across'])} |")
text = open("text.md").read().replace("@@TABLE@@", "\n".join(table)).replace("@@REPAIRS@@", "\n".join(["| repaired shape and load | along MPa | across MPa | SF along | SF across |", "|---|---|---|---|---|"] + rep)).replace("@@MESH@@", open("mesh_check.md").read())
names2 = dict(frame="Frame", drill_leg_L="Arm", drill_leg_L_auger="Drill", righting_leg="Leg", cover_top="Top cover", cover_belly="Belly cover", hatch="Hatch", tail_plate="Tail cover", cap_L="Hinge cap", leg_carrier="Leg motor holder")
text += "\n## Worst spots (shape as it is)\n" + "".join(f"\n### {names2[x['part']]}: {x['load']}\n![{names2[x['part']]}]({x['picture']})\n" for x in rows if x.get("picture") and os.path.exists(x["picture"]) and min(x["sf_along"], x["sf_across"]) < 2)
open("RESULT.md", "w").write(text)
