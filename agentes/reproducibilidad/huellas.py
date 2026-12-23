"""Comprueba todas las listas de SHA-256 de las pruebas. Solo lectura. Separa: correcto, cambiado, falta."""
import re, json, hashlib
from pathlib import Path
M = Path(__file__).resolve().parent; R = M.parent.parent; S = Path('/private/tmp/claude-501/s/042050857586/scratchpad')
D = [p for p in sorted(R.iterdir()) if p.is_dir() and (p.name.endswith('_05B') or p.name in ('wl27_prueba', 'wl28_salida', 'votos_cifar10h', 'tres_ideas', 'campana_4bits', 'codec_contra_estandar', 'politicas_contexto'))]
lin = re.compile(r'^([0-9a-f]{64})\s+(?:\d+\s+)?[* ]?(.+?)\s*$'); cache = {}
def h(p):
    if p not in cache:
        k = hashlib.sha256()
        with open(p, 'rb') as f:
            while b := f.read(1 << 22): k.update(b)
        cache[p] = k.hexdigest()
    return cache[p]
L = []
for d in D:
    for f in sorted(d.rglob('*')):
        if f.is_file() and f.stat().st_size < 2e6 and re.search(r'sha256|SHA256|CONGELADO', f.name) and f.suffix not in ('.py', '.json'):
            E = [m.groups() for l in f.read_text(errors='replace').splitlines() if (m := lin.match(l))]
            if not E: L.append(dict(lista=str(f.relative_to(R)), entradas=0)); continue
            # la lista no dice desde que carpeta se hizo: se usa la base en que mas archivos existen
            bases = [f.parent, d, R, f.parent / 'resultados', S / d.name.replace('_05B', '')]
            b = max(bases, key=lambda b: sum((b / n).exists() for _, n in E))
            r = dict(lista=str(f.relative_to(R)), entradas=len(E), base=str(b).replace(str(R), 'R').replace(str(S), 'SCRATCH'), correctos=0, cambiados=[], faltan=[])
            for s, n in E:
                p = b / n
                if not p.exists(): r['faltan'].append(n[-90:])
                elif h(p) == s: r['correctos'] += 1
                else: r['cambiados'].append(n[-90:])
            L.append(r)
json.dump(L, open(M / 'salidas/huellas.json', 'w'), indent=1, ensure_ascii=False)
for r in L: print(r['lista'], '|', r['entradas'], '|', r.get('base'), '| bien', r.get('correctos'), '| cambiados', len(r.get('cambiados', [])), r.get('cambiados', [])[:8], '| faltan', len(r.get('faltan', [])), r.get('faltan', [])[:6])
V = [r for r in L if r['entradas']]; print('TOTAL listas', len(V), 'entradas', sum(r['entradas'] for r in V), 'bien', sum(r['correctos'] for r in V), 'cambiados', sum(len(r['cambiados']) for r in V), 'faltan', sum(len(r['faltan']) for r in V))
