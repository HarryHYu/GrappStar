"""The desk model's parts where they sit when put together -> one .stl each (the files in testkit/desk_model/stl lie as they print).
    <python with manifold3d, trimesh, numpy, scipy> make_stl.py <testkit/desk_model> OUTFOLDER"""
import os, sys
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.abspath(sys.argv[1]))
import make
os.makedirs(sys.argv[2], exist_ok=True)
for name, (solid, colour) in make.parts().items(): make.tm(solid).export(os.path.join(sys.argv[2], name + ".stl"))
