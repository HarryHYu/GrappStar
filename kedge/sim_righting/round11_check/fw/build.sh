#!/bin/bash
# The dart's real program -> kedge_fw_v48.wasm, and version 4.7 (from git) -> kedge_fw_v47.wasm (needs clang with wasm-ld; ./build.sh)
set -e
cd "$(dirname "$0")"; SRC=../../../../firmware/dart/kedge_dart/kedge_logic.h; T=$(mktemp -d)
one() { clang --target=wasm32 -std=c++17 -O2 -ffreestanding -fno-exceptions -fno-rtti -fno-threadsafe-statics -nostdlib -fno-builtin -Iinc -I"$1" -DLOGIC='"kedge_logic.h"' $3 \
  -Wl,--no-entry -Wl,--export-dynamic -Wl,--allow-undefined -Wl,--strip-all -Wl,-z,stack-size=65536 -o "$2" bridge.cpp; ls -l "$2"; }
one "$(dirname $SRC)" kedge_fw_v48.wasm -DV48
git show 2b3a428:firmware/dart/kedge_dart/kedge_logic.h > $T/kedge_logic.h; one $T kedge_fw_v47.wasm; rm -r $T
