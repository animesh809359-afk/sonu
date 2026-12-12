import json, sys, time, urllib.request, urllib.parse, os
from concurrent.futures import ThreadPoolExecutor
cache = json.load(open('meta.json')) if os.path.exists('meta.json') else {}
dois = [l.strip() for f in sys.argv[1:] for l in open(f) if l.strip()]
def get(d):
    if d.lower() in cache: return d, cache[d.lower()]
    url = "https://api.crossref.org/works/" + urllib.parse.quote(d, safe="")
    for a in range(4):
        try:
            m = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "ref-check/1.0 (mailto:none)"}), timeout=40))["message"]
            keep = {k: m.get(k) for k in ["DOI","title","author","container-title","volume","issue","page","article-number","published-print","published-online","issued","type","publisher","editor","short-container-title"]}
            return d, keep
        except urllib.error.HTTPError as e:
            if e.code == 404: return d, {"error": "404"}
            time.sleep(2)
        except Exception as e:
            time.sleep(2)
    return d, {"error": "fail"}
with ThreadPoolExecutor(6) as ex:
    for d, m in ex.map(get, dois):
        cache[d.lower()] = m
json.dump(cache, open('meta.json','w'), ensure_ascii=False)
def short(m):
    if 'error' in m: return m['error']
    au = m.get('author') or []
    a = au[0].get('family', au[0].get('name','?')) if au else '?'
    y = (m.get('published-print') or m.get('published-online') or m.get('issued'))['date-parts'][0][0]
    return f"{a} {len(au)}au {y} | {(m.get('title') or [''])[0][:90]} | {(m.get('container-title') or [''])[0][:40]} {m.get('volume')}:{m.get('page') or m.get('article-number')}"
for d in dois: print(d, '=>', short(cache[d.lower()]))
