"""The three built pages -> a folder ready to lie in the website: fewer files, no AR files, a way back home.
    python site/explore/src/for_site.py OUTFOLDER        (reads site/explore, site/explore_desk, site/explore_rover)
OUTFOLDER/explore gets index.html, model_full.js, app.js, pull_low.html and the licence; explore_desk one index.html; explore_rover index.html and the print plate (7 files in all)."""
import os, sys, re, json, base64, shutil
SITE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); OUT = sys.argv[1]
BACK = '<a href="../index.html" style="display:inline-block;pointer-events:auto;color:#E8622C;font-size:13px;line-height:24px">&larr; Back to GrappStar</a>\n  '
inline = lambda text: "<script>" + text.replace("</", "<\\/") + "</script>"
def gone(folder, *names):
    for f in names:
        p = os.path.join(folder, f)
        if os.path.isdir(p): shutil.rmtree(p)
        elif os.path.exists(p): os.remove(p)

for name in ("explore", "explore_desk", "explore_rover"):
    src, to = os.path.join(SITE, name), os.path.join(OUT, name); os.makedirs(to, exist_ok=True)
    page = open(os.path.join(src, "index.html")).read(); assert page.count("<h1>") == 1
    page = page.replace("<h1>", BACK + "<h1>").replace('<link rel="icon" href="data:,">', '<link rel="icon" href="../logo.svg" type="image/svg+xml">')
    gone(to, "machine.json", "poster.jpg", "poster_wide.jpg", "model.js")      # build inputs and things now inside the pages
    if name == "explore_rover":                                   # already one file; with it the two files it links to
        assert page.count('data-ar="ar/toy_rover"') == 1; page = page.replace('data-ar="ar/toy_rover"', 'data-ar=""')
        gone(to, "app.js")
        os.makedirs(os.path.join(to, "files"), exist_ok=True); shutil.copy(os.path.join(src, "files", "plate_draft_all.3mf"), os.path.join(to, "files"))
        # no PDF in the site (as the website's own build does it): the page names the folder of the lesson sheet
        page, n = re.subn(r'<a href="files/classroom_sheet\.pdf">[^<]*</a>', '<span>Lesson sheet: folder testkit/classroom of the project</span>', page); assert n == 1
        gone(to, "files/classroom_sheet.pdf")
    else:
        model = open(os.path.join(src, "model.js")).read(); model, n = re.subn(r'"ar":\[[^\]]*\]', '"ar":[]', model, count=1); assert n == 1      # no AR files online: no button
        for f in ("poster.jpg", "poster_wide.jpg"):
            data = "data:image/jpeg;base64," + base64.b64encode(open(os.path.join(src, f), "rb").read()).decode()
            page, n = re.subn('="' + re.escape(f) + '"', '="' + data + '"', page); assert n == 1
        tag = '<script src="model.js"></script>'; assert page.count(tag) == 1
        page = page.replace(tag, inline(model))                   # the model goes into the page
        if name == "explore":
            # the wide screen's loading picture goes to the very end, so that a phone does not wait for it
            wide = re.search(r'(<source media="[^"]*" )srcset="(data:image/jpeg;base64,[^"]*)">', page); assert wide
            page = page[:wide.start()] + wide.group(1) + 'srcset="">' + page[wide.end():]
            page = page.replace("</body>", '<script>document.querySelector("#poster source").srcset="' + wide.group(2) + '"</script>\n</body>')
            licence = open(os.path.join(src, "LICENSE_three.txt")).read().replace("*/", "* /")
            open(os.path.join(to, "app.js"), "w").write("/*\n" + licence + "*/\n" + open(os.path.join(src, "app.js")).read())
            shutil.copy(os.path.join(src, "pull_low.html"), to)
            shutil.copy(os.path.join(src, "model_full.js"), to)           # the second half of the model (model.js, the light one, is in the page)
            shutil.copy(os.path.join(src, "LICENSE_three.txt"), to)        # pull_low.html names it
            page, n = re.subn(r'(<div id="note">[^<]*)</div>', r'\1 The table view files are in the project folder, site_sources/explore_ar.</div>', page); assert n == 1
        else:
            assert page.count('src="app.js"') == 1; page = page.replace('src="app.js"', 'src="../explore/app.js"').replace('href="app.js"', 'href="../explore/app.js"'); gone(to, "app.js")
    open(os.path.join(to, "index.html"), "w").write(page)
    files = [os.path.join(d, f) for d, _, fs in os.walk(to) for f in fs]
    print(name, len(files), "files", round(sum(map(os.path.getsize, files)) / 1e6, 2), "MB")

# the pictures a chat shows for a link (1200 x 630). The website may hold 249 files: copied only as far as there is room,
# and a page without its own picture shows one the website already has.
LIMIT = 249                  # the website's own check fails at 250
for old in ("explore/share.jpg", "explore_rover/share.jpg", "explore/share_pull_low.jpg", "explore_desk/share.jpg"): gone(OUT, old)
for folder, page, pic in (("explore", "index.html", "share.jpg"), ("explore_rover", "index.html", "share.jpg"), ("explore", "pull_low.html", "share_pull_low.jpg"), ("explore_desk", "index.html", "share.jpg")):
    path, to = os.path.join(OUT, folder, page), os.path.join(OUT, folder, pic); text = open(path).read(); tag = f'<meta property="og:image" content="{pic}">'
    assert text.count(tag) == 1, path
    count = sum(len(fs) for _, _, fs in os.walk(OUT))
    if count < LIMIT: shutil.copy(os.path.join(SITE, folder, pic), to); print("share picture", folder, pic)
    else: open(path, "w").write(text.replace(tag, '<meta property="og:image" content="../media/press/grappstar-dart-holding.jpg">')); print("no room for", folder, pic)
