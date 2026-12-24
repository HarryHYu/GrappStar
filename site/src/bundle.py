"""Turns the modules in js/ and scene/ into plain scripts in app/, so that the site also runs where a page has no address of
its own (a sandboxed frame, or a file opened by double click): there browsers refuse modules, fetch and masks from files.

app/site.js        everything in js/. <script src="app/site.js" data-run="js/home.js" defer> runs js/site.js, then that page's program
app/scene.js       the 3D scene with three.js, loaded when a page asks for it
app/scene-NN.js    the scene's data in pieces, as text, so that the progress bar still moves
app/sound.js       the short sounds of the film (scene/sound/ and media/sound/shot.mp3), loaded when somebody turns the sound on
css/edges.css      the torn edges of the ground
Knows only the import and export lines used here, and stops with an error at any other. js/ and scene/ stay the sources."""
import base64, glob, hashlib, os, re, urllib.parse

S = os.path.dirname(os.path.dirname(os.path.realpath(__file__))) + '/'
X = os.path.dirname(S[:-1]) + '/site_sources/'                        # the 3D scene and its data lie outside of site/: no visitor loads them, only app/ is made of them
put = lambda name: (X if name.startswith('scene/') else S) + name
PIECE = 330_000                                                          # bytes of data in one file, before it is text
SCENE = ['scene/vendor/three.min.js'] + sorted(f[len(X):] for f in glob.glob(X + 'scene/src/*.js')) + ['scene/data/files.js', 'scene/stage.js']
DATA = ['scene.json', 'scene.bin', 'launcher.bin']

LOADER = r'''(() => {
  const here = new URL('.', document.currentScript.src).href, first = document.currentScript.dataset.run, defs = {}, made = {}, asked = {}, pieces = {};
  const G = self.grappstar = {
    def(name, fn) { defs[name] = fn; },
    use(name) {
      if (made[name]) return made[name];
      if (!defs[name]) throw new Error('no ' + name);
      const out = made[name] = {};
      defs[name](out, G.use, G.load, G.fetch);
      return out;
    },
    // a plain script tag is the one thing that loads everywhere
    script(file) {
      return asked[file] ??= new Promise((ok, no) => {
        const s = document.createElement('script');
        s.src = here + file;
        s.onload = () => { s.remove(); ok(); };
        s.onerror = () => { s.remove(); delete asked[file]; no(new Error(file + ' did not load')); };
        document.head.append(s);
      });
    },
    async load(name) { if (!defs[name]) await G.script('scene.js'); return G.use(name); },
    piece(i, text) { pieces[i] = text; },
    // answers scene/src/load.js like fetch does, piece by piece
    async fetch(url) {
      const todo = [...G.parts[String(url).split('/').pop()]], got = todo.map(i => G.script(`scene-${String(i).padStart(2, '0')}.js`));
      got.forEach(p => p.catch(() => {}));
      return { ok: true, body: { getReader: () => ({ async read() {
        if (!todo.length) return { done: true };
        const i = todo.shift();
        await got.shift();
        const t = atob(pieces[i]), value = new Uint8Array(t.length);
        delete pieces[i];
        for (let k = 0; k < t.length; k++) value[k] = t.charCodeAt(k);
        return { done: false, value };
      } }) } };
    },
  };
  G.start = () => { G.use('js/site.js'); if (first) G.use(first); };
})();
'''


def names(text):
    """'a, b as c' -> [('a', 'a'), ('b', 'c')]"""
    out = []
    for n in filter(None, (x.strip() for x in text.replace('\n', ' ').split(','))):
        a, _, b = n.partition(' as ')
        out.append((a.strip(), (b or a).strip()))
    return out


def more(line):
    """the names after the first in 'A = 1, B = [2, 3], C = 4; ...' as far as the statement goes on this line"""
    out, depth, quote, i = [], 0, '', 0
    while i < len(line):
        c = line[i]
        if quote:
            i += c == '\\'
            quote = '' if c == quote else quote
        elif c in '\'"`':
            quote = c
        elif c in '([{':
            depth += 1
        elif c in ')]}':
            depth -= 1
        elif c == ';' and not depth or line[i:i + 2] == '//':
            break
        elif c == ',' and not depth:
            m = re.match(r',\s*([\w$]+)\s*=(?!=)', line[i:])
            if m:
                out.append(m.group(1))
        i += 1
    return out


