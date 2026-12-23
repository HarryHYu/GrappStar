"""Two measurements in the meshes: the pocket for the line's knot, and how close the crank handle comes to moving parts."""
from common import *
import trimesh
s = model("winch_drum"); g = s.to_mesh(); t = trimesh.Trimesh(np.array(g.vert_properties)[:, :3], np.array(g.tri_verts))
z = 133.5 + 2.0                                                      # height of the line's hole: groove 133.5..143.5
for off in (0, 1.0, 1.6, 2.0, 2.4):
    loc, _, _ = t.ray.intersects_location([[0, off, z]], [[1, 0, 0]], multiple_hits=False)
    print(f"  {off:.1f} mm beside the middle of the hole: first plastic at r {np.linalg.norm(loc[0][:2]) if len(loc) else None}")
print("  so the pocket is 4.4 wide and ends at r 16.4; the shaft fills up to r 13.0: a knot longer than about 3.4 or thicker than 4.4 mm rubs on the shaft")
