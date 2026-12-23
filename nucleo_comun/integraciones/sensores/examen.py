"""Examen SENSORES. Uso: examen.py serie [desarrollo]. Con «desarrollo» todo ocurre dentro del primer tercio."""
import csv, glob, json, os, sys, time
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import numpy as np
from ad_sensores import N, Sensores
DATOS = os.path.join(AQUI, '..', '..', '..', 'interacciones_recuperadas', 'XXXV', 'datos')
SERIES = sorted(os.path.basename(f)[:-4] for f in glob.glob(DATOS + '/*.csv'))


def bits(serie):
    with open(os.path.join(DATOS, serie + '.csv')) as f: v = [float(r[-1]) for r in list(csv.reader(f))[1:]]
    t = len(v) // 3; u = sorted(v[:t])[int(t * .95)]; return np.array([x > u for x in v], int), t


class Oraculo:
    def __init__(s, b, desde, hasta): s.b, s.d, s.h, s.log = b, desde, hasta, []
    def __call__(s, i, j):
        assert s.d <= i < j <= s.h and j - i <= 16, 'pregunta ilegal'
        s.log.append((i, j)); return bool(s.b[i:j].any())


def aprende(b):
    """Política aprendida solo con b (primer tercio)."""
    ad = Sensores(b, b, lambda i, j: bool(b[i:j].any()))
    return ad, N.aprende(ad, range(0, len(b) - 1, ad.largo), riesgo=.01)


def prueba(b, t, pol, comprueba=True):
    """Recorre b[t:] tramo a tramo. Lo no preguntado vale −1 y el adaptador falla si lo lee."""
    con = np.concatenate([b[:t], np.full(len(b) - t, -1)]); o = Oraculo(b, t, len(b)); ad = Sensores(b[:t], con, o)
    mot = N.Ejecutor(ad, pol, riesgo=.01); i, coste, tr = t, 0.0, []
    while i < len(b):
        n0 = len(o.log); nodo, c = mot.caso(i); x = nodo.e[1]; con[i:i + len(x)] = x; i += len(x); coste += c; tr.append((len(x), len(o.log) - n0))
    assert np.array_equal(con, b) and coste == len(o.log)
    return len(o.log), tr


if __name__ == '__main__':
    serie = sys.argv[1]; b, t = bits(serie); des = 'desarrollo' in sys.argv
    if des: b = b[:t]; t = int(.65 * t)
    t0 = time.time(); ad, pol = aprende(b[:t]); t1 = time.time(); g, tr = prueba(b, t, pol)
    r = dict(serie=serie, n=len(b) - t, unos=int(b[t:].sum()), unos_aprender=int(b[:t].sum()), periodo=ad.p, politica=pol.d['tipo'], accion=pol.d.get('accion'), nucleo=g, exacto=True, seg_aprender=round(t1 - t0, 1), seg_examen=round(time.time() - t1, 1))
    for a in ('una', 'mitad'): r['siempre_' + a] = prueba(b, t, N.Politica(tipo='regla', rasgo=0, signo=0, umbral=1, accion=a))[0]
    if not des:
        os.makedirs(AQUI + '/' + os.environ['VERSION'], exist_ok=True); json.dump(dict(r, tramos=tr), open(f"{AQUI}/{os.environ['VERSION']}/{serie}.json", 'w')); json.dump(pol.d, open(f"{AQUI}/{os.environ['VERSION']}/politica_{serie}.json", 'w'))
    print(json.dumps(r), flush=True)
