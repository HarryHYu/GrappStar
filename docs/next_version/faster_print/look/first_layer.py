"""The half page "The first layer" at the end of WHAT_IT_SHOULD_LOOK_LIKE.pdf: four drawn cases, cures that need no menu. Drawn by hand as an idea, not measured, not photographed.
Drying numbers for PLA (12 hours, heatbed 70 degrees): Bambu Studio 02.09.02.65, profiles/BBL/filament/fdm_filament_pla.json and fdm_filament_common.json, filament_dev_chamber_drying_*."""
import math
P, D, LT, BED = "#4f7fbb", "#2c5285", "#86abd8", "#d9d6cb"
def bed(): return f'<rect width="200" height="112" fill="{BED}"/>' + "".join(f'<circle cx="{(i * 37) % 200}" cy="{(i * 23) % 112}" r=".8" fill="#b9b5a6"/>' for i in range(150))
def line(y, w, x0=0, x1=200, c=P): return f'<rect x="{x0}" y="{y - w / 2:.1f}" width="{x1 - x0}" height="{w}" fill="{c}"/>'
def good(): return bed() + "".join(line(8 + 12 * i, 12) + f'<path d="M0 {14 + 12 * i}H200" stroke="{D}" stroke-width="1"/><path d="M0 {6 + 12 * i}H200" stroke="{LT}" stroke-width="1.6"/>' for i in range(9)), "".join(f'<rect x="{10 + 20 * i}" y="150" width="20" height="16" rx="5" fill="{P}" stroke="{D}"/>' for i in range(9))
def high():
    t = bed() + "".join(line(8 + 12 * i, 6.5) + f'<path d="M0 {7 + 12 * i}H200" stroke="{LT}" stroke-width="1.6"/>' for i in range(9) if i not in (4, 5))
    t += f'<path d="M0 56H60C85 56 80 42 100 44S118 74 140 70S170 50 200 58M0 68H40C70 68 74 82 98 80S150 60 200 70" fill="none" stroke="{D}" stroke-width="7.6"/><path d="M0 56H60C85 56 80 42 100 44S118 74 140 70S170 50 200 58M0 68H40C70 68 74 82 98 80S150 60 200 70" fill="none" stroke="{P}" stroke-width="6"/>'
    return t, "".join(f'<circle cx="{20 + 20 * i}" cy="{157.5 - (6 if i in (3, 6) else 0)}" r="8" fill="{P}" stroke="{D}"/>' for i in range(9))
def low():
    t = bed() + "".join(f'<rect x="0" y="{2 + 12 * i}" width="200" height="12" fill="{P}" opacity=".42"/><path d="M0 {14 + 12 * i}' + "".join(f'L{x} {14 + 12 * i + 1.6 * math.sin(x * .9 + i * 2):.1f}' for x in range(0, 201, 5)) + f'" fill="none" stroke="{D}" stroke-width="2.6"/>' for i in range(9))
    t += f'<path d="M70 38l45 -3 20 6 -12 10 -40 2z M20 84l30 -2 16 6 -30 7z" fill="{BED}"/>'
    return t, "".join(f'<path d="M{10 + 20 * i} 166v-4h7v0h6v0h4l3 -13 3 13v4z" fill="{P}" stroke="{D}" stroke-width=".8"/>' for i in range(9))
def dirty():
    a, _ = good(); hole = "M110 112C96 84 108 50 146 44S196 56 200 60V112Z"
    t = a + f'<path d="{hole}" fill="{BED}"/>' + "".join(f'<ellipse cx="160" cy="84" rx="{5 * k}" ry="{6.5 * k}" fill="none" stroke="#9b9683" stroke-width="1.3"/>' for k in range(1, 5))
    t += "".join(f'<path d="M{x} {y}q14 -2 18 -12t-6 -14" fill="none" stroke="{D}" stroke-width="8"/><path d="M{x} {y}q14 -2 18 -12t-6 -14" fill="none" stroke="{P}" stroke-width="6"/>' for x, y in ((100, 104), (98, 80), (112, 58)))
    return t, "".join(f'<rect x="{10 + 20 * i}" y="{150 - (max(0, i - 4) ** 2) * 1.5}" width="20" height="16" rx="5" fill="{P}" stroke="{D}" transform="rotate({-7 * max(0, i - 4)} {20 + 20 * i} {158 - (max(0, i - 4) ** 2) * 1.5})"/>' for i in range(9))
SAY = [("Good", good, "Flat lines that touch each other. You see no plate between them.", "Let it run."),
       ("Too high", high, "Round strings with gaps. Some lie loose or in waves.", "Stop. Plate cold: is a crumb under it? Wipe it, lay it flat, start again. Let the printer measure the plate, never skip that."),
       ("Too low", low, "Very thin, you see through it. Sharp ridges between the lines, bare spots.", "The same: stop, look under the plate, start again, let it measure."),
       ("Dirty plate", dirty, "Good lines, but in one place they come off or curl up. Often a finger was there.", "Stop. Wash the cold plate with dish soap and warm water, dry it, touch only its edge. Start again.")]
def html():
    svg = lambda f: (lambda t, s: f'<svg viewBox="0 0 200 172" style="width:100%;display:block"><svg width="200" height="112" viewBox="0 0 200 112">{t}</svg>{s}<path d="M0 168H200" stroke="#777" stroke-width="5"/></svg>')(*f())
    return ('<h2 style="margin-top:7mm">The first layer: look, do not reach in</h2><p class=i>When the head has drawn its first lines on the plate, look for five minutes. Upper picture: from above. Lower picture: cut through, the grey bar is the plate. Drawn as an idea, not photos.</p><div class=r style="grid-template-columns:repeat(4,1fr);align-items:start">'
            + "".join(f'<div>{svg(f)}<p class=k><b style="font-size:11.5pt">{n}</b><br>{a}</p><p class=k><b>Do:</b> {b}</p></div>' for n, f, a, b in SAY) + '</div>'
            '<p class=n><b>It pops or hisses, small bubbles, hairs everywhere:</b> the roll is damp. Dry it. Bambu Studio has these numbers for PLA: 12 hours on the heatbed at 70 degrees. Roll under its box, turn it over after 6 hours, somebody at home. Never the kitchen oven.</p>'
            '<p class=n><b>One thin line loose at the outer edge of a rim</b> does not matter. <b>The same fault twice?</b> Stop, photo into the chat. <b>Never reach in while it moves.</b></p>')
