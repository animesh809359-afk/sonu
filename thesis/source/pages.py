import json, re, subprocess, sys
pdf, js, out = sys.argv[1], sys.argv[2], sys.argv[3]
n = int(re.search(r'Pages:\s+(\d+)', subprocess.run(['pdfinfo', pdf], capture_output=True, text=True).stdout).group(1))
norm = lambda s: re.sub(r'\s+', ' ', s.replace('*', '').replace('­', '')).strip()
pages = [norm(subprocess.run(['pdftotext', '-f', str(i), '-l', str(i), pdf, '-'], capture_output=True, text=True).stdout) for i in range(1, n + 1)]
lot = next(i for i, t in enumerate(pages) if t.startswith('LIST OF TABLES'))
start = next(i for i, t in enumerate(pages) if i > lot and t.startswith('CHAPTER 1'))
D = json.load(open(js)); P = {}; cur = start; missing = []
items = []
for b in D['blocks']:
    if b['t'] == 'chapter': items.append((b['a'], b['a']))
    elif b['t'] in ('h2', 'h3'): items.append((b['text'], norm(b['text'])))
    elif b['t'] == 'table':
        m = re.match(r'(Table \d+\.\d+)', b['caption']); items.append((m.group(1), norm(b['caption'])[:45]))
items.append(('BIBLIOGRAPHY', 'BIBLIOGRAPHY'))
for key, needle in items:
    for i in range(cur, n):
        t = pages[i]
        ok = t.startswith(needle) if key.startswith('CHAPTER') or key == 'BIBLIOGRAPHY' else needle in t
        if ok:
            P[key] = i - start + 1; cur = i; break
    else:
        missing.append(key)
json.dump(P, open(out, 'w'), indent=0, ensure_ascii=False)
print('body starts at PDF page', start + 1, '| entries', len(P), '| missing', missing)
print({k: P[k] for k in ('CHAPTER 1', 'CHAPTER 2', 'BIBLIOGRAPHY')}, {k: v for k, v in P.items() if k.startswith('Table')})
