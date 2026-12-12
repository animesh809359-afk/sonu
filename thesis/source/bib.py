import json, re, html, unicodedata
from refs import R
meta = json.load(open('/tmp/claude-0/s/456182216175/scratchpad/thesis/meta.json'))

def clean(s):
    if s is None: return ''
    s = re.sub(r'<[^>]+>', '', html.unescape(re.sub(r'<[^>]+>', '', str(s))))
    s = s.replace('®', '')
    s = s.replace('�', '-')
    return ' '.join(s.split())

def tcase(name):
    if name.isupper() and len(name) >= 2:
        return '-'.join(p.capitalize() for p in name.lower().split('-'))
    return name

def initials(given):
    given = clean(given).replace('.', '. ')
    out = []
    for part in given.split():
        sub = part.split('-')
        out.append('-'.join(p[0].upper() + '.' for p in sub if p))
    return ' '.join(out)

def year_of(m):
    for k in ('published-print', 'published-online', 'issued'):
        if m.get(k) and m[k].get('date-parts') and m[k]['date-parts'][0][0]:
            return m[k]['date-parts'][0][0]

def entry(key):
    v = R[key]; d = {'key': key}
    spec = v if isinstance(v, dict) else {'doi': v}
    m = meta.get(spec['doi'].lower()) if spec.get('doi') else None
    if m:
        auths = []
        for a in (m.get('author') or []):
            fam = tcase(clean(a.get('family') or a.get('name') or ''))
            auths.append((fam, initials(a.get('given', ''))))
        d.update(authors=auths, year=year_of(m), title=clean((m.get('title') or [''])[0]),
                 journal=clean((m.get('container-title') or [''])[0]), volume=clean(m.get('volume')),
                 issue=clean(m.get('issue')), pages=clean(m.get('page') or m.get('article-number')),
                 doi=spec['doi'], type=m.get('type'), publisher=clean(m.get('publisher')))
    for k, val in spec.items():
        if k == 'authors':
            d['authors'] = [(a.split(', ')[0], a.split(', ')[1] if ', ' in a else '') for a in val]
        elif k != 'doi':
            d[k] = val
    d['pages'] = (d.get('pages') or '').replace('-', '–')
    d['title'] = re.sub(r'\s*\.$', '', d.get('title') or '')
    return d

E = {k: entry(k) for k in R}

def surname_label(d):
    if d.get('cite'): first = d['cite']
    else: first = d['authors'][0][0]
    n = len(d['authors'])
    if n == 1: return first
    if n == 2: return f"{first} & {d['authors'][1][0]}"
    return f"{first} et al."

# disambiguation: same label + year -> initials if different first authors, else a/b
groups = {}
for k, d in E.items():
    groups.setdefault((surname_label(d), d['year']), []).append(k)
for (lab, yr), ks in groups.items():
    for k in ks: E[k]['label'] = lab; E[k]['suffix'] = ''
    if len(ks) > 1:
        inits = {E[k]['authors'][0][1] for k in ks}
        if len(inits) == len(ks):
            for k in ks: E[k]['label'] = (E[k]['authors'][0][1] + ' ' + lab).strip()
        else:
            for i, k in enumerate(sorted(ks, key=lambda k: E[k]['title'].lower())):
                E[k]['suffix'] = 'abcdefgh'[i]

def cite_paren(k): d = E[k]; return f"{d['label']}, {d['year']}{d['suffix']}"
def cite_narr(k): d = E[k]; return f"{d['label']} ({d['year']}{d['suffix']})"

def fmt_authors(d):
    if d.get('corp'): return d['corp'] + (f" ({d['authors'][0][0]})" if d['authors'][0][0] != d['corp'] else '')
    names = [f"{f}, {i}".strip().rstrip(',') for f, i in d['authors']]
    if len(names) > 20: names = names[:19] + ['…', names[-1]]
    if len(names) == 1: return names[0]
    return ', '.join(names[:-1]) + ', & ' + names[-1]

def bib_runs(k):
    """return list of (text, italic) runs"""
    d = E[k]; runs = []
    runs.append((f"{fmt_authors(d)} ({d['year']}{d['suffix']}). ", False))
    kind = d.get('kind') or ('book' if d.get('type') == 'monograph' else None)
    if kind == 'book':
        runs += [(d['title'], True), (f". {d.get('publisher','')}.", False)]
    elif kind == 'chapter':
        runs += [(d['title'] + '. In ', False), (d.get('editors', '') + ', ', False), (d['book'], True),
                 (f" (pp. {d['pages']}). {d.get('publisher','')}.", False)]
    elif kind == 'proc':
        runs += [(d['title'] + '. In ', False), (d['book'], True), (f" (pp. {d['pages']}).", False)]
    elif d.get('journal') is None and d.get('publisher'):
        runs += [(d['title'], True), (f". {d['publisher']}.", False)]
    else:
        runs.append((d['title'] + '. ', False))
        runs.append((d['journal'], True))
        if d.get('volume'):
            runs.append((', ', False)); runs.append((str(d['volume']), True))
            if d.get('issue'): runs.append((f"({d['issue']})", False))
        if d.get('pages'): runs.append((f", {d['pages']}", False))
        runs.append(('.', False))
    if d.get('doi'): runs.append((f" https://doi.org/{d['doi']}", False))
    elif d.get('url'): runs.append((f" {d['url']}", False))
    if d.get('note'): runs.append((f" {d['note']}", False))
    return runs

def sortkey(k):
    d = E[k]
    a = d.get('cite') or d['authors'][0][0]
    a = unicodedata.normalize('NFKD', a).encode('ascii', 'ignore').decode().lower()
    second = ' '.join(f for f, _ in d['authors'][1:3]).lower()
    return (a, len(d['authors']) > 2, second if len(d['authors']) <= 2 else '', d['year'], d['suffix'])

if __name__ == '__main__':
    for k in sorted(E, key=sortkey):
        print(k.ljust(18), cite_paren(k).ljust(36), ''.join(t for t, _ in bib_runs(k))[:260])
