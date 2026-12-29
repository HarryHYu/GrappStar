"""pull_low.js + pull_low.page.html -> ../pull_low.html: one file that works offline.
    python site/explore/src/pull_low.py <folder with node_modules that has three and esbuild>"""
import os, sys, subprocess, tempfile, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); mods = os.path.abspath(sys.argv[1])
with tempfile.TemporaryDirectory(dir=mods) as d:
    shutil.copy(os.path.join(HERE, "pull_low.js"), d)
    js = subprocess.check_output([os.path.join(mods, "node_modules", ".bin", "esbuild"), os.path.join(d, "pull_low.js"), "--bundle", "--minify", "--format=iife", "--target=es2020", "--legal-comments=none"], text=True)
page = open(os.path.join(HERE, "pull_low.page.html")).read(); assert page.count("/*APP*/") == 1
page = page.replace("/*APP*/", "/* drawn with three.js, MIT licence: LICENSE_three.txt */" + js.replace("</script", "<\\/script"))
open(os.path.join(HERE, "..", "pull_low.html"), "w").write(page); print("pull_low.html", round(len(page.encode()) / 1000), "kB")
