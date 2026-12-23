"""the whole set on the plain robot as one .glb (screw up, ready to drive).  python export_glb.py cache_folder out.glb"""
import sys, os, json, numpy as np, trimesh
from poses import *; import check_collisions as cc
COL = dict(steel=(160,163,168), metal=(120,122,126), red=(190,45,55), orange=(245,130,25), blue=(40,95,190), blue2=(90,160,235), grey=(135,142,152), green=(165,195,155), yellow=(250,195,40), carbon=(35,35,38), dark=(70,70,74), black=(25,25,27), line=(255,160,0))
s = trimesh.Scene()
def add(m, name, c, met=0.):
    t = trimesh.Trimesh(m.vert_properties[:, :3]*.001, m.tri_verts, process=False)          # metres
    t.apply_transform(trimesh.transformations.rotation_matrix(-np.pi/2, (1, 0, 0)))            # glb: y is up
    t.unmerge_vertices(); t.visual = trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(name=name, baseColorFactor=[*c, 255], metallicFactor=met, roughnessFactor=.5)); s.add_geometry(t, node_name=name, geom_name=name)
for k, v in cc.INFO.items():
    m = cc.load(k).simplify(.06).transform(pose(v["name"], v["group"])[:3, :4]).to_mesh(); add(m, v["name"], COL[v["colour"]], .6 if v["colour"] in ("steel", "metal") else 0.)
add(cc.robot().to_mesh(), "plain_robot", (170, 175, 182)); s.export(sys.argv[2]); print(os.path.getsize(sys.argv[2])/1e6, "MB")
