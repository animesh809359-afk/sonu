import re, json, sys
from bib import E, R, cite_paren, cite_narr, bib_runs, sortkey
files = sys.argv[1:-1]; out = sys.argv[-1]
KEY = r'[a-z]+[0-9]{4}[a-z]?'
used = []; unknown = set()
def use(k):
    if k not in R: unknown.add(k); return False
    if k not in used: used.append(k)
    return True
def paren(m):
    parts = [p.strip() for p in m.group(1).split(';')]
    res = []
    for p in parts:
        mm = re.match(r'^(.*?)(' + KEY + r')$', p)
        if mm and mm.group(2) in R:
            use(mm.group(2)); res.append(mm.group(1) + cite_paren(mm.group(2)))
        else:
            if mm: unknown.add(mm.group(2))
            res.append(p)
    return '(' + '; '.join(res) + ')'
def narr(m):
    k = m.group(1)
    if use(k): return cite_narr(k)
    return m.group(0)
def resolve(t):
    t = re.sub(r'\[([^\[\]]*?' + KEY + r'[^\[\]]*)\]', paren, t)
    t = re.sub(r'@(' + KEY + r')', narr, t)
    return t
def runs(t):
    t = resolve(t)
    out = []
    for i, seg in enumerate(re.split(r'\*([^*]+)\*', t)):
        if seg: out.append([seg, i % 2 == 1])
    return out
blocks = []
for f in files:
    lines = open(f, encoding='utf-8').read().split('\n')
    i = 0
    while i < len(lines):
        l = lines[i].rstrip()
        if not l.strip(): i += 1; continue
        if l.startswith('#C '):
            a, b = l[3:].split('|'); blocks.append({'t': 'chapter', 'a': a, 'b': b})
        elif l.startswith('### '): blocks.append({'t': 'h3', 'text': l[4:]})
        elif l.startswith('## '): blocks.append({'t': 'h2', 'text': l[3:]})
        elif l.startswith('TABLE|'):
            _, cap, widths = l.split('|'); rows = []
            i += 1
            while lines[i].strip() != 'ENDTABLE':
                cells = lines[i].strip().strip('|').split('|')
                rows.append([runs(c.strip()) for c in cells]); i += 1
            blocks.append({'t': 'table', 'caption': cap, 'widths': [int(x) for x in widths.split(',')], 'rows': rows})
        elif l.startswith('- '): blocks.append({'t': 'bullet', 'runs': runs(l[2:])})
        elif re.match(r'^\d+\) ', l): blocks.append({'t': 'num', 'n': l.split(')')[0], 'runs': runs(l.split(') ', 1)[1])})
        else: blocks.append({'t': 'p', 'runs': runs(l)})
        i += 1
bib = [bib_runs(k) for k in sorted(used, key=sortkey)]
json.dump({'blocks': blocks, 'bib': bib}, open(out, 'w'), ensure_ascii=False)
print('cited:', len(used), 'of', len(R), '| unknown keys:', sorted(unknown))
print('uncited:', sorted(set(R) - set(used)))
