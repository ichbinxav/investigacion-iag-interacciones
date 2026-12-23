"""Coreano, arabe e hindi: 40 articulos nuevos por idioma (examen) y entradillas al azar para contar frecuencias. Una peticion cada 3 s."""
import sys, json, time, hashlib, pickle, os, urllib.request, urllib.error, urllib.parse
from tokenizers import Tokenizer
T = Tokenizer.from_file(sys.argv[1]); usados = {(x['idioma'], x['pageid']) for x in json.load(open(sys.argv[2]))}
def api(l, **p):
    u = f'https://{l}.wikipedia.org/w/api.php?' + urllib.parse.urlencode(dict(p, format='json', action='query')); err = None
    for k in range(7):
        try: time.sleep(3); return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'corpus-builder/1.0'}), timeout=30))
        except urllib.error.HTTPError as e: err = e; time.sleep(max(int(e.headers.get('Retry-After') or 0), 20 * (k + 1)))
        except Exception as e: err = e; time.sleep(10 * (k + 1))
    raise err
enc = lambda s: T.encode(s, add_special_tokens=False).ids
for l in ('ko', 'ar', 'hi'):
    f = f'examen.{l}.pkl'
    if not os.path.exists(f):
        g, c = [], {}
        while len(g) < 40:
            r = api(l, list='recentchanges', rctype='new', rcnamespace=0, rcshow='!redirect', rclimit=500, rcprop='title|sizes|timestamp|ids', **c)
            for x in r['query']['recentchanges']:
                if len(g) >= 40: break
                if x['newlen'] < 5000 or (l, x['pageid']) in usados: continue
                usados.add((l, x['pageid'])); p = next(iter(api(l, prop='extracts', explaintext=1, pageids=x['pageid'])['query']['pages'].values())); s = p.get('extract', '').strip(); i = enc(s)
                if len(i) >= 513: g.append(dict(idioma=l, pageid=x['pageid'], creado=x['timestamp'], titulo=p['title'], sha256=hashlib.sha256(s.encode()).hexdigest(), ids=i[:513]))
            if 'continue' not in r: break
            c = {'rccontinue': r['continue']['rccontinue']}
        assert len(g) == 40, (l, len(g)); pickle.dump(g, open(f, 'wb')); print(l, 'examen', len(g), flush=True)
    f = f'frecuencia.{l}.pkl'
    if not os.path.exists(f):
        no = {q for a, q in usados if a == l}; g, n = [], 0
        while n < 150000:
            for p in api(l, generator='random', grnnamespace=0, grnlimit=20, prop='extracts', exintro=1, explaintext=1, exlimit=20).get('query', {}).get('pages', {}).values():
                i = enc(p.get('extract', '').strip())
                if i and p['pageid'] not in no: no.add(p['pageid']); g.append(dict(idioma=l, pageid=p['pageid'], ids=i)); n += len(i)
        pickle.dump(g, open(f, 'wb')); print(l, 'frecuencia', len(g), n, flush=True)
