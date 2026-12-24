"""The open data page (src/pages/data.html): both tables, both downloads and the text the page draws its figures from.
Everything comes out of the project's own lists. Without the project round the site, the copies in site/data are read instead."""
import csv, html, io, os, re

S = os.path.dirname(os.path.dirname(os.path.realpath(__file__))) + '/'
ROOT = os.path.dirname(os.path.dirname(S)) + '/'
STUCK = 'docs/next_version/who_gets_stuck/'
SOURCES = {'stuck_robots': [STUCK + 'cases.csv', STUCK + 'what_would_help/helps.csv'], 'small_anchors': ['docs/report/paper/anchors_table.csv']}
# our nine ideas: name of the column in helps.csv : the short words on the page
IDEAS = {'Notice slipping early, back off': 'notice early, drive back', 'Second robot with a hook or rope': 'a second robot with a rope', 'Line laid before entering, kept tight': 'a line laid before',
         'Winch on the robot, a person sets the anchor': 'a winch, and a person who sets its anchor', 'Wide foot or board under the wheels': 'a board under the wheels', 'Screw set at the edge': 'a screw set at the edge',
         'Grab hook for rails and pipes': 'a grab hook', 'Tail float': 'a float at the tail', 'Scoop': 'a scoop'}
GROUND = {'hard things: rubble, rails, pipes, gratings': 'hard things', 'mud or soft wet soil': 'mud', 'loose soil': 'loose soil', 'snow or ice': 'snow, ice', 'under water in a field or mine': 'under water', 'soft sea floor': 'sea floor', 'forest plants and logs': 'plants, logs', 'not stated': 'not said'}
END = {'people at the machine': 'people freed it', 'own drive': 'drove out itself', 'another robot': 'another robot', 'special equipment or digging': 'digging, equipment', 'never, machine lost': 'lost', 'source does not say': 'not said'}
ABOUT = {
    'stuck_robots': ['25 public reports of robots that got stuck. A collection, not a survey: the shares do not show how often things happen.',
        'Lines that begin with # explain the columns. Skip them when you read the file with a program.',
        'no: number of the case', 'who: the machine and its people, as the source describes them', 'when: date of the event, or of the report or paper', 'mass_kg: mass as the source gives it, in kg; "not stated" when it does not',
        'mass_group: OUR GROUPING of mass_kg', 'ground: the ground in the words of the source, shortened', 'ground_group: OUR GROUPING of ground', 'what_happened: shortened from the source', 'cost: what was lost, from the source', 'how_free: how it got free, from the source',
        'freed_group: OUR GROUPING of how_free', 'told_by: A = the team or the owner wrote it; B = somebody quoted by others, which is weaker', 'place_in_source: where to look in the source', 'link: the source; some cases have a second one after a semicolon',
        'ours: ...: OUR JUDGEMENT, made once by one reader: would this simple thing have helped? likely = the source itself shows it; maybe = it fits, the source does not show it; no; can not be judged', 'ours: why: OUR REASON for that judgement'],
    'small_anchors': ['Anchors that somebody measured, with their own mass and the force they held, and some designs of our own that are only calculated.',
        'Lines that begin with # explain the columns. Skip them when you read the file with a program.',
        'name: short name, ours', 'kind: OUR GROUPING', 'state: measured = pulled by the people in the source; calculated = a design of our own, never tested', 'own_mass_kg: mass of the part in the ground only, converted to kg', 'mass_as_printed: the mass as the source prints it',
        'force_N: mean or best value in newtons, converted by us', 'low_N, high_N: lowest and highest value where the source gives them', 'force_as_printed: the force as the source prints it', 'at_least: yes = some pulls were stopped while the anchor still held, so the force is a lower bound',
        'direction: level or up', 'soil: from the source, shortened', 'depth_mm: depth in the ground, empty when the source gives none', 'who: who measured it', 'year: year of the source', 'link: the source; for our own designs the file in our project', 'note: OUR REMARKS: what is not counted, and how good the number is'],
}


def read(text): return list(csv.DictReader(l for l in io.StringIO(text) if not l.startswith('#')))


