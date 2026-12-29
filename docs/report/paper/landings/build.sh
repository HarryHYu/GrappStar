#!/bin/bash
# ./build.sh KEDGE_LOGIC_FOLDER OUT      needs g++ and a Python with "pip install mujoco" (PY=...)
M=$(${PY:-python3} -c "import mujoco,os;print(os.path.dirname(mujoco.__file__))"); L=$(ls $M/libmujoco.so.*)
g++ -O2 -march=native -std=c++17 -w -I"$M/include" -I"$1" landings.cpp -o "$2" "$L" -Wl,-rpath,"$M"
