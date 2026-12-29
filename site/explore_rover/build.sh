#!/bin/sh
# everything this folder holds, from the classroom set's make.py:  sh build.sh <testkit/classroom>
# PY: a python with numpy meshoptimizer usd-core manifold3d trimesh scipy lxml networkx; node with playwright, ImageMagick
set -e
here=$(cd "$(dirname "$0")" && pwd); kit="$here/../explore"; py=${PY:-python3}; tmp=$(mktemp -d)
"$py" -B "$here/make_stl.py" "$1" "$tmp"
cp "$kit/app.js" "$kit/LICENSE_three.txt" "$here/"
"$py" -B "$kit/src/build.py" "$here/machine.json" "$tmp"
"$py" -B "$kit/src/ar.py" "$here/machine.json" "$tmp"
node "$kit/src/poster.js" "$here"
rm -rf "$tmp"
