"""Set down by hand, straight up on nose and line end, on hard ground: does it stay up?   python leans.py > leans.txt   MuJoCo. Then pulled 30 cm, level, 20 cm/s, line eye 5 cm high."""
from by_hand import *
if __name__ == "__main__":
    for s, nm in ((.8125, "140 g"), (.25, "small, 5 g")):
        p = SC.par(s, edge=.3); m = land.model(p, .5); b = m.body("a").id; e, t = m.site("eye").id, m.site("tip").id; E = SC.eye(p)/1e3; th = math.atan2(E[2]-p["h1"]/2000, E[0]-p["L"]/1e3)      # tip and line end down
        for roll in (1., 5.):
            d = mujoco.MjData(m); R = trimesh.transformations.rotation_matrix(math.radians(roll), [1, 0, 0])@trimesh.transformations.rotation_matrix(th, [0, 1, 0]); d.qpos[3:7] = trimesh.transformations.quaternion_from_matrix(R); low = min((R[:3, :3]@np.array([p["L"]/1e3, 0, -p["edge"]/1e3]))[2], (R[:3, :3]@E)[2]-p["h1"]/2000); d.qpos[:3] = [0, 0, -low+.0005]
            f = lambda: f"leans {abs(math.degrees(math.asin(np.clip(d.xmat[b].reshape(3,3)[2,1],-1,1)))):.0f} degrees, nose {d.site_xpos[t][2]*1e3:.0f} mm up"
            for _ in range(6000): mujoco.mj_step(m, d)
            a = f(); x0 = d.site_xpos[e].copy(); L = 3.-x0[0]
            for i in range(3000):
                L -= .0001; r = np.array([3., x0[1], .05])-d.site_xpos[e]; l = np.linalg.norm(r); T = min(max((l-L)*400, 0), 4.); d.qfrc_applied[:] = 0; mujoco.mj_applyFT(m, d, T*r/l, np.zeros(3), d.site_xpos[e], b, d.qfrc_applied); mujoco.mj_step(m, d)
            print(f"{nm}, let go {roll:.0f} degrees off straight: {a}; after 30 cm of pulling {f()}")
