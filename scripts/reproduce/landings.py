"""Lets the simulated dart land again and compares every group with the saved counts (kedge/sim_righting/ground_check/ground_check.json).
  python3 scripts/reproduce/landings.py PART PARTS        from the top folder. Needs node and @dimforge/rapier3d-compat 0.14.0 (run_all_checks.sh fetches it)
Only the cases behind the report's section 7.2 with dart program 4.8: smooth ground up to 15 degrees, bumps of 20 mm, furrows. All 10,460 landings take over an hour."""
import glob, json, os, re, shutil, subprocess, sys, tempfile  # noqa: E401
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); G = os.path.join(ROOT, "kedge/sim_righting/ground_check")
CASES = r"^v48/((slope|thrown)/(loam|drysand)/(0|5|7|8|10|12|15)(/|$)|rough/bumps/\d+/20$|rough/furrow)"
if __name__ == "__main__":
    part, parts = sys.argv[1:3]; old = json.load(open(G + "/ground_check.json"))["cases"]; bad = ok = n = 0
    mod = os.path.join(ROOT, "kedge/sim_righting/v37_check/node_modules")          # in the project this is a link to a folder on another computer
    if not os.path.isdir(mod):
        if os.path.islink(mod): os.remove(mod)
        shutil.copytree(os.path.join(os.environ["REPRODUCE_NODE"], "node_modules"), mod)
    with tempfile.TemporaryDirectory() as t:
        subprocess.run(["node", "run_ground.mjs", t, part, parts, CASES], cwd=G, check=True, stdout=subprocess.DEVNULL)
        for f in sorted(glob.glob(t + "/*.jsonl")):
            k = os.path.basename(f)[:-6]; R = [json.loads(l) for l in open(f)]; new = {r["seed"]: r["ok"] for r in R}; was = {r[0]: r[3] == "ok" for r in old[k]["runs"]}
            same = sum(new.get(s) == v for s, v in was.items()); smooth = not k.startswith("v48_rough"); ok += sum(new.values()) if smooth else 0; n += len(new) if smooth else 0
            print(("DIFFERS " if sum(new.values()) != old[k]["ok"] else "") + f"{k}: {sum(new.values())} of {len(new)}, saved {old[k]['ok']} of {old[k]['n']}, the same landing by landing: {same}"); bad += sum(new.values()) != old[k]["ok"]
    print(f"smooth ground, this part: {ok} of {n}"); sys.exit(3 * (bad > 0))