def rows_of(name):
    """the rows out of the project's lists, or None when they are not there"""
    files = [ROOT + f for f in SOURCES[name]]
    if not all(map(os.path.exists, files)): return None
    first, *rest = [read(open(f, encoding='utf8', newline='').read()) for f in files]
    if rest:
        for a, b in zip(first, rest[0], strict=True):
            assert (a['no'], a['who']) == (b['no'], b['who']), a['no']
            a.update({f'ours: {i}': b[i] for i in IDEAS}, **{'ours: why': b['why']})
    return first


def as_csv(name, rows):
    out = io.StringIO(); w = csv.DictWriter(out, list(rows[0]), lineterminator='\n'); w.writeheader(); w.writerows(rows)
    return ''.join(f'# {l}\n' for l in ABOUT[name]) + out.getvalue()


def data(name):
    """rows and file text; writes site/data/NAME.csv when it has changed"""
    f, rows = f'{S}data/{name}.csv', rows_of(name)
    if rows is None: text = open(f, encoding='utf8').read(); return read(text), text
    text = as_csv(name, rows); os.makedirs(S + 'data', exist_ok=True)
    if not os.path.exists(f) or open(f, encoding='utf8').read() != text: open(f, 'w', encoding='utf8').write(text)
    return rows, text


e = lambda t: html.escape(str(t), quote=True)
num = lambda x: f'{x:.0f}' if x >= 100 else f'{x:.3g}'
def three(x):                                                                     # three figures are enough on the page, the file has all
    d = 10 ** max(0, len(str(int(x))) - 3); x = round(x / d) * d
    return f'{x:,.0f}'.replace(',', ' ') if x >= 100 else num(x)
def link(url, who, words='source'): return f'<a href="{e(url)}" rel="noopener" aria-label="Source: {e(who)}">{words}</a>'
def line(pairs): return ''.join(f'<p><b>{k}</b> {v}</p>' for k, v in pairs if v)
def head(cols): return '<thead><tr>' + ''.join(f'<th scope="col"{f" class={chr(34)}{c}{chr(34)}" if c else ""}{f" data-by={chr(34)}{by}{chr(34)}" if by else ""}>{t}</th>' for t, c, by in cols) + '</tr></thead>'


def stuck(rows):
    out = []
    for r in rows:
        kg = re.search(r'\d+(\.\d+)?', r['mass_kg']); kg = kg.group() if kg else ''
        links = r['link'].split(' ; '); have = lambda v: [w for i, w in IDEAS.items() if r[f'ours: {i}'] == v]
        likely, maybe = have('likely'), have('maybe')
        out.append(f'<tbody id="case-{r["no"]}" data-n="{r["no"]}" data-name="{e(r["who"])}" data-kg="{kg}" data-ground="{e(r["ground_group"])}" data-end="{e(r["freed_group"])}"><tr><th scope="row"><span>{e(r["who"])}</span></th><td class="r">{kg or "?"}</td><td>{GROUND[r["ground_group"]]}</td>'
            f'<td class="w">{END[r["freed_group"]]}</td><td class="w">{e("; ".join(likely)) or "nothing likely"}</td><td>{link(links[0], r["who"])}</td></tr><tr class="more"><td colspan="4">'
            + line([('What happened:', f'{e(r["what_happened"])} ({e(r["when"])}).'), ('Ground:', e(r['ground']) + '.'), ('Mass in kg:', '' if kg == r['mass_kg'] else e(r['mass_kg']) + '.'), ('What it cost:', e(r['cost']) + '.'), ('How it got free:', e(r['how_free']) + '.'),
                    ('Told by', {'A': 'the team or the owner.', 'B': 'somebody quoted by others, which is weaker.'}[r['told_by'][0]] + f' Look for: {e(r["place_in_source"])}.' + ''.join(' ' + link(u, r['who'], f'Link {i}') for i, u in enumerate(links[1:], 2))),
                    ('Our judgement, likely to have helped:', e(', '.join(likely) or 'none of our nine ideas') + '.'), ('Maybe:', e(', '.join(maybe) or 'none') + '.'), ('Why:', e(r['ours: why']) + '.')]) + '</td><td class="w" colspan="2"></td></tr></tbody>')
    return '<table class="open" id="t-stuck"><caption>' + f'{len(rows)} robots that got stuck. Mass in kg</caption>' + head([('Robot', '', 'name'), ('kg', 'r', 'kg'), ('Stuck on', '', 'ground'), ('How it ended', 'w', 'end'), ('Likely to have helped, our judgement', 'w', ''), ('Link', '', '')]) + ''.join(out) + '</table>'


