"""Resumen del examen con las cuentas del anexo de REGLAS.md (auditoria 04). Uso: resumen.py carpeta [quien=inventora] [segundos_por_observacion=0.02]
Cada comparacion usa los mundos que tienen LAS DOS maquinas, y dice cuantos faltan. Unidad: la vida. Error de la que se juzga: 960; error de la otra: empate."""
import json, glob, sys, math, collections as C
from scipy.stats import t as T
ORDEN = ['nueva', 'agente', 'compresor', 'memoria', 'otra', 'inventora', 'referencia']
def lee(D):
    R = C.defaultdict(dict); rotas = []
    for f in sorted(glob.glob(D + '/ex_*.jsonl')):
        for l in open(f):
            try: r = json.loads(l)
            except ValueError: rotas.append(f); continue
            z = R[r['q'], r['v'], r['k']]; assert r['maquina'] not in z, ('repetido', f, r['k']); z[r['maquina']] = r
    return R, rotas
def total(r, so): return (960. if r['coste'] >= 960 else r['obs']) + (r['seg'] + max(r['entre'], 0.)) / so
def compara(R, q, a, b, so=.02):
    "a frente a b: d = ln(coste b) - ln(coste a), media por vida y t entre vidas"
    qs = {q} if isinstance(q, str) else set(q); todos = [k for k in R if k[0] in qs and (a in R[k] or b in R[k])]; N = [k for k in todos if a in R[k] and b in R[k]]; V = C.defaultdict(list); G = C.defaultdict(list); emp = 0
    for k in N:
        x, y = R[k][a], R[k][b]
        if y.get('error') and not x.get('error'): emp += 1; V[k[1]].append(0.); G[k[1]].append(0.); continue
        V[k[1]].append(math.log(y['coste'] / x['coste'])); G[k[1]].append(math.log(total(y, so) / total(x, so)))
    def ic(V):
        z = [sum(v) / len(v) for v in V.values()]; n = len(z); m = sum(z) / n
        if n < 2: return m, -math.inf, math.inf
        e = T.ppf(.975, n - 1) * (sum((x - m) ** 2 for x in z) / (n - 1) / n) ** .5; return m, m - e, m + e
    if not N: return None
    m, lo, hi = ic(V); gt = ic(G)[0]; nl = [sum(R[k][x]['coste'] >= 960 and not (R[k][b].get('error') and not R[k][a].get('error')) for k in N) for x in (a, b)]
    zs = [sum(v) / len(v) for v in V.values()]
    return dict(por_vida=zs, mundos=len(N), faltan=len(todos) - len(N), vidas=len(V), ahorro=1 - math.exp(-m), lo=1 - math.exp(-lo), hi=1 - math.exp(-hi), total=1 - math.exp(-gt), no_llega=nl, empates=emp, gana=m >= -math.log(.9) and lo > 0 and gt >= 0 and nl[0] <= nl[1] + .05 * len(N))
def paso2(R, tipos, a, b, so=.02):
    "sexto universo: las vidas de todos los tipos juntas, y ademas el ahorro positivo en cada tipo"
    r = compara(R, tipos, a, b, so); cada = {q: compara(R, q, a, b, so) for q in tipos}; ok = all(x and x['ahorro'] > 0 for x in cada.values())
    if r: r['cada'] = {q: x and x['ahorro'] for q, x in cada.items()}; r['gana'] = r['gana'] and ok
    return r
def welch(con, sin):
    "control sin biblioteca: diferencia de d por vida (con - sin) e intervalo t de Welch. Tiene que quedar entero por encima de cero"
    f = lambda z: (sum(z) / len(z), sum((x - sum(z) / len(z)) ** 2 for x in z) / (len(z) - 1) / len(z)); (m, u), (n, w) = f(con), f(sin)
    gl = (u + w) ** 2 / (u * u / (len(con) - 1) + w * w / (len(sin) - 1)); e = T.ppf(.975, gl) * (u + w) ** .5; return m - n, m - n - e, m - n + e
if __name__ == '__main__':
    D = sys.argv[1]; a = sys.argv[2] if len(sys.argv) > 2 else 'inventora'; so = float(sys.argv[3]) if len(sys.argv) > 3 else .02; R, rotas = lee(D)
    ms = {m for x in R.values() for m in x}; ms = [m for m in ORDEN if m in ms] + sorted(ms - set(ORDEN)); p = lambda x: '-inf' if x == -math.inf else f'{100 * x:.0f} %'
    if rotas: print('LINEAS ROTAS en', sorted(set(rotas)))
    for q in sorted({k[0] for k in R}):
        print(q + ':', ', '.join(f"{m} {math.exp(sum(math.log(x[m]['coste']) for x in z) / len(z)):.0f} obs en {len(z)}" for m in ms for z in [[R[k] for k in R if k[0] == q and m in R[k]]] if z))
        for b in ms:
            r = compara(R, q, a, b, so) if b != a else None
            if r: print(f"   {a} frente a {b:15s} ahorro {p(r['ahorro']):>6s} [{p(r['lo'])}, {p(r['hi'])}]  con calculo {p(r['total']):>6s}  no llega {r['no_llega'][0]} y {r['no_llega'][1]}  {r['mundos']} mundos, {r['vidas']} vidas" + (f", FALTAN {r['faltan']}" if r['faltan'] else '') + (f", {r['empates']} empates por error" if r['empates'] else '') + ('' if b == 'referencia' else '  -> ' + ('incompleto' if r['faltan'] else 'no gana' if not r['gana'] else 'GANA' if r['vidas'] >= 24 else 'cumple las cuentas, pero con ' + str(r['vidas']) + ' vidas de 24 no decide')))
