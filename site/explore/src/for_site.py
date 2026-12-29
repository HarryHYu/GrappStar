"""The three built pages -> a folder ready to lie in the website: fewer files, no AR files, a way back home.
    python site/explore/src/for_site.py OUTFOLDER        (reads site/explore, site/explore_desk, site/explore_rover)
OUTFOLDER/explore gets index.html, model.js, app.js, pull_low.html and the licence; the other two a single index.html each (7 files in all)."""
import os, sys, re, json, base64, shutil
SITE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); OUT = sys.argv[1]
BACK = '<a href="../index.html" style="display:inline-block;pointer-events:auto;color:#E8622C;font-size:13px;line-height:24px">&larr; Back to GrappStar</a>\n  '
for name in ("explore", "explore_desk", "explore_rover"):
    src, to = os.path.join(SITE, name), os.path.join(OUT, name); os.makedirs(to, exist_ok=True)
    page = open(os.path.join(src, "index.html")).read(); assert page.count("<h1>") == 1
    page = page.replace("<h1>", BACK + "<h1>").replace('<link rel="icon" href="data:,">', '<link rel="icon" href="../logo.svg" type="image/svg+xml">')
    model = open(os.path.join(src, "model.js")).read(); model, n = re.subn(r'"ar":\[[^\]]*\]', '"ar":[]', model, count=1); assert n == 1      # no AR files online: no button
    for f in ("poster.jpg", "poster_wide.jpg"):                  # the two loading pictures go into the page itself: two files fewer
        data = "data:image/jpeg;base64," + base64.b64encode(open(os.path.join(src, f), "rb").read()).decode()
        page, n = re.subn('="' + re.escape(f) + '"', '="' + data + '"', page); assert n == 1
        if os.path.exists(os.path.join(to, f)): os.remove(os.path.join(to, f))
    if name == "explore":                                        # the one copy of the program
        for f in ("app.js", "LICENSE_three.txt", "pull_low.html"): shutil.copy(os.path.join(src, f), to)
        page, n = re.subn(r'(<div id="note">[^<]*)</div>', r'\1 The table view files are in the project folder, site_sources/explore_ar.</div>', page); assert n == 1
    else:
        assert page.count('src="app.js"') == 1; page = page.replace('src="app.js"', 'src="../explore/app.js"')
        tag = '<script src="model.js" defer></script>'; assert page.count(tag) == 1             # the small models go into the page: one file each
        page = page.replace(tag, "<script>" + model.replace("</", "<\\/") + "</script>")
        if os.path.exists(os.path.join(to, "model.js")): os.remove(os.path.join(to, "model.js"))
    if os.path.exists(os.path.join(to, "machine.json")): os.remove(os.path.join(to, "machine.json"))      # a build input, not needed online
    open(os.path.join(to, "index.html"), "w").write(page); 
    if name == "explore": open(os.path.join(to, "model.js"), "w").write(model)
    print(name, len(os.listdir(to)), "files", round(sum(os.path.getsize(os.path.join(to, f)) for f in os.listdir(to)) / 1e6, 2), "MB")
