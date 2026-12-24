#!/usr/bin/env python3
"""Opens the phone pages of the project in WebKit, the engine Safari is built on, in the width of a phone.

    python3 scripts/webkit_phone_test.py [--only enter,fix] [--shots FOLDER]

Every page is opened three ways: as a file, at 390 and 320 px over http, and inside a locked frame that may not store anything
(like a private web page). It looks for: errors, things wider than the screen, input fields with letters under 16 px (an iPhone zooms in
there), buttons under 28 px, fields that hide under the keyboard. For the forms it types numbers, saves, loads again and gets them out.
Needs Linux with:  sudo apt-get install webkit2gtk-driver xvfb gstreamer1.0-libav
This is WebKitGTK, not Safari on an iPhone: no real finger, no real keyboard, no download folder. All numbers typed here are MADE UP."""
import base64, functools, http.server, json, os, shutil, subprocess, sys, tempfile, threading, time, urllib.error, urllib.parse, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
PAGES = {                                                       # short name : file
    'fix': 'docs/build/fix_it/fix_it.html', 'enter': 'testkit/enter.html', 'pulls': 'docs/next_version/anchor_tests/results/ENTER_PULLS.html',
    'wires': 'docs/build/wire_guide_launcher.html', 'practice': 'docs/learn/practice/index.html', 'judges': 'docs/learn/judges/judges.html',
    **{'site_' + n: f'site/{n}.html' for n in ('index', 'next', 'try', 'data', 'films', 'why', 'launcher')},
    'shots': 'docs/report/rough_cut/shots.html', 'build3d': 'base/print_sets/BUILD_IN_3D.html', 'viewer': 'kedge/pub39/index.html', 'today': 'docs/build/today_page/today.html',
}
KEYBOARD = 336                                                  # height of an iPhone's keyboard with its bar, px
arg = lambda n: sys.argv[sys.argv.index(n) + 1] if n in sys.argv else ''
ROOT = os.path.abspath(arg('--root')) if arg('--root') else ROOT      # another folder with the same pages, for example the state of another branch
only, SHOTS = [x for x in arg('--only').split(',') if x], arg('--shots')
faults = []


def fault(page, text): faults.append((page, text)); print('  FAULT', text, flush=True)


# ---------- a window without a screen, a web server, the browser
def find_browser():
    for d in ('/usr/lib/x86_64-linux-gnu', '/usr/lib/aarch64-linux-gnu', '/usr/libexec', '/usr/lib64'):
        for v in ('webkit2gtk-4.1', 'webkit2gtk-4.0', 'webkitgtk-6.0'):
            if os.path.exists(f'{d}/{v}/MiniBrowser'): return f'{d}/{v}/MiniBrowser'


BROWSER = find_browser()
if not (shutil.which('WebKitWebDriver') and shutil.which('Xvfb') and BROWSER): sys.exit('Missing. Please install:  sudo apt-get install webkit2gtk-driver xvfb gstreamer1.0-libav')


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def copyfile(self, a, b):                                    # the browser may leave a page before all of it has arrived
        try: super().copyfile(a, b)
        except (BrokenPipeError, ConnectionResetError): pass
    def do_GET(self):
        if self.path == '/' + PAGES['viewer']:                  # a page without a head: whoever publishes it puts one round it
            t = b'<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">' + open(f'{ROOT}/{PAGES["viewer"]}', 'rb').read()
            self.send_response(200); self.send_header('Content-Type', 'text/html'); self.send_header('Content-Length', str(len(t))); self.end_headers(); self.wfile.write(t); return
        if not self.path.startswith('/__shell?'): return super().do_GET()
        q = dict(urllib.parse.parse_qsl(self.path.split('?', 1)[1])); lock = ' sandbox="allow-scripts"' if q.get('lock') else ''
        t = f'<!doctype html><body style="margin:0"><iframe id="f"{lock} src="/{q["src"]}" style="width:{q["w"]}px;height:{q["h"]}px;border:0;display:block"></iframe>'.encode()
        self.send_response(200); self.send_header('Content-Type', 'text/html'); self.send_header('Content-Length', str(len(t))); self.end_headers(); self.wfile.write(t)


