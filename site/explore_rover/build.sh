#!/bin/sh
# everything this folder holds, from the classroom set's folder:  sh build.sh <testkit/classroom> <folder with node_modules: three, esbuild>
# PY: a python with numpy meshoptimizer usd-core manifold3d trimesh scipy lxml networkx
set -e
here=$(cd "$(dirname "$0")" && pwd); py=${PY:-python3}; tmp=$(mktemp -d)
"$py" -B "$here/make_stl.py" "$1" "$tmp"
"$py" -B "$here/build_page.py" "$tmp" "$2"
"$py" -B "$here/../explore/src/ar.py" "$here/machine.json" "$tmp"
mkdir -p "$here/files" && cp "$1/plate_draft_all.3mf" "$1/classroom_sheet.pdf" "$here/files/"
rm -rf "$tmp"
