import json, sys, time, urllib.request, urllib.parse
qs = [l.rstrip('\n') for l in open(sys.argv[1]) if l.strip()]
for q in qs:
    url = "https://api.crossref.org/works?rows=3&query.bibliographic=" + urllib.parse.quote(q)
    try:
        items = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "ref-check/1.0"}), timeout=40))["message"]["items"]
    except Exception as e:
        print("ERR", q, e); continue
    print("Q:", q)
    for it in items:
        au = it.get('author') or []
        a = au[0].get('family','?') if au else '?'
        y = (it.get('published-print') or it.get('published-online') or it.get('issued'))['date-parts'][0][0]
        print("   ", it['DOI'], '|', a, y, '|', (it.get('title') or [''])[0][:100], '|', (it.get('container-title') or [''])[0][:40], it.get('volume'), it.get('page'))
    time.sleep(3)
