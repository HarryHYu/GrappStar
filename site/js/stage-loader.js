// Starts the 3D scene in a canvas. If that cannot work (no WebGL, a file missing, a phone that gives up), the page falls
// back to its still pictures, which are in the HTML from the start.

export async function startStage(canvas, { onProgress, onLabel, onFrame, early, theme = 'day', fail }) {
  try {
    const probe = document.createElement('canvas').getContext('webgl2');
    if (!probe) throw new Error('no WebGL2');
    probe.getExtension('WEBGL_lose_context')?.loseContext();
    const { createStage } = await import('../scene/stage.js');
    canvas.addEventListener('stageerror', () => fail(), { once: true });
    return await createStage(canvas, { onProgress, onLabel, onFrame, early, theme });
  } catch (e) {
    console.info('Still pictures instead of the 3D scene:', e.message);
    fail(e);
    return null;
  }
}

// Names on the picture, as HTML. show(label) says which ones may be seen now.
export function nameTags(box, canvas, show) {
  const tags = new Map();
  let last = [];
  return (list = last, cut) => {
    last = list;
    if (list.length && cut !== undefined) box.classList.toggle('swap', cut);          // another picture: the old names go at once
    const seen = new Set();
    for (const l of list) {
      let t = tags.get(l.id);
      if (!t) {
        t = document.createElement('span');
        t.textContent = l.text;
        box.append(t);
        tags.set(l.id, t);
      }
      const on = l.visible && show(l);
      t.classList.toggle('on', on);
      if (on) {
        seen.add(l.id);
        t.style.setProperty('--x', Math.max(4, Math.min(l.x, box.clientWidth - t.offsetWidth - 16)) + 'px');
        t.style.setProperty('--y', l.y + 'px');
      }
    }
    for (const [id, t] of tags) if (!seen.has(id)) t.classList.remove('on');
  };
}
