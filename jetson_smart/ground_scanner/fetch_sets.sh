#!/bin/sh
# The labelled photo sets of SOURCES.md, about 6 GB, into WORK (a new empty folder). Not needed on the Jetson.
#   sh fetch_sets.sh WORK && (cd WORK && sha256sum -c .../checksums.txt)
set -e
W="$1"; here=$(cd "$(dirname "$0")" && pwd); mkdir -p "$W/coco" "$W/goose"
get() { [ -f "$W/$1" ] || curl -fsS -A generic-research-client/1.0 -o "$W/$1" "$2"; }
get coco/ann.zip          http://images.cocodataset.org/annotations/annotations_trainval2017.zip
get coco/stuff.zip        http://images.cocodataset.org/annotations/stuff_annotations_trainval2017.zip
get goose/goose_val.zip   https://goose-dataset.de/storage/goose_2d_val.zip
get goose/gooseex_val.zip https://goose-dataset.de/storage/gooseEx_2d_val.zip
(cd "$W" && sha256sum -c "$here/checksums.txt")
