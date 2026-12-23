#!/bin/bash
# The dart's real program -> kedge_fw.wasm, and the same with proposal.patch -> kedge_fw_q.wasm (needs clang with wasm-ld; ./build.sh)
set -e
cd "$(dirname "$0")"; SRC=../../../../firmware/dart/kedge_dart/kedge_logic.h; T=$(mktemp -d)
one() { clang --target=wasm32 -std=c++17 -O2 -ffreestanding -fno-exceptions -fno-rtti -fno-threadsafe-statics -nostdlib -fno-builtin -Iinc -I"$(dirname "$1")" -DLOGIC='"kedge_logic.h"' \
  -Wl,--no-entry -Wl,--export-dynamic -Wl,--allow-undefined -Wl,--strip-all -Wl,-z,stack-size=65536 -o "$2" bridge.cpp; ls -l "$2"; }
one $SRC kedge_fw.wasm
cp $SRC $T/; patch -s $T/kedge_logic.h proposal.patch; one $T/kedge_logic.h kedge_fw_q.wasm; rm -r $T
