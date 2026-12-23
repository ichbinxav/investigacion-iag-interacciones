"""Detector de desperdicio evitable a partir de un registro de operaciones.
Filas: (id, dia, tipo, clave, entrada, salida, coste)
  calculo : clave=función, entrada=huella de TODO lo declarado, salida=huella del resultado
  lectura : clave=fuente, salida=huella del valor
  guardado: clave=objeto
  uso     : clave=id de la operación cuyo resultado se consumió (coste 0)
  voto    : clave=decisión, entrada="k/n" (regla: sale 1 si hay al menos k unos de n), salida=0/1
Uso: detector.py candidatos registro.csv muestra.csv [--dias D]   -> qué hay que comprobar
     detector.py estima registro.csv muestra_etiquetada.csv [--dias D]
"""
import sys, csv, math
from functools import lru_cache
from collections import OrderedDict
import numpy as np
from scipy.stats import beta, t as tstud

ESTRATOS = ('repetido', 'sin_cambio', 'sin_uso', 'resto')   # estos se comprueban
EXACTO = 'tras_decidir'                                     # este se demuestra repitiendo el registro
CACHE = 200

def clasifica(filas, dias, cache=CACHE):
    """Un solo patrón por operación, así que los patrones se pueden sumar. Una pasada y media, memoria ~ claves vivas."""
    usados = {f[3] for f in filas if f[2] == 'uso'}
    visto, impuras = {}, set()
    for f in filas:                                   # testigo: misma entrada, salida distinta => hay entradas ocultas
        if f[2] == 'calculo' and f[1] < dias:
            if visto.setdefault((f[3], f[4]), f[5]) != f[5]: impuras.add(f[3])
    lru, ultimo, dec, pat = OrderedDict(), {}, {}, []
    for f in filas:
        i, d, tipo, clave, ent, sal, c = f
        if d >= dias or tipo == 'uso': continue
        p = 'resto'
        if tipo == 'calculo':
            q = (clave, ent)
            if q in lru:
                lru.move_to_end(q)
                if clave not in impuras: p = 'repetido'
            else:
                lru[q] = 1
                if len(lru) > cache: lru.popitem(last=False)
            if p == 'resto' and i not in usados: p = 'sin_uso'
        elif tipo == 'lectura':
            if ultimo.get(clave) == sal: p = 'sin_cambio'
            ultimo[clave] = sal
        elif tipo == 'guardado':
            if i not in usados: p = 'sin_uso'
        elif tipo == 'voto':
            k, n = map(int, ent.split('/')); u, r = dec.get(clave, (0, 0))
            p = EXACTO if (u >= k or u + n - r < k) else 'necesario'
            dec[clave] = (u + int(sal), r + 1)
        pat.append((i, d, tipo, p, c))
    return pat

def suelo_votos(filas, dias):
    """Coste mínimo de una prueba para cada decisión ya resuelta: nadie, ni sabiendo la respuesta, gasta menos."""
    g = {}
    for f in filas:
        if f[2] == 'voto' and f[1] < dias: g.setdefault((f[3], f[4]), []).append((int(f[5]), f[6]))
    tot = 0.
    for (_, e), v in g.items():
        k, n = map(int, e.split('/')); a = sorted(c for s, c in v if s); b = sorted(c for s, c in v if not s)
        tot += sum(a[:k]) if len(a) >= k else sum(b[:n-k+1])
    return tot

@lru_cache(None)
def cp(x, m, a):
    """Clopper-Pearson bilateral."""
    if m == 0: return 0., 1.
    return (float(beta.ppf(a/2, x, m-x+1)) if x else 0., float(beta.ppf(1-a/2, x+1, m-x)) if x < m else 1.)

tq = lru_cache(None)(lambda p, g: float(tstud.ppf(p, g)))

