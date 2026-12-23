"""Segunda fuente del examen: 30 noticias al azar por idioma, de Wikinews."""
import sys, json, time, hashlib, pickle, os, urllib.request, urllib.error, urllib.parse
from tokenizers import Tokenizer
T = Tokenizer.from_file(sys.argv[1])
def api(l, **p):
    u = f'https://{l}.wikinews.org/w/api.php?' + urllib.parse.urlencode(dict(p, format='json', action='query')); err = None
    for k in range(7):
        try: time.sleep(3); return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'corpus-builder/1.0'}), timeout=30))
        except urllib.error.HTTPError as e: err = e; time.sleep(max(int(e.headers.get('Retry-After') or 0), 20 * (k + 1)))
        except Exception as e: err = e; time.sleep(10 * (k + 1))
    raise err
for l in ('en', 'es', 'zh'):
    f = f'noticias.{l}.pkl'
    if os.path.exists(f): continue
    g, no, t = [], set(), 0
    while len(g) < 30 and t < 1500:
        t += 1
        for p in api(l, generator='random', grnnamespace=0, grnlimit=1, prop='extracts', explaintext=1).get('query', {}).get('pages', {}).values():
            s = p.get('extract', '').strip(); i = T.encode(s, add_special_tokens=False).ids
            if len(i) >= 513 and p['pageid'] not in no: no.add(p['pageid']); g.append(dict(idioma=l, pageid=p['pageid'], titulo=p['title'], sha256=hashlib.sha256(s.encode()).hexdigest(), ids=i[:513]))
    assert len(g) == 30, (l, len(g)); pickle.dump(g, open(f, 'wb')); print(l, 'noticias', len(g), 'peticiones', t, flush=True)
