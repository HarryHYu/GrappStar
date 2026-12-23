// The sums of the practice page. Every formula is the one the project uses; test.js holds them against the project's files.
// A sum: gen() makes fresh numbers, given() lists them, steps() is the help (idea, then the worked line), ans() the result,
// traps() the usual wrong results with a word on each, mean() what the result says. ref + real: the real machine.

const G = 9.81;
const rad = a => a * Math.PI / 180;
const pick = (r, a, b, step) => { const n = Math.round((b - a) / step); return +(a + step * Math.floor(r() * (n + 1))).toFixed(4); };
const one = (r, list) => list[Math.floor(r() * list.length)];
// a number with about three figures, without a tail of zeros
const nice = (x, d) => {
  if (d === undefined) { const a = Math.abs(x); d = a >= 100 ? 0 : a >= 20 ? 1 : a >= 1 ? 2 : 3; }
  return x.toFixed(d);
};

const SPRING = { f0: 4, k: 114, x1: 0.024, x2: 0.265 };

const SUMS = [
  { id: 'scale', name: 'Newton and kilogram on the scale', unit: 'N', topic: 'soil', fig: 'scale', tol: .03,
    short: 'What a luggage scale really tells you',
    gen: r => ({ kg: pick(r, .4, 7.8, .1) }),
    ref: { kg: 3.9 }, real: '38 N, the best guess for good garden soil, is 3.9 kg on the scale. Calculated, never pulled.',
    story: () => 'You pull the dart with a luggage scale. Just before it moves you read this. How hard did you pull?',
    given: p => [['The scale shows', nice(p.kg, 1) + ' kg'], ['Weight of 1 kg', '9.81 N']],
    ans: p => p.kg * G,
    steps: p => [['A luggage scale measures a force, but it writes kilograms. Which force belongs to one kilogram?', '1 kg pulls with 9.81 N'],
      ['So multiply.', `${nice(p.kg, 1)} × 9.81 = ${nice(p.kg * G)} N`]],
    traps: p => [[p.kg / G, 'You divided by g. One kilogram is about ten newtons, so the number in newtons must be bigger.'], [p.kg, 'That is still the number in kilograms.']],
    mean: (p, a) => a > 60 ? 'That is more than any likely value for garden soil. Read the scale again before you believe it.'
      : a > 38 ? 'That is more than the best guess of 38 N, but still in the likely range for settled garden soil, 20 to 60 N.'
      : a >= 20 ? 'That is inside the likely range for settled garden soil, 20 to 60 N.'
      : a >= 10 ? 'That fits a freshly dug bed, 10 to 28 N. In settled garden soil it would be a bad sign.'
      : 'That fits dry sand, 3 to 14 N.' },

  { id: 'energy', name: 'Energy in the springs', unit: 'J', topic: 'forces', fig: 'area', tol: .03,
    short: 'Area under the force line, not half k x squared',
    gen: r => ({ n: one(r, [1, 2, 3]), x2: pick(r, 200, 285, 5) }),
    ref: { n: 3, x2: 265 }, real: 'Three springs, pulled from 24 to 265 mm: 14.8 J. Calculated with the numbers of the maker.',
    story: p => `The sled pulls ${p.n === 1 ? 'one spring' : p.n === 2 ? 'two springs' : 'three springs'} from 24 mm stretch to ${p.x2} mm. How much energy goes in?`,
    given: p => [['Springs', String(p.n)], ['Force of one spring', '4 N + 114 N for each metre of stretch'], ['Stretch at the start', '24 mm'], ['Stretch at the end', p.x2 + ' mm']],
    ans: p => { const a = SPRING.f0 + SPRING.k * .024, b = SPRING.f0 + SPRING.k * p.x2 / 1000; return p.n * (a + b) / 2 * (p.x2 / 1000 - .024); },
    steps: p => { const a = 4 + 114 * .024, b = 4 + 114 * p.x2 / 1000, d = p.x2 / 1000 - .024, w = (a + b) / 2 * d;
      return [['How hard does one spring pull at the start, and how hard at the end? Use metres.', `4 + 114 × 0.024 = ${nice(a)} N\n4 + 114 × ${p.x2 / 1000} = ${nice(b)} N`],
        ['The force grows evenly. So take the middle of the two.', `(${nice(a)} + ${nice(b)}) / 2 = ${nice((a + b) / 2)} N`],
        ['Work is force times way. The way is only the part you really pull.', `${nice((a + b) / 2)} × (${p.x2 / 1000} - 0.024) = ${nice(w)} J for one spring`],
        ['Now all springs.', `${p.n} × ${nice(w)} = ${nice(p.n * w)} J`]]; },
    traps: p => { const x = p.x2 / 1000, a = 4 + 114 * .024, b = 4 + 114 * x; return [
      [p.n * .5 * 114 * x * x, 'That is half k x squared. These springs pull with 4 N before they open, so the line does not start at zero.'],
      [p.n * .5 * 114 * (x * x - .024 * .024), 'The 4 N at the start are missing. They add 4 N times the way.'],
      [p.n * (a + b) / 2 * x, 'The way starts at 24 mm, not at zero. Take the difference.'],
      [p.n * b * (x - .024), 'You used the biggest force for the whole way. It only pulls that hard at the very end.'],
      [(a + b) / 2 * (x - .024), 'That is one spring.'],
      [1000 * p.n * (a + b) / 2 * (x - .024), 'Millimetres and metres got mixed.']]; },
    mean: (p, a) => `This much is stored when the springs are drawn. It would lift the dart ${nice(a / (.255 * G), 1)} m high, if all of it went into the dart. Less than half does.` },

  { id: 'hang', name: 'The check with a weight', unit: 'mm', topic: 'proof', fig: 'hang', tol: .03,
    short: 'How to find out if the springs are what the list says',
    gen: r => ({ kg: pick(r, 1, 3.4, .1) }),
    ref: { kg: 2 }, real: 'With 2 kg one spring should get 137 mm longer. Nobody has done it yet. With the old, wrong numbers it would be 101 mm.',
    story: () => 'You hang a weight on one spring. How much longer should it get, if the list of the maker is right?',
    given: p => [['Weight', nice(p.kg, 1) + ' kg'], ['Force of the spring', '4 N + 114 N for each metre of stretch'], ['Weight of 1 kg', '9.81 N']],
    ans: p => 1000 * (p.kg * G - 4) / 114,
    steps: p => [['With how many newtons does the weight pull?', `${nice(p.kg, 1)} × 9.81 = ${nice(p.kg * G)} N`],
      ['The first 4 N do not open the spring at all. What is left?', `${nice(p.kg * G)} - 4 = ${nice(p.kg * G - 4)} N`],
      ['Each metre of stretch takes 114 N.', `${nice(p.kg * G - 4)} / 114 = ${nice((p.kg * G - 4) / 114)} m = ${nice(1000 * (p.kg * G - 4) / 114, 0)} mm`]],
    traps: p => [[1000 * p.kg * G / 114, 'You forgot the 4 N that the spring needs before it opens.'], [(p.kg * G - 4) / 114, 'That is in metres. The answer is asked in millimetres.'],
      [1000 * (p.kg * G - 7) / 125, 'That is the old rule, 7 N and 125 N for each metre. It did not fit the limits of the maker.'], [1000 * (p.kg - 4) / 114, 'The weight has to be in newtons first.']],
    mean: (p, a) => `Write ${nice(a, 0)} mm on paper before you hang the weight. If the ruler says something else, every throw in the project has to be worked out again.` },

  { id: 'speed', name: 'Speed of the dart', unit: 'm/s', topic: 'forces', fig: 'speed', tol: .03,
    short: 'From energy to speed, with everything that moves',
    gen: r => ({ e: pick(r, 6, 16, .2), loss: pick(r, 1.2, 2.4, .1), g: pick(r, 440, 540, 5) }),
    ref: { e: 14.78, loss: 2.15, g: 492 }, real: 'With three springs by hand 7.17 m/s, the full model says 7.24. Both use the same springs, so they check the sum and not the springs.',
    story: () => 'The springs let go. How fast are sled and dart at the end of the rail?',
    given: p => [['Energy in the springs', p.e + ' J'], ['Lost by rubbing', p.loss + ' J'], ['Everything that moves', p.g + ' g'], ['The dart alone', '255 g']],
    ans: p => Math.sqrt(2 * (p.e - p.loss) / (p.g / 1000)),
    steps: p => { const e = p.e - p.loss, m = p.g / 1000, q = 2 * e / m; return [['How much energy is left after the rubbing?', `${p.e} - ${p.loss} = ${nice(e)} J`],
      ['This energy becomes movement: energy = ½ m v². Which mass moves?', `${p.g} g = ${m} kg, not only the dart`],
      ['Turn the formula round for v².', `v² = 2 × ${nice(e)} / ${m} = ${nice(q)}`],
      ['Take the root.', `v = ${nice(Math.sqrt(q))} m/s`]]; },
    traps: p => { const e = p.e - p.loss, m = p.g / 1000; return [[Math.sqrt(2 * p.e / m), 'The energy that was lost by rubbing is still in your sum.'],
      [Math.sqrt(2 * e / .255), 'You took the dart alone. The sled, a part of the springs and the drum have to get fast too.'],
      [2 * e / m, 'That is v squared. The root is missing.'], [Math.sqrt(e / m), 'The 2 is missing. Energy is one half m v squared.'],
      [Math.sqrt(2 * e / p.g), 'The mass has to be in kilograms.']]; },
    mean: (p, a) => `That is ${nice(a * 3.6, 0)} km/h. The dart itself carries only ${nice(.5 * .255 * a * a, 1)} J of the ${p.e} J.` },

  { id: 'throw', name: 'How far it flies', unit: 'm', topic: 'forces', fig: 'throw', tol: .04,
    short: 'Forward and up, then the brake of the line',
    gen: r => ({ v: pick(r, 3.6, 7.8, .1) }),
    ref: { v: 7.24 }, real: 'With 7.24 m/s this sum gives 4.80 m. The full model says 4.79 m. Nothing has been fired yet.',
    story: () => 'The dart leaves the rail. How far away does it land on level ground, with the line behind it?',
    given: p => [['Speed', nice(p.v, p.v === 7.24 ? 2 : 1) + ' m/s'], ['Angle', '34°, sin 0.559, cos 0.829'], ['Height at the start', '0.47 m'], ['Mass of the dart', '0.255 kg'], ['The line pulls back', '0.46 N']],
    ans: p => { const f = throwBy(p.v); return f.x - f.lost; },
    steps: p => { const f = throwBy(p.v); return [['Split the speed: one part forward, one part up.', `forward ${p.v} × 0.829 = ${nice(f.vx)} m/s\nup ${p.v} × 0.559 = ${nice(f.vy)} m/s`],
      ['How long is it in the air? It goes up, comes down, and falls 0.47 m more.', `t = (${nice(f.vy)} + √(${nice(f.vy)}² + 2 × 9.81 × 0.47)) / 9.81 = ${nice(f.t, 3)} s`],
      ['How far would it fly without the line?', `${nice(f.vx)} × ${nice(f.t, 3)} = ${nice(f.x)} m`],
      ['The line slows it down. Slowing is force divided by mass. Lost way is ½ a t².', `a = 0.46 / 0.255 = 1.80 m/s²\n½ × 1.80 × ${nice(f.t, 3)}² = ${nice(f.lost)} m`],
      ['Take it off.', `${nice(f.x)} - ${nice(f.lost)} = ${nice(f.x - f.lost)} m`]]; },
    traps: p => { const f = throwBy(p.v), t0 = 2 * f.vy / G; return [[f.x, 'That is the way without the line. The line brakes the dart.'],
      [f.vx * t0, 'You left out the 0.47 m at the start, and the line.'], [f.vx * t0 - .5 * 1.804 * t0 * t0, 'You left out the 0.47 m at the start. It gives the dart more time.'],
      [f.vy * f.t, 'You used the speed up. The way forward needs the speed forward.'], [p.v * f.t, 'Only a part of the speed points forward.']]; },
    mean: (p, a) => `The brake of the line is a big doubt here. Without it you would have ${nice(throwBy(p.v).x, 1)} m.` },

  { id: 'draw', name: 'Gears and turning force in the draw', unit: 'N m', topic: 'launcher', fig: 'gears', tol: .03,
    short: 'What the main shaft must do to pull the springs back',
    gen: r => ({ n: one(r, [1, 2, 3]), f: pick(r, 26, 38, .5), z: one(r, [20, 22, 24, 26, 28, 30]) }),
    ref: { n: 3, f: 34.2, z: 26 }, real: 'Three springs of 34.2 N and 26 teeth on 40: 3.9 N m at the main shaft. The soft fuse of printer filament breaks at about 10.',
    story: () => 'The springs pull on the big gear. A small gear on the main shaft drives it. Which turning force does the main shaft need?',
    given: p => [['Springs', `${p.n} × ${nice(p.f, 1)} N`], ['Radius of the big gear', '50 mm'], ['Teeth', `${p.z} on the small gear, 40 on the big one`], ['Arrives after rubbing', '85 %']],
    ans: p => p.n * p.f * .05 * p.z / 40 / .85,
    steps: p => { const F = p.n * p.f, T = F * .05, U = T * p.z / 40; return [['How hard do all springs pull together?', `${p.n} × ${nice(p.f, 1)} = ${nice(F)} N`],
      ['Turning force is force times lever arm. Use metres.', `${nice(F)} × 0.050 = ${nice(T)} N m at the big gear`],
      ['The small gear turns more often. So it has to push less. Less by the teeth.', `${nice(T)} × ${p.z} / 40 = ${nice(U)} N m`],
      ['Only 85 % arrives. So the shaft has to give more than that.', `${nice(U)} / 0.85 = ${nice(U / .85)} N m`]]; },
    traps: p => { const T = p.n * p.f * .05; return [[T * 40 / p.z / .85, 'You turned the gears round. The small gear turns faster, so it needs less turning force.'],
      [T * p.z / 40 * .85, 'You multiplied by 0.85. Rubbing makes the job harder, so the shaft needs more, not less.'], [T * p.z / 40, 'The rubbing is still missing. Only 85 % arrives.'],
      [T / .85, 'The gears are still missing.'], [1000 * T * p.z / 40 / .85, 'The radius has to be in metres.'], [p.f * .05 * p.z / 40 / .85, 'That is one spring.']]; },
    mean: (p, a) => `The filament fuse lets go at about 10 N m. That is ${nice(10.16 / a, 1)} times what this draw needs.` },

  { id: 'line', name: 'From the motor to the pull on the line', unit: 'N', topic: 'forces', fig: 'drum', tol: .04,
    short: 'Gear by gear to the drum',
    gen: r => ({ t: pick(r, .8, 2.6, .05) }),
    ref: { t: 1.72 }, real: '50 N on the line need 1.72 N m at the motor. Its strength, 6 N m, is a guess until you test it.',
    story: () => 'The winch pulls. The motor gives this turning force at its own wheel. How hard does the line pull?',
    given: p => [['At the wheel of the motor', p.t + ' N m'], ['First pair of gears', 'makes it 1.98 times stronger, rubbing counted'], ['The drum', 'turns 1.5 times for one turn of the main shaft'], ['Arrives at the drum', '65 %'], ['Radius of the full drum', '27 mm'], ['The line rubs over the edges', '1.09 times more pull at the drum than at the dart']],
    ans: p => p.t * 1.98 * .65 / 1.5 / .027 / 1.09,
    steps: p => { const a = p.t * 1.98, b = a / 1.5, c = b * .65, d = c / .027; return [['What arrives at the main shaft?', `${p.t} × 1.98 = ${nice(a)} N m`],
      ['The drum turns 1.5 times as fast. Faster means weaker.', `${nice(a)} / 1.5 = ${nice(b)} N m`],
      ['A part is lost by rubbing.', `${nice(b)} × 0.65 = ${nice(c)} N m at the drum`],
      ['From turning force to pull: divide by the radius, in metres.', `${nice(c)} / 0.027 = ${nice(d)} N at the drum`],
      ['The line rubs over the edges on its way.', `${nice(d)} / 1.09 = ${nice(d / 1.09)} N at the dart`]]; },
    traps: p => { const a = p.t * 1.98 * .65 / 1.5 / .027 / 1.09; return [[a * 2.25, 'You multiplied by 1.5. The drum turns faster, so it must be weaker. The project once made the same mistake.'],
      [a / .65, 'The rubbing in the gears is missing.'], [a * 1.09, 'That is the pull at the drum. A bit is lost on the way to the dart.'], [a / 1000, 'The radius has to be in metres.'],
      [a * 1.5, 'You left out that the drum turns 1.5 times as fast.']]; },
    mean: (p, a) => a > 51 ? 'The program does not allow this. It stops at 40 N, and never asks for more than 50 N.' : a > 40 ? 'The program normally stops at 40 N. 50 N is the most it ever asks for.' : `That is like ${nice(a / G, 1)} kg on a string. Loose soil may let go before that.` },

  { id: 'slope', name: 'Pull needed on a slope', unit: 'N', topic: 'forces', fig: 'slope', tol: .03,
    short: 'Weight along the slope, plus the rolling drag',
    gen: r => ({ m: pick(r, 6, 50, 1), a: pick(r, 8, 35, 1), f: one(r, [.1, .15, .2, .25, .3]) }),
    ref: { m: 6, a: 30, f: .2 }, real: 'The launcher alone, 6 kg on 30 degrees: 39.6 N. We expect 38 N in good garden soil. A 50 kg rover needs 330 N.',
    story: () => 'A rover with its launcher stands on a slope. The wheels give no help. Which pull does it need to move up slowly?',
    given: p => [['Rover and launcher', p.m + ' kg'], ['Slope', `${p.a}°, sin ${nice(Math.sin(rad(p.a)), 3)}, cos ${nice(Math.cos(rad(p.a)), 3)}`], ['Rolling drag', `${p.f} of the force into the slope`], ['Weight of 1 kg', '9.81 N']],
    ans: p => p.m * G * (Math.sin(rad(p.a)) + p.f * Math.cos(rad(p.a))),
    steps: p => { const W = p.m * G, s = Math.sin(rad(p.a)), c = Math.cos(rad(p.a)); return [['How heavy is it in newtons?', `${p.m} × 9.81 = ${nice(W)} N`],
      ['One part of the weight pulls it down the slope.', `${nice(W)} × ${nice(s, 3)} = ${nice(W * s)} N`],
      ['The other part presses it into the ground. A share of that is drag.', `${nice(W)} × ${nice(c, 3)} × ${p.f} = ${nice(W * c * p.f)} N`],
      ['The line has to beat both.', `${nice(W * s)} + ${nice(W * c * p.f)} = ${nice(W * (s + p.f * c))} N`]]; },
    traps: p => { const W = p.m * G, s = Math.sin(rad(p.a)), c = Math.cos(rad(p.a)); return [[W * s, 'The rolling drag is still missing.'], [W * (c + p.f * s), 'Sine and cosine are swapped. On a flat road the part along the slope must be zero.'],
      [p.m * (s + p.f * c), 'That is in kilograms. Multiply by 9.81.'], [W * p.f * c, 'That is only the drag.'], [W * (s - p.f * c), 'The drag works against you on the way up. Add it.'],
      [W * (Math.sin(p.a) + p.f * Math.cos(p.a)), 'Your calculator counts in radians. Set it to degrees.']]; },
    mean: (p, a) => a <= 38 ? 'The dart should hold this in settled garden soil, 38 N by our sum. In dry sand, 6 N, it should not.' : a < 44 ? 'That is just above the 38 N that we expect in good garden soil. It may slip.' : `That is ${nice(a / 38, 1)} times the 38 N that we expect in good garden soil. The wheels would have to do the rest.` },

  { id: 'heaviest', name: 'How heavy may it be?', unit: 'kg', topic: 'soil', fig: 'heavy', tol: .03,
    short: 'The slope sum turned round',
    gen: r => ({ F: pick(r, 10, 75, 1), a: pick(r, 10, 35, 1), f: one(r, [.1, .2, .3]) }),
    ref: { F: 38, a: 30, f: .2 }, real: '38 N on 30 degrees with a drag of 0.2 move 5.8 kg. The launcher alone weighs about 6 kg.',
    story: () => 'The dart holds just this much. What is the most that rover and launcher may weigh together, if the wheels give no help?',
    given: p => [['The dart holds', p.F + ' N'], ['Slope', `${p.a}°, sin ${nice(Math.sin(rad(p.a)), 3)}, cos ${nice(Math.cos(rad(p.a)), 3)}`], ['Rolling drag', `${p.f} of the force into the slope`]],
    ans: p => p.F / (G * (Math.sin(rad(p.a)) + p.f * Math.cos(rad(p.a)))),
    steps: p => { const s = Math.sin(rad(p.a)), c = Math.cos(rad(p.a)), q = s + p.f * c; return [['What pull does one kilogram need on this slope? First the share of its weight.', `${nice(s, 3)} + ${p.f} × ${nice(c, 3)} = ${nice(q, 3)}`],
      ['One kilogram weighs 9.81 N.', `9.81 × ${nice(q, 3)} = ${nice(G * q)} N for each kilogram`],
      ['How many kilograms fit into the pull?', `${p.F} / ${nice(G * q)} = ${nice(p.F / G / q)} kg`]]; },
    traps: p => { const s = Math.sin(rad(p.a)), c = Math.cos(rad(p.a)), q = s + p.f * c; return [[p.F / q, 'That is the weight in newtons. Divide by 9.81.'], [p.F / G / s, 'The rolling drag is missing.'], [p.F / G, 'That would be a rover that hangs in the air. The slope is missing.'],
      [p.F / (G * (c + p.f * s)), 'Sine and cosine are swapped.']]; },
    mean: (p, a) => a <= 6 ? 'The launcher alone weighs about 6 kg. So nothing is left for a rover.' : `The launcher takes about 6 kg of it. ${nice(a - 6, 1)} kg are left for the rover.` },

  { id: 'tipping', name: 'When the rover tips over', unit: 'N', topic: 'forces', fig: 'tip', tol: .04,
    short: 'Two turning forces around the front wheels',
    gen: r => ({ m: pick(r, 3, 15, .5), b: pick(r, 24, 40, 2) }),
    ref: { m: 5, b: 30 }, real: 'With 30 cm between the axles: 22 N for a 3 kg rover, 27 N for 5 kg, 40 N for 10 kg, 53 N for 15 kg. Calculated.',
    story: () => 'The line pulls forward, high above the ground. At which pull do the rear wheels lift? Level ground, launcher in the middle.',
    given: p => [['Rover alone', p.m + ' kg, balance point in the middle'], ['Launcher', '6 kg, 1.5 cm in front of the middle'], ['Between the axles', p.b + ' cm'], ['The line pulls at a height of', '57 cm, as a lever arm']],
    ans: p => tipBy(p).F,
    steps: p => { const t = tipBy(p); return [['The rover turns around the front wheels. How far behind them is the rover\'s weight? And the launcher\'s?', `rover ${p.b} / 2 = ${nice(t.r * 100, 0)} cm\nlauncher ${nice(t.r * 100, 0)} - 1.5 = ${nice(t.l * 100, 1)} cm`],
      ['Weight times lever arm holds the rover down.', `rover ${p.m} × 9.81 × ${nice(t.r, 2)} = ${nice(t.A)} N m\nlauncher 6 × 9.81 × ${nice(t.l, 3)} = ${nice(t.B)} N m`],
      ['Add them.', `${nice(t.A)} + ${nice(t.B)} = ${nice(t.A + t.B)} N m`],
      ['The line tips it with pull times height. At the limit both are equal.', `${nice(t.A + t.B)} / 0.57 = ${nice(t.F)} N`]]; },
    traps: p => { const t = tipBy(p); return [[t.A / .57, 'The launcher is missing. It holds the rover down too.'], [t.F / G, 'The weights have to be in newtons. Multiply by 9.81.'], [(p.m + 6) * G * p.b / 100 / .57, 'You took the whole distance between the axles. The balance point is near the middle.'],
      [(p.m + 6) * G * t.r, 'That is the turning force that holds it down, about. Now divide by the height of the line.'], [t.A + t.B, 'That is the turning force that holds it down. Now divide by the height of the line.']]; },
    mean: (p, a) => `So never pull with more than two thirds of it, ${nice(a * 2 / 3, 0)} N, and test it by hand first. ${a < 38 ? 'In settled garden soil this rover would tip before the dart lets go.' : 'In settled garden soil the dart should let go first, but only just.'}` },

  { id: 'post', name: 'Stress in the post of the line', unit: 'N/mm²', topic: 'dart', fig: 'post', tol: .05,
    short: 'The small post in the tail that takes the whole pull',
    gen: r => ({ F: pick(r, 30, 75, 5), h: pick(r, 2.6, 4, .2), d: pick(r, 5, 7, .2) }),
    ref: { F: 75, h: 3, d: 5.8 }, real: 'At 75 N, 3 mm free and 5.8 mm thick: 12.1 N/mm². Across the layers we allow 20. So the factor is 1.65, one of the lowest in the dart.',
    story: () => 'The line pulls on the middle of a short post. The post is half round and held at both ends. How big is the stress at its edge?',
    given: p => [['Pull of the line', p.F + ' N'], ['Free length of the post', nice(p.h, 1) + ' mm'], ['Thickness', nice(p.d, 1) + ' mm'], ['Bending, careful case', 'M = F × length / 4'], ['Half round post', 'W = 0.19 × r³']],
    ans: p => p.F * p.h / 4 / (.19 * (p.d / 2) ** 3),
    steps: p => { const M = p.F * p.h / 4, r = p.d / 2, W = .19 * r ** 3; return [['How strongly does the pull bend the post? Stay in millimetres.', `M = ${p.F} × ${nice(p.h, 1)} / 4 = ${nice(M)} N mm`],
      ['How well does its shape resist? The radius is half of the thickness.', `r = ${nice(r, 1)} mm\nW = 0.19 × ${nice(r, 1)}³ = ${nice(W)} mm³`],
      ['Stress is bending divided by W.', `${nice(M)} / ${nice(W)} = ${nice(M / W)} N/mm²`]]; },
    traps: p => { const a = p.F * p.h / 4 / (.19 * (p.d / 2) ** 3); return [[a / 8, 'You took the thickness as the radius. The radius is half of it.'], [a / 2, 'That is the friendly case, with both ends held stiff. The careful case divides by 4.'], [a * 4, 'The 4 is missing. The post is held at both ends, so it bends less.'],
      [p.F / (Math.PI * p.d ** 2 / 8), 'That is force divided by area. But the post is bent, not stretched.']]; },
    mean: (p, a) => { const s = 20 / a; return `The post is printed standing up, so the layers can come apart. We allow 20 N/mm² there. That is a factor of ${nice(s, 1)}. ${s < 1 ? 'Too thin: this post would break in our sum.' : s < 1.5 ? 'That is too little to feel safe.' : 'It holds in the sum. A pull test with weights must show it.'}`; } },

  { id: 'battery', name: 'How long the battery lasts', unit: 'h', topic: 'safe', fig: 'battery', tol: .03,
    short: 'Volts times amp hours, and not to the last drop',
    gen: r => ({ ah: one(r, [2.2, 3, 4, 5.2, 6, 8]), w: pick(r, 14, 30, 1) }),
    ref: { ah: 5.2, w: 25 }, real: 'The rover battery, 5.2 Ah, with a computer that takes 25 W: a bit under 2 hours. From data sheets, not measured.',
    story: () => 'The computer on the rover runs all the time. How long does the battery last?',
    given: p => [['Battery', `11.1 V, ${p.ah} Ah`], ['Use only', '80 % of it'], ['The computer takes', p.w + ' W']],
    ans: p => 11.1 * p.ah * .8 / p.w,
    steps: p => [['How much energy is in it? Volts times amp hours gives watt hours.', `11.1 × ${p.ah} = ${nice(11.1 * p.ah)} Wh`],
      ['An empty lithium battery is a broken battery. Use 80 %.', `${nice(11.1 * p.ah)} × 0.8 = ${nice(11.1 * p.ah * .8)} Wh`],
      ['Watt hours divided by watts gives hours.', `${nice(11.1 * p.ah * .8)} / ${p.w} = ${nice(11.1 * p.ah * .8 / p.w)} h`]],
    traps: p => [[11.1 * p.ah / p.w, 'You emptied the battery completely. Use only 80 %.'], [p.ah * .8 / p.w, 'The volts are missing. Amp hours alone are not energy.'], [60 * 11.1 * p.ah * .8 / p.w, 'That is in minutes. The answer is asked in hours.'], [p.w / (11.1 * p.ah * .8), 'You divided the wrong way round.']],
    mean: (p, a) => `That is ${Math.round(a * 60)} minutes. One draw of the springs takes less than 1 Wh. So the computer empties the battery, not the shots.` },
];

