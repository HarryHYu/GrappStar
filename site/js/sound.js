// The sound of the film, off until somebody asks for it. The clips are computed (scene/tools/sound.py, the shot in docs/media/src/sound.py) and come as one plain script, app/sound.js, with the first tap.
import { clamp, smooth } from './site.js';

// button: "Sound: off". Gives back a function that wants to know, for every picture, where the film is: { s, bang, dig, pull }
export function sound(button) {
  let air = null, main = null, clips = null, on = false, was = { s: 0 };
  const loops = {}, G = self.grappstar;
  button.hidden = !(G && (self.AudioContext || self.webkitAudioContext));

  const bytes = text => { const t = atob(text), b = new Uint8Array(t.length); for (let i = 0; i < t.length; i++) b[i] = t.charCodeAt(i); return b.buffer; };
  // a steady sound whose end runs softly into its beginning
  const circle = b => {
    const r = b.sampleRate, cut = Math.round(.06 * r), over = Math.round(.3 * r), n = b.length - 2 * cut - over, out = air.createBuffer(1, n, r), x = b.getChannelData(0), y = out.getChannelData(0);
    for (let i = 0; i < n; i++) { const k = i / over; y[i] = k < 1 ? x[cut + i] * Math.sin(k * Math.PI / 2) + x[cut + n + i] * Math.cos(k * Math.PI / 2) : x[cut + i]; }
    return out;
  };
  const load = async () => {
    await G.script('sound.js');
    const names = Object.keys(G.sounds), all = await Promise.all(names.map(n => air.decodeAudioData(bytes(G.sounds[n]))));
    clips = Object.fromEntries(names.map((n, i) => [n, all[i]]));
    for (const n of ['drill', 'winch', 'dig']) {
      const s = air.createBufferSource(), g = air.createGain();
      s.buffer = circle(clips[n]); s.loop = true; g.gain.value = 0; s.connect(g).connect(main); s.start();
      loops[n] = g.gain;
    }
  };
  const show = () => { button.textContent = on ? 'Sound: on' : 'Sound: off'; button.setAttribute('aria-pressed', on); };
  button.addEventListener('click', async () => {
    on = !on;
    show();
    try {
      if (!air) { air = new (self.AudioContext || self.webkitAudioContext)(); main = air.createGain(); main.connect(air.destination); await load(); }
      if (on) await air.resume();
      main.gain.setTargetAtTime(on ? .8 : 0, air.currentTime, .05);
      if (!on) setTimeout(() => { if (!on) air.suspend(); }, 400);
    } catch (e) { on = false; show(); button.hidden = true; console.info('No sound:', e.message); }
  });
  document.addEventListener('visibilitychange', () => { if (air && on) document.hidden ? air.suspend() : air.resume(); });

  const once = (name, late = 0) => { const s = air.createBufferSource(); s.buffer = clips[name]; s.connect(main); s.start(0, Math.max(0, late)); };
  return f => {
    if (on && clips) {
      const s = f.s, part = (a, b, c, d) => smooth(s, a, b) * (1 - smooth(s, c, d)), run = clamp(Math.abs(s - was.s) * 60 / .06);      // a loop falls silent when nobody scrolls
      if (f.bang !== undefined && was.bang === undefined) once('bang', f.bang);
      if (was.s < 5.12 && s >= 5.12 && s < 5.4) once('land');
      const set = (n, v) => loops[n].setTargetAtTime(v, air.currentTime, .12);
      set('dig', .8 * (f.dig || 0));
      set('drill', .7 * part(6.16, 6.22, 6.84, 6.88) * run);
      set('winch', .7 * Math.max(part(2.08, 2.14, 2.88, 2.94), part(7.04, 7.10, 7.96, 8), .6 * part(8.25, 8.3, 8.86, 8.92)) * run);
    }
    was = { s: f.s, bang: f.bang };
  };
}