class Registro:
    def __init__(s, pat, dias):
        s.pat, s.dias = pat, dias
        s.c = np.array([p[4] for p in pat], float); s.d = np.array([p[1] for p in pat]); s.C = s.c.sum()
        s.tipo = np.array([p[2] for p in pat]); e = np.array([p[3] for p in pat])
        s.idx = {h: np.flatnonzero(e == h) for h in ESTRATOS + (EXACTO,)}
        s.w = {h: s.c[s.idx[h]].sum() for h in s.idx}
        s.dia = lambda sel, peso: np.bincount(s.d[sel], weights=peso, minlength=dias)

    def reparto(s, m):
        v = {h: s.w[h]*(.5 if h != 'resto' else .25) for h in ESTRATOS if s.w[h] > 0}; T = sum(v.values())
        libre = m - 15*len(v)
        return {h: 15 + int(libre*x/T) for h, x in v.items()}

    def muestrea(s, m, rng):
        """Al azar con reposición y probabilidad proporcional al coste, dentro de cada patrón."""
        return {h: s.idx[h][rng.choice(len(s.idx[h]), size=n, p=s.c[s.idx[h]]/s.w[h])] for h, n in s.reparto(m).items()}

    def estima(s, mu, et, a=.05):
        """et[h]: 1 si la operación comprobada era evitable. Todo como fracción del coste analizado."""
        r, p, izq, der, nh = {}, 0., 0., 0., max(1, len(mu))
        Y = s.dia(s.idx[EXACTO], s.c[s.idx[EXACTO]])
        for h, sel in mu.items():
            x, m, w = int(et[h].sum()), len(sel), s.w[h]/s.C
            l, u = cp(x, m, a/nh); r[h] = (w*x/m, w*l, w*u)
            l, u = cp(x, m, a); p += w*x/m; izq += (w*(x/m-l))**2; der += (w*(u-x/m))**2
            Y = Y + s.dia(sel, et[h]*s.w[h]/m)
        e = s.w[EXACTO]/s.C; r[EXACTO] = (e, e, e)
        r['TOTAL'] = (p+e, p+e-math.sqrt(izq), min(1., p+e+math.sqrt(der)))
        Cj = s.dia(np.arange(len(s.c)), s.c); D = s.dias; R = Y.sum()/Cj.sum()     # días = unidades
        se = math.sqrt(((Y-R*Cj)**2).sum()/(D-1)/D)/Cj.mean()
        q = tq(1-a/2, D-1)*se*math.sqrt(2)                                  # periodo futuro igual de largo
        r['PROXIMO_PERIODO'] = (R, max(0., min(R-q, r['TOTAL'][1])), min(1., max(R+q, r['TOTAL'][2])))   # nunca más estrecho que el del pasado
        return r

def lee(ruta):
    with open(ruta, newline='') as f:
        return [(r['id'], int(r['dia']), r['tipo'], r['clave'], r['entrada'], r['salida'], float(r['coste'])) for r in csv.DictReader(f)]

if __name__ == '__main__':
    if len(sys.argv) < 4: sys.exit(__doc__)
    filas = lee(sys.argv[2])
    dias = int(sys.argv[sys.argv.index('--dias')+1]) if '--dias' in sys.argv else max(f[1] for f in filas)  # el último día solo sirve para ver usos
    reg = Registro(clasifica(filas, dias), dias)
    if sys.argv[1] == 'candidatos':
        with open(sys.argv[3], 'w', newline='') as f:
            o = csv.writer(f); o.writerow(['pos', 'id', 'patron', 'evitable'])
            for h, sel in reg.muestrea(200, np.random.default_rng()).items():
                for i in sel: o.writerow([i, reg.pat[i][0], h, ''])
        print('Peso de cada patrón (techo, no desperdicio):', {h: round(w/reg.C, 4) for h, w in reg.w.items()})
        print('Rellena la columna "evitable" con 0 o 1 y usa "estima".')
    else:
        mu, et = {}, {}
        for r in csv.DictReader(open(sys.argv[3], newline='')):
            if r['evitable'] not in ('0', '1'): sys.exit('Falta una comprobación: no se puede dar intervalo.')
            mu.setdefault(r['patron'], []).append(int(r['pos'])); et.setdefault(r['patron'], []).append(int(r['evitable']))
        for h, (p, l, u) in reg.estima({h: np.array(v) for h, v in mu.items()}, {h: np.array(v) for h, v in et.items()}).items():
            print(f'{h:16s} {100*p:6.2f} %  [{100*l:6.2f}; {100*u:6.2f}]')
        sv = suelo_votos(filas, dias)
        if sv: print(f'Suelo demostrado de las decisiones por votos: {100*sv/reg.C:.2f} % del coste')