function throwBy(v) {
  const vx = v * Math.cos(rad(34)), vy = v * Math.sin(rad(34)), t = (vy + Math.sqrt(vy * vy + 2 * G * .47)) / G;
  return { vx, vy, t, x: vx * t, lost: .5 * (.46 / .255) * t * t };
}
function tipBy(p) {
  const r = p.b / 200, l = r - .015, A = p.m * G * r, B = 6 * G * l;
  return { r, l, A, B, F: (A + B) / .57 };
}

// what somebody typed: "4,8", "4.8 m" and "1 200" all count; anything else is not a number
function readNumber(s) {
  const t = String(s).trim().replace(/\s+(?=\d)/g, '').replace(',', '.').replace(/[−–]/g, '-');
  const m = t.match(/^-?(\d+\.?\d*|\.\d+)(?=\s*([a-zA-Z/²³%° ]*)$)/);
  return m ? parseFloat(m[0]) : NaN;
}
// right, or the usual mistake that fits best, or nothing known
function checkSum(sum, p, x) {
  const a = sum.ans(p), near = (u, t) => Math.abs(x - u) <= t * Math.abs(u);
  if (near(a, sum.tol)) return { ok: true, a };
  const hit = sum.traps(p).find(([u]) => near(u, .015));
  if (hit) return { ok: false, a, say: hit[1] };
  if (near(a, .12)) return { ok: false, a, say: 'Very close. Look for a rounding that came too early, or a small number that is missing.' };
  return { ok: false, a, say: x > a ? 'Too big. Look at the units first, then at each step.' : 'Too small. Look at the units first, then at each step.' };
}

if (typeof module !== 'undefined') module.exports = { SUMS, G, SPRING, nice, readNumber, checkSum, throwBy, tipBy };