def convert(name, given):
    src = open(put(name)).read()
    where = os.path.dirname(name)
    path = lambda p: os.path.normpath(os.path.join(where, p))
    want = []

    def imp(m):
        what, target = m.group(1).strip(), path(m.group(2))
        want.append((target, ['default'] if not what.startswith('{') else [a for a, _ in names(what[1:-1])]))
        if not what.startswith('{'):
            return f"const {what} = __use('{target}').default;"
        return 'const { ' + ', '.join(a if a == b else f'{a}: {b}' for a, b in names(what[1:-1])) + f" }} = __use('{target}');"

    src = re.sub(r"^import\s+(\{[^}]*\}|[\w$]+)\s+from\s+'([^']+)';", imp, src, flags=re.M)
    out = []
    src = re.sub(r'^export default ', '__out.default = ', src, count=1, flags=re.M)
    has = ['default'] if '__out.default = ' in src else []

    def exp(m):
        out.extend((n, n) for n in [m.group(2)] + (more(m.group(3)) if m.group(1) == 'const ' else []))
        return m.group(1) + m.group(2) + m.group(3)
    src = re.sub(r'^export ((?:async )?(?:const|function|class) )([\w$]+)([^\n]*)', exp, src, flags=re.M)

    def block(m):
        out.extend(names(m.group(1)))
        return ''
    src = re.sub(r'\bexport\s*\{([^{}]*)\};?', block, src)
    if name.startswith('scene/'):
        src = src.replace('import.meta.url', f"new URL('{name}', document.baseURI)")
    src = re.sub(r"\bimport\('([^']+)'\)", lambda m: f"__load('{path(m.group(1))}')", src)
    code = re.sub(r'/\*.*?\*/|//[^\n]*', '', src, flags=re.S) if 'vendor' not in name else ''
    bad = re.search(r'^\s*(import|export)\b.*|import\.meta|\bimport\(', code, re.M)
    assert not bad, (name, bad.group(0))
    given[name] = set(has + [b for _, b in out])
    tail = f"\nObject.assign(__out, {{ {', '.join(b if a == b else f'{b}: {a}' for a, b in out)} }});" if out else ''
    return f"grappstar.def('{name}', (__out, __use, __load, fetch) => {{ 'use strict';\n{src.rstrip()}{tail}\n}});\n", want


def files():
    """every made file and what is in it"""
    made, given, want = {}, {}, []
    js = sorted(f[len(S):] for f in glob.glob(S + 'js/*.js'))
    parts, pieces = {}, []
    for f in DATA:
        b = open(X + 'scene/data/' + f, 'rb').read()
        parts[f] = []
        for o in range(0, len(b), PIECE):
            parts[f].append(len(pieces))
            pieces.append(base64.b64encode(b[o:o + PIECE]).decode())
    for target, group, head, foot in (('app/site.js', js, LOADER, 'grappstar.start();\n'), ('app/scene.js', SCENE, '', '')):
        body = []
        for n in group:
            code, w = convert(n, given)
            body.append(code)
            want += [(n, t, x) for t, xs in w for x in xs]
        if head:
            head += f"grappstar.parts = {str(parts).replace(chr(39), chr(34))};\n"
        made[target] = '// Made by site/src/bundle.py. Change the sources in js/ and site_sources/scene/ and run site/src/build.py.\n' + head + ''.join(body) + foot
    for n, t, x in want:
        assert x in given.get(t, ()), f'{n} wants {x} from {t}'
    for i, p in enumerate(pieces):
        made[f'app/scene-{i:02d}.js'] = f"grappstar.piece({i}, '{p}');\n"
    made['app/sound.js'] = 'grappstar.sounds = {' + ','.join(f"{n}:'{base64.b64encode(open(f, 'rb').read()).decode()}'" for n, f in [('bang', S + 'media/sound/shot.mp3')] + [(os.path.basename(f)[:-4], f) for f in sorted(glob.glob(X + 'scene/sound/*.mp3'))]) + '};\n'
    made['css/edges.css'] = '/* Made by site/src/bundle.py from src/edges */\n:root{' + ';'.join(
        f'--edge{i}:url("data:image/svg+xml,{urllib.parse.quote(re.sub(r"\s+", " ", open(f"{S}src/edges/edge{i}.svg").read()).strip(), safe="~()*!. ,:;=/<>@&+$-_")}")' for i in (1, 2, 3)).replace('<', '%3C').replace('>', '%3E') + '}\n'
    return made


def write():
    made = files()
    os.makedirs(S + 'app', exist_ok=True)
    for f in glob.glob(S + 'app/*'):
        if f[len(S):] not in made:
            os.remove(f)
    for f, t in made.items():
        if not os.path.exists(S + f) or open(S + f).read() != t:
            open(S + f, 'w').write(t)
    return made