def anchors(rows):
    out = []
    for i, r in enumerate(rows):
        m, f, ours = float(r['own_mass_kg']), float(r['force_N']), r['state'] == 'calculated'
        lo, hi = r['low_N'], r['high_N']
        out.append(f'<tbody id="anchor-{i + 1}" class="{"ours" if ours else "real"}" data-n="{i + 1}" data-name="{e(r["name"])}" data-kg="{m}" data-force="{f}" data-times="{f / m / 9.80665:.3f}" data-soil="{e(r["soil"])}" data-pull="{r["direction"]}" data-state="{r["state"]}"><tr><th scope="row"><span>{e(r["name"])}</span></th><td class="r">{num(m)}</td>'
            f'<td class="r">{"over " if r["at_least"] else ""}{three(f)}</td><td class="r w">{three(f / m / 9.80665)}</td><td class="w">{e(r["soil"])}</td><td class="w">{r["direction"]}</td><td>{"ours" if ours else link(r["link"], r["name"])}</td></tr><tr class="more"><td colspan="4">'
            + line([('Calculated by us, never tested.' if ours else 'Measured', '' if not ours else ' '), ('Measured by', '' if ours else f'{e(r["who"])}, {r["year"]}.'), ('What it is:', f'{e(r["kind"])}, pulled {r["direction"]}, in {e(r["soil"])}' + (f', {r["depth_mm"]} mm deep.' if r['depth_mm'] else '.')),
                    ('Force as printed:', e(r['force_as_printed']) + ('' if r['force_as_printed'].endswith('.') else '.') + (f' In newtons {three(float(lo))} to {three(float(hi))}.' if lo and hi else '')), ('Mass as printed:', e(r['mass_as_printed']) + '.'), ('Remarks:', e(r['note'].rstrip('.')) + '.')]) + '</td><td class="w" colspan="3"></td></tr></tbody>')
    real = sum(r['state'] == 'measured' for r in rows)
    return '<table class="open" id="t-anchors"><caption>' + f'{real} measured anchors, then {len(rows) - real} designs of ours that are only calculated. Mass in kg, force in newtons</caption>' + head([('Anchor', '', 'name'), ('kg', 'r', 'kg'), ('N', 'r', 'force'), ('Times its weight', 'r w', 'times'), ('Soil', 'w', 'soil'), ('Pulled', 'w', 'pull'), ('Link', '', '')]) + ''.join(out) + '</table>'


def fill(body):
    """puts tables, file texts and counts into the page; the marks are <!--table NAME-->, <!--file NAME--> and <!--count ground-->"""
    if '<!--table ' not in body: return body
    got = {n: data(n) for n in SOURCES}
    make = {'stuck_robots': stuck, 'small_anchors': anchors}
    body = re.sub(r'<!--table (\w+)-->', lambda m: make[m.group(1)](got[m.group(1)][0]), body)
    body = re.sub(r'<!--file (\w+)-->', lambda m: f'<textarea class="raw" id="raw-{m.group(1)}" readonly rows="8" spellcheck="false" aria-label="The file {m.group(1)}.csv as text">\n{html.escape(got[m.group(1)][1], quote=False)}</textarea>', body)
    a, b = got['stuck_robots'][0], got['small_anchors'][0]; n = {}
    for r in a: n[r['ground_group']] = n.get(r['ground_group'], 0) + 1
    words = '; '.join(f'{k} {v}' for k, v in sorted(n.items(), key=lambda q: -q[1]))
    for k, v in dict(cases=len(a), anchors=sum(r['state'] == 'measured' for r in b), ours=sum(r['state'] != 'measured' for r in b), lost=sum(r['freed_group'].startswith('never') for r in a), nomass=sum('not stated' in r['mass_kg'] for r in a), ground=words).items(): body = body.replace(f'<!--n {k}-->', str(v))
    return body
