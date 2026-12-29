// "Try it" (a config with "try"): a toy rover, a line that leaves high or low, an anchor in sand. Only as much physics as the lesson needs:
// with the wheels blocked, the back lifts when the pull times the line's height over the front axle beats the rover's weight times its lever
// (by the sheet's sums about 20 g high, more than 150 g low). How much each anchor holds is not known; only the order plate, screw, peg is expected.
import * as THREE from "three";
const V3 = THREE.Vector3, M4 = THREE.Matrix4, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));

export function makeTry(T, scene, parts, redraw) {
  const $ = q => document.querySelector(q), state = { line: "high", anchor: Object.keys(T.anchors)[0], pull: 0 };
  const byKey = k => parts.find(p => p.k === k), props = new THREE.Group(); scene.add(props); props.visible = false;
  const solid = (color, x0, x1, y0, y1, z0, z1, more = {}) => {
    const m = new THREE.Mesh(new THREE.BoxGeometry(x1 - x0, y1 - y0, z1 - z0), new THREE.MeshStandardMaterial({ color, roughness: 0.9, ...more }));
    m.position.set((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2); props.add(m); return m;
  };
  const AX = T.anchor_x, [PX, PZ] = T.pivot, book = PX + 15;
  solid("#2c2f36", -75, AX - 52, -48, 48, -6, -0.3);                                                  // the table
  solid("#7d2f24", book, book + 24, -40, 40, 0, 14);                                                   // a closed book: the rover cannot roll
  solid("#c9a66b", AX - 52, AX + 40, -40, 40, -58, -0.2, { transparent: true, opacity: 0.38, depthWrite: false });   // sand, seen through
  for (const [x0, x1, y0, y1] of [[AX - 55, AX - 52, -43, 43], [AX + 40, AX + 43, -43, 43], [AX - 52, AX + 40, 40, 43]]) solid("#39414d", x0, x1, y0, y1, -60, 6);
  solid("#39414d", AX - 55, AX + 43, -43, 43, -63, -58);
  const N = 3, rope = new THREE.Mesh(new THREE.BufferGeometry(), new THREE.MeshStandardMaterial({ color: "#e0372b", roughness: 0.6 })); scene.add(rope); rope.visible = false; rope.frustumCulled = false;
  const thread = pts => {
    const path = new THREE.CurvePath(); for (let i = 1; i < pts.length; i++) path.add(new THREE.LineCurve3(pts[i - 1], pts[i]));
    rope.geometry.dispose(); rope.geometry = new THREE.TubeGeometry(path, 60, 0.7, 6, false);
  };
  const place = (p, m) => { m.decompose(p.group.position, p.group.quaternion, p.group.scale); };
  const turn = (x, z, a) => new M4().makeTranslation(x, 0, z).multiply(new M4().makeRotationY(a)).multiply(new M4().makeTranslation(-x, 0, -z));

  function frame() {
    const u = state.pull, high = state.line === "high", a = T.anchors[state.anchor], guide = T[state.line];
    const lifted = high ? clamp((u - T.lift_high) / (1 - T.lift_high)) : 0, moved = high ? 0 : clamp((u - a.hold) / (1 - a.hold));
    const rover = turn(PX, PZ, lifted * 0.5);                                                          // the back lifts about the front axle
    const teeth = Math.round(clamp(u * 1.4) * (3 + 6 * (lifted + moved))), winch = turn(T.drum[0], T.drum[1], teeth * Math.PI * 2 / T.teeth);
    for (const p of parts) {
      const isRover = T.rover.includes(p.k); p.group.visible = isRover || p.k === state.anchor;
      if (isRover) place(p, p.k === "winch" ? rover.clone().multiply(winch) : rover);
    }
    // the anchor: from its place beside the rover into the sand; when it gives way, it leans and ploughs towards the rover
    const into = new M4().makeTranslation(AX, 0, -T.sink).multiply(new M4().set(...T.upright[state.anchor]));      // from how it lies to standing
    const give = new M4().makeTranslation(-32 * moved, 0, 6 * moved).multiply(turn(AX, -30, -0.42 * moved)).multiply(into);
    place(byKey(state.anchor), give);
    const hole = new V3(AX, 1.5, T.hole).applyMatrix4(new M4().makeTranslation(-32 * moved, 0, 6 * moved).multiply(turn(AX, -30, -0.42 * moved)));
    const drum = new V3(T.drum[0], 1.5, T.drum[1] + 6).applyMatrix4(rover), over = new V3(guide[0], 1.5, guide[1] + 3.2).applyMatrix4(rover);
    thread([drum, over, hole]);
    $("#tryh").textContent = lifted > 0 ? "The back lifts first" : moved > 0 ? "The anchor moves first" : u > 0.02 ? "The line is tight" : "Pull the line";
    $("#tryp").textContent = lifted > 0 ? "High line, 9 cm up: a long lever. By our sums the back lifts at about 20 g of pull."
      : moved > 0 ? `Low line, 2 cm up: the rover stays down. By our sums its back would need more than 150 g. ${a.says}`
      : "Which gives way first, the rover or the anchor? Drag the slider.";
    redraw();
  }
  const press = () => { for (const b of document.querySelectorAll("#try button")) b.setAttribute("aria-pressed", b.dataset.line === state.line || b.dataset.anchor === state.anchor); };
  for (const [k, a] of Object.entries(T.anchors)) { const b = document.createElement("button"); b.className = "step"; b.textContent = a.name; b.dataset.anchor = k; $("#anchors").append(b); }
  $("#try").addEventListener("click", e => { const d = e.target.dataset; if (d.line) state.line = d.line; else if (d.anchor) state.anchor = d.anchor; else return; state.pull = 0; $("#pull").value = 0; press(); frame(); });
  $("#pull").addEventListener("input", e => { state.pull = e.target.value / 1000; frame(); });
  press();
  return {
    state, frame,
    show(on) { props.visible = rope.visible = on; },
    // only the thread, for the last building step: from the drum over the low bar and a little way out
    loose(on) { rope.visible = on; if (on) thread([new V3(T.drum[0], 1.5, T.drum[1] + 6), new V3(T.low[0], 1.5, T.low[1] + 3.2), new V3(T.low[0] + 45, 1.5, 1)]); },
    set(line, anchor, pull) { Object.assign(state, { line, anchor, pull }); $("#pull").value = pull * 1000; press(); frame(); },
    box: () => new THREE.Box3(new V3(-62, -35, -52), new V3(AX + 38, 35, 108)),
    set visible(v) { props.visible = v; },
  };
}