server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=ROOT)); WEB = f'http://127.0.0.1:{server.server_port}'
threading.Thread(target=server.serve_forever, daemon=True).start()
TMP = tempfile.mkdtemp(prefix='webkit_'); env = {k: v for k, v in os.environ.items() if 'proxy' not in k.lower()}
r_, w_ = os.pipe(); xvfb = subprocess.Popen(['Xvfb', '-displayfd', str(w_), '-screen', '0', '1300x1100x24'], pass_fds=[w_], stderr=subprocess.DEVNULL)
env.update(DISPLAY=':' + os.read(r_, 9).decode().strip(), HOME=TMP, XDG_CONFIG_HOME=TMP, XDG_DATA_HOME=TMP, XDG_CACHE_HOME=TMP, GSETTINGS_BACKEND='memory', LIBGL_ALWAYS_SOFTWARE='1', WEBKIT_DISABLE_SANDBOX_THIS_IS_DANGEROUS='1', no_proxy='127.0.0.1')
PORT = server.server_port + 1 if server.server_port < 65000 else 5555
driver = subprocess.Popen(['WebKitWebDriver', f'--port={PORT}'], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
web = urllib.request.build_opener(urllib.request.ProxyHandler({}))


class Gone(Exception): pass


def ask(method, path, body=None):
    r = urllib.request.Request(f'http://127.0.0.1:{PORT}{path}', method=method, data=None if body is None else json.dumps(body).encode(), headers={'Content-Type': 'application/json'})
    try: return json.load(web.open(r, timeout=90))['value']
    except urllib.error.HTTPError as e:
        v = json.loads(e.read())['value']; raise Gone(f"{v.get('error')}: {v.get('message', '')[:200]} ({path.split('/')[-1]})")


class Tab:
    def __init__(self):
        self.inner = None
        for i in range(50):
            try: ask('GET', '/status'); break
            except (urllib.error.URLError, OSError): time.sleep(.1)
        self.s = '/session/' + ask('POST', '/session', {'capabilities': {'alwaysMatch': {'webkitgtk:browserOptions': {'binary': BROWSER, 'args': ['--automation']}}}})['sessionId']
        ask('POST', self.s + '/window/rect', {'width': 1200, 'height': 1000})
    def go(self, url): ask('POST', self.s + '/url', {'url': url})
    def js(self, code, *a): return ask('POST', self.s + '/execute/sync', {'script': code, 'args': list(a)})
    def frame(self, css=None):
        self.inner = css
        ask('POST', self.s + '/frame', {'id': None})
        if css: ask('POST', self.s + '/frame', {'id': self.find(css)})
    def find(self, css): return ask('POST', self.s + '/element', {'using': 'css selector', 'value': css})
    def id(self, css): return next(iter(self.find(css).values()))
    def click(self, css):                                       # like a finger: first scroll it to the middle, then touch it
        i = self.id(css); self.js("document.querySelector(arguments[0]).scrollIntoView({block:'center',behavior:'instant'})", css); ask('POST', f'{self.s}/element/{i}/click', {})
    def press(self, words, inside='body'):                      # the button with these words
        n = self.js("""const b=[...document.querySelectorAll(arguments[1]+' button,'+arguments[1]+' summary,'+arguments[1]+' a')].find(e=>e.offsetParent&&e.innerText.trim().startsWith(arguments[0]));if(!b)return 0;document.querySelectorAll('[data-wk]').forEach(e=>e.removeAttribute('data-wk'));b.setAttribute('data-wk',1);return 1""", words, inside)
        if not n: raise Gone(f'no button "{words}"')
        self.click('[data-wk]')
    def type(self, css, text, clear=True):
        i = self.id(css)
        if clear: ask('POST', f'{self.s}/element/{i}/clear', {})
        ask('POST', f'{self.s}/element/{i}/value', {'text': text})
    def wait(self, code, secs=20):
        t = time.time()
        while time.time() - t < secs:
            if self.js('return !!(' + code + ')'): return time.time() - t
            time.sleep(.1)
        raise Gone('waited in vain for ' + code[:80])
    def shot(self, name):
        if not SHOTS: return
        os.makedirs(SHOTS, exist_ok=True); was = self.inner; self.frame(); open(f'{SHOTS}/{name}.png', 'wb').write(base64.b64decode(ask('GET', self.s + '/screenshot')))
        if was: self.frame(was)
    def close(self):
        try: ask('DELETE', self.s)
        except Exception: pass


LOOK = """const w=document.documentElement.clientWidth,o=[],see=e=>{const r=e.getBoundingClientRect(),c=getComputedStyle(e);return r.width>0&&r.height>0&&c.visibility!=='hidden'&&c.opacity!=='0'},say=e=>(e.id?'#'+e.id:e.tagName.toLowerCase()+(e.className&&e.className.baseVal===undefined?'.'+String(e.className).split(' ')[0]:''))+' "'+(e.innerText||e.value||e.placeholder||e.getAttribute('aria-label')||'').trim().replace(/\\s+/g,' ').slice(0,28)+'"';
if(document.documentElement.scrollWidth>w+1)o.push('page is '+(document.documentElement.scrollWidth-w)+' px wider than the screen');
for(const e of document.querySelectorAll('input,textarea,select')){if(!see(e))continue;const t=(e.type||'').toLowerCase();if(!['checkbox','radio','range','file','button'].includes(t)&&parseFloat(getComputedStyle(e).fontSize)<16)o.push('letters under 16 px in '+say(e)+' ('+getComputedStyle(e).fontSize+')')}
const s=[...document.querySelectorAll('button,summary,select')].filter(e=>{const r=e.getBoundingClientRect();return see(e)&&(r.height<28||r.width<28)});if(s.length){const r=s[0].getBoundingClientRect();o.push('small to touch: '+say(s[0])+' '+Math.round(r.width)+' x '+Math.round(r.height)+(s.length>1?', and others':''))}
const k=document.getElementById('copy_note');if(k&&see(k))o.push('says "This copy may not work" although its program runs');const m=/.{0,30}(undefined|NaN|\\[object).{0,30}/.exec(document.body.innerText);if(m)o.push('broken words: '+m[0]);return [...new Set(o)]"""
ERRORS = "window.__e=window.__e||[];addEventListener('error',e=>__e.push(e.message||String(e.target&&(e.target.src||e.target.href))),true);addEventListener('unhandledrejection',e=>__e.push('promise: '+(e.reason&&e.reason.message||e.reason)))"


def look(tab, page, where):
    if page == 'viewer' and where.startswith('file'): return    # wide window, made for a computer there, and without its model: viewer() looks at that
    for x in tab.js(LOOK): fault(page, f'{where}: {x}')
    for x in tab.js('return window.__e||[]'): fault(page, f'{where}: error {x}')


def field_and_keyboard(tab, page, css, high):
    """the field comes into view and stays above the keyboard: 336 px of the screen are gone when it is open"""
    tab.click(css); time.sleep(.3)
    b = tab.js("const e=document.querySelector(arguments[0]),r=e.getBoundingClientRect(),t=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);return [r.top,r.bottom,scrollY,document.documentElement.scrollHeight-innerHeight,!!t&&(t===e||e.contains(t)||t.contains(e))]", css)
    if b[1] > high - KEYBOARD and b[2] + (b[1] - (high - KEYBOARD)) > b[3] + KEYBOARD: fault(page, f'{css} cannot be scrolled above the keyboard')
    if not b[4]: fault(page, f'{css} is covered by something')


# ---------- what the student does on each page. Each flow starts on the opened page; keeps = False inside the locked frame
CATCH = """window.__files=[];const u=URL.createObjectURL.bind(URL);URL.createObjectURL=b=>{const n=__files.length;__files.push({size:b.size,text:null});if(b.text)b.text().then(t=>__files[n].text=t.slice(0,4000));return u(b)}"""


def again(tab, url, inner):
    tab.frame(); tab.go(url)
    if inner: tab.frame('#f')
    tab.js(ERRORS); time.sleep(1)


def enter(tab, page, where, high, keeps, back):
    """the stick test by hand: two tries, a comma in the number, then reload and copy"""
    rows = lambda: tab.js("return Object.values(data.rows).flat().length")
    for g in tab.js("return [...document.querySelectorAll('[id^=go_]')].map(e=>'#'+e.id)"):      # every test once: its first screen and the one after it
        tab.click(g); time.sleep(.25); look(tab, page, f'{where}, {g}')
        if tab.js("const b=document.querySelector('#go');return !!b&&b.getAttribute('aria-disabled')!=='true'"): tab.click('#go'); time.sleep(.25); look(tab, page, f'{where}, {g}, begun')
        for i in range(6):
            if tab.js("return !!document.querySelector('#go_T9')"): break
            tab.click('#nav_home' if tab.js("return !!document.querySelector('#nav_home')") else '#back'); time.sleep(.2)
    tab.click('#go_T9'); time.sleep(.3)
    for i in range(60):
        if rows() >= 2: break
        s = tab.js("return at.s"); look(tab, page, f'{where}, screen "{s}"')
        if s == 'setup':
            for e in tab.js("return [...document.querySelectorAll('main input')].filter(e=>e.offsetParent&&!e.value&&e.type!=='checkbox').map(e=>'#'+e.id)"): field_and_keyboard(tab, page, e, high); tab.type(e, '12', False)
        if tab.js("return !!document.querySelector('#num')"):
            tab.type('#num', '2,5'); got = tab.js("return document.querySelector('#num').value")
            if got not in ('2,5', '2.5'): fault(page, f'{where}: typed 2,5 and the field shows {got}')
        while tab.js("const b=[...document.querySelectorAll('main input[type=checkbox]')].find(e=>!e.checked&&e.offsetParent);if(!b)return 0;document.querySelectorAll('[data-ck]').forEach(e=>e.removeAttribute('data-ck'));b.setAttribute('data-ck',1);return 1"): tab.click('[data-ck]')
        go = tab.js("const b=[...document.querySelectorAll('#go,#save,#next')].find(e=>e.offsetParent&&e.getAttribute('aria-disabled')!=='true');return b?'#'+b.id:''") or tab.js("return document.querySelector('.pick button,[data-soil],[data-kind],main .row button')?'.pick button,[data-soil],[data-kind],main .row button':''")
        if not go: raise Gone('no way on at ' + s)
        tab.click(go); time.sleep(.2)
    if rows() < 2: tab.shot(f'{page}_{where.replace(" ", "_")}_stuck'); raise Gone('two tries did not get saved, stands at ' + tab.js("return at.s+' '+document.querySelector('main').innerText.slice(0,160)"))
    if keeps:
        time.sleep(.6); back()
        if rows() != 2: fault(page, f'{where}: 2 tries saved, {rows()} there after loading again')
    for i in range(6):
        if tab.js("return !!document.querySelector('#nav_home')"): break
        tab.click('#back'); time.sleep(.2)
    for words in ('Results', 'Copy'):
        tab.press(words, '#act'); time.sleep(.4); look(tab, page, f'{where}, screen "{words}"')
    tab.shot(f'{page}_{where.replace(" ", "_")}_copy'); out = tab.js("return document.querySelector('main').innerText+[...document.querySelectorAll('textarea')].map(e=>e.value).join()")
    print('   copy screen:', ' '.join(out.split())[:160])


def pulls(tab, page, where, high, keeps, back):
    n = lambda: tab.js("return document.querySelectorAll('#list tr').length")
    for e in ('#round', '#kg', '#note'): field_and_keyboard(tab, page, e, high)
    tab.type('#kg', '4,5'); tab.click('#save'); time.sleep(.5)
    if n() != 1: raise Gone('4,5 kg was not saved: ' + tab.js("return document.querySelector('#msg').innerText"))
    if keeps:
        time.sleep(.4); back()
        if n() != 1: fault(page, f'{where}: 1 pull saved, {n()} there after loading again')
    tab.js(CATCH); tab.click('#csv'); time.sleep(.6); f = tab.js('return __files'); text = f and f[0]['text'] or tab.js("return document.querySelector('#text').value")      # in a frame it copies instead of saving a file
    if '4.5' not in text: fault(page, f'{where}: the saved table does not hold 4.5: {text[:80]!r}')
    tab.click('#copy'); time.sleep(.4); t = tab.js("return [document.querySelector('#copy').textContent,document.querySelector('#text').value]")
    if '4.5' not in t[1]: fault(page, f'{where}: nothing to copy')
    print('   copy button says:', t[0]); look(tab, page, where + ', after a pull'); tab.shot(f'{page}_{where.replace(" ", "_")}_table')


def fix(tab, page, where, high, keeps, back):
    field_and_keyboard(tab, page, '#find', high); tab.type('#find', 'thing snapped'); time.sleep(.3)
    hits = tab.js("return document.querySelectorAll('.find .menu button').length")
    if not hits: fault(page, f'{where}: no answer to "thing snapped"')
    tab.js("window.scrollTo(0,0)"); r = tab.js("const b=document.querySelector('.find .menu button');if(!b)return 0;return b.getBoundingClientRect().top")
    look(tab, page, where + ', search'); tab.click('.find .menu button'); time.sleep(.4); title = tab.js("return document.querySelector('h1,h2').innerText"); look(tab, page, where + ', a page')
    if keeps:
        back(); now = tab.js("return document.querySelector('h1,h2').innerText")
        if now != title: fault(page, f'{where}: was at "{title}", after loading again at "{now}"')
    tab.press('Danger now'); time.sleep(.3); look(tab, page, where + ', danger')


def wires(tab, page, where, high, keeps, back):
    tab.press('Begin'); time.sleep(.3)
    for i in range(12):
        look(tab, page, f'{where}, step {i}')
        if tab.js("return document.querySelectorAll('input[type=checkbox][data-t]').length"): break
        was = tab.js('return document.body.innerText'); tab.click('#next'); t = time.time()
        while tab.js('return document.body.innerText') == was and time.time() - t < 5: time.sleep(.1)
    box = 'input[type=checkbox][data-t]'
    if not tab.js("return !!document.querySelector(arguments[0])", box): tab.shot(f'{page}_{where.replace(" ", "_")}_stuck'); raise Gone('no tick in 12 steps, stands at ' + tab.js("return document.body.innerText.slice(0,120)"))
    tab.js("document.querySelector(arguments[0]).click()", box); time.sleep(.5); name = tab.js("return document.querySelector(arguments[0]).dataset.t", box)
    if keeps:
        back()
        if name not in tab.js("return localStorage.getItem('wire-guide-launcher')||''"): fault(page, f'{where}: the tick is gone after loading again')


def practice(tab, page, where, high, keeps, back):
    tab.click('#start'); time.sleep(.4); look(tab, page, where + ', question'); tab.press('Write key words'); time.sleep(.3)
    field_and_keyboard(tab, page, '#own', high); tab.type('#own', 'MADE UP words'); time.sleep(.5); tab.click('#open'); time.sleep(.4); look(tab, page, where + ', check')
    tab.press('Sums', 'body'); time.sleep(.4); look(tab, page, where + ', sums')
    for x in tab.js("return [...document.querySelectorAll('input')].filter(e=>e.offsetParent&&e.id&&/text|number/.test(e.type)).map(e=>'#'+e.id)")[:2]: field_and_keyboard(tab, page, x, high)


def judges(tab, page, where, high, keeps, back):
    tab.click('#own'); time.sleep(.4); look(tab, page, where + ', own numbers'); f = tab.js("const t=[...document.querySelectorAll('textarea')].filter(e=>e.offsetParent);return t.map(e=>'#'+e.id)")
    if not f: raise Gone('no field for the own numbers')
    field_and_keyboard(tab, page, f[-1], high); field_and_keyboard(tab, page, f[0], high); tab.type(f[0], '4,5 kg MADE UP'); time.sleep(.6)
    if keeps:
        back(); tab.click('#own'); time.sleep(.4)
        if 'MADE UP' not in tab.js("return document.querySelector(arguments[0]).value", f[0]): fault(page, f'{where}: the own number is gone after loading again')


def shots(tab, page, where, high, keeps, back):
    tab.js("document.querySelector('#f_cart').click()"); t = tab.js("return '#'+[...document.querySelectorAll('textarea')].find(e=>e.offsetParent).id")
    field_and_keyboard(tab, page, t, high); tab.type(t, 'MADE UP'); time.sleep(.4)
    if keeps:
        back()
        if not tab.js("return document.querySelector('#f_cart').checked&&document.querySelector(arguments[0]).value==='MADE UP'", t): fault(page, f'{where}: tick or note is gone after loading again')
    tab.click('#copy'); time.sleep(.4); look(tab, page, where + ', copy')
    if 'MADE UP' not in tab.js("return document.querySelector('#text').value"): fault(page, f'{where}: the note is not in the text to copy')


PAINTED = "const c=document.querySelector('canvas');if(!c)return 'no canvas';return new Promise(ok=>requestAnimationFrame(()=>{const k=document.createElement('canvas');k.width=k.height=40;const x=k.getContext('2d');x.drawImage(c,0,0,40,40);const d=x.getImageData(0,0,40,40).data,s=new Set();for(let i=0;i<d.length;i+=4)s.add(d[i]+','+d[i+1]+','+d[i+2]);ok(s.size)}))"


def build3d(tab, page, where, high, keeps, back):
    tab.wait("window.B3DAPI&&document.querySelector('#load').hidden", 30); tab.click('#next'); t0 = time.time()
    while 'Step 2' not in tab.js("return document.body.innerText") and time.time() - t0 < 8: time.sleep(.2)
    t = tab.js("return document.body.innerText")
    if 'Step 2' not in t: fault(page, f'{where}: Next does not go on')
    if keeps:
        back()
        if 'Step 2' not in tab.js("return document.body.innerText"): fault(page, f'{where}: begins again after loading again')
    print('   canvas, size:', tab.js("const c=document.querySelector('canvas'),r=c.getBoundingClientRect();return [r.width,r.height,!!(c.getContext('webgl2')||c.getContext('webgl'))]"))


def viewer(tab, page, where, high, keeps, back):
    """its model lies in files beside it: they load from a web page, not from a file. Then the page must say so"""
    time.sleep(4); n = tab.js("return document.querySelectorAll('#list .part').length"); said = 'did not load' in tab.js("return document.querySelector('#hint').textContent")
    if where in ('file', 'locked frame'):
        if not n and not said: fault(page, f'{where}: no model, and no word about it')
        print('   model:', 'there' if n else 'not there, and the page says so')
    elif not n: fault(page, f'{where}: the model does not load')
    if high <= 844 and n and where != 'file': tab.click('#toggle'); time.sleep(.5); look(tab, page, where + ', panel'); tab.click('#toggle'); time.sleep(.4)


def today(tab, page, where, high, keeps, back):
    for i in range(tab.js("return [...document.querySelectorAll('button')].filter(e=>e.offsetParent).length")):
        if tab.js("const b=[...document.querySelectorAll('button')].filter(e=>e.offsetParent)[arguments[0]];if(!b||b.disabled)return 0;b.click();return 1", i): time.sleep(.12); look(tab, page, f'{where}, button {i + 1}')


def nothing(*a): pass


FLOWS = dict(enter=enter, pulls=pulls, fix=fix, wires=wires, practice=practice, judges=judges, shots=shots, build3d=build3d, viewer=viewer, today=today)


def main():
    tab = Tab()
    try:
        for page, file in PAGES.items():
            if only and page not in only: continue
            print(f'\n{page}  {file}', flush=True); seen = len(faults)
            tab.close(); tab = Tab()                                # a fresh browser: after a download its window gets lower
            for where, w, h, lock in (('file', 0, 0, 0), ('390 px', 390, 844, 0), ('320 px', 320, 568, 0), ('locked frame', 390, 844, 1)):
                url = f'file://{ROOT}/{file}' if not w else f'{WEB}/__shell?src={file}&w={w}&h={h}' + ('&lock=1' if lock else '')
                try:
                    tab.frame(); t = time.time(); again(tab, url, w); print(f'  {where}: open after {time.time() - t - 1:.1f} s', flush=True)
                    if not lock:                                        # begin with empty stores
                        tab.js("try{localStorage.clear()}catch(e){};return new Promise(ok=>{if(!indexedDB.databases)return ok();indexedDB.databases().then(d=>Promise.all(d.map(x=>new Promise(y=>{const q=indexedDB.deleteDatabase(x.name);q.onsuccess=q.onerror=q.onblocked=y}))).then(()=>ok()),()=>ok());setTimeout(ok,2000)})"); again(tab, url, w)
                    look(tab, page, where + ', first screen'); tab.js("return document.fonts?document.fonts.ready.then(()=>1):1")
                    FLOWS.get(page, nothing)(tab, page, where, h or 844, not lock, lambda: again(tab, url, w))
                    look(tab, page, where + ', at the end'); tab.shot(f'{page}_{where.replace(" ", "_")}')
                except Gone as e: fault(page, f'{where}: {e}')
                except (urllib.error.URLError, OSError) as e:
                    fault(page, f'{where}: the browser does not answer any more ({e})'); tab.close(); tab = Tab()
            if len(faults) == seen: print('  fine')
    finally:
        tab.close(); driver.kill(); xvfb.kill(); server.shutdown(); shutil.rmtree(TMP, ignore_errors=True)
    print(f'\n{len(faults)} faults' + ''.join(f'\n  {p}: {n} times  {t}' for (p, t), n in sorted(count(faults).items())))
    sys.exit(bool(faults))


def count(list_):                                               # the same fault on many screens is one line
    out = {}
    for p, t in list_: k = (p, t.split(': ', 1)[-1]); out[k] = out.get(k, 0) + 1
    return out


if __name__ == '__main__': main()
