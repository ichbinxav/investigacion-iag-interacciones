import sys, json, time, itertools, numpy as np
from detector import *
from genera import genera, TIPOS
D, M = 14, 200; BUSCA, SELLO = .03, .25        # gasto supuesto del remedio: 0,03 unidades por búsqueda; 0,25 por preguntar «¿ha cambiado?» (leer = 1)
def uno(tipo, sem, nA, ruido=0., cambio=None):
    filas, v = genera(tipo, sem, cambio_en=cambio)
    hist = [f for f in filas if f[1] <= D]                      # el día 15 solo sirve para ver usos tardíos
    t0 = time.perf_counter(); pat = clasifica(hist, D); reg = Registro(pat, D); seg = time.perf_counter()-t0
    y = np.array([v[p[0]] for p in pat]); C = reg.C
    ver = {h: float((reg.c*y)[reg.idx[h]].sum()/C) for h in reg.idx}; tot = float((reg.c*y).sum()/C)
    fut = [(f[6], v[f[0]]) for f in filas if D <= f[1] < 2*D and f[2] != 'uso']; futuro = sum(c*z for c, z in fut)/sum(c for c, _ in fut)
    assert abs(ver[EXACTO]-reg.w[EXACTO]/C) < 1e-12               # lo exacto tiene que ser exacto
    gasto = {'repetido': BUSCA*(reg.tipo == 'calculo').sum()/C, 'sin_cambio': SELLO*(reg.tipo == 'lectura').sum()/C}
    rng = np.random.default_rng([sem, sorted(TIPOS).index(tipo)]); o = []
    for a in range(nA):
        mu = reg.muestrea(M, rng); et = {h: np.where(rng.random(len(s)) < ruido, 1-y[s], y[s]) for h, s in mu.items()}
        r = reg.estima(mu, et); n = sum(map(len, mu.values()))
        b = rng.choice(len(pat), size=n, p=reg.c/C); x = int(y[b].sum()); l, u = cp(x, n, .05)
        dentro = lambda k, z: r[k][1]-1e-9 <= z <= r[k][2]+1e-9
        rec = [h for h in gasto if h in r and r[h][1] > gasto[h]]
        o.append((all(dentro(h, ver[h]) for h in mu), dentro('TOTAL', tot), r['TOTAL'][2]-r['TOTAL'][1], l <= tot <= u, u-l, dentro('PROXIMO_PERIODO', futuro),
                  r['PROXIMO_PERIODO'][2]-r['PROXIMO_PERIODO'][1], any(ver[h] < gasto[h] for h in rec), len(rec), sum(reg.c[s].sum() for s in mu.values())/C, r['TOTAL'][0]-tot, x/n-tot))
    o = np.array(o, float); sv = suelo_votos(hist, D)/C; vt = reg.c[reg.tipo == 'voto'].sum()/C
    return dict(tipo=tipo, semilla=sem, filas=len(hist), seg=seg, verdad=tot, por_patron=ver, peso={h: float(w/C) for h, w in reg.w.items()}, futuro=futuro, suelo_votos=sv, votos=float(vt),
                cob_patrones=o[:, 0].mean(), cob_total=o[:, 1].mean(), ancho=float(np.median(o[:, 2])), cob_rival=o[:, 3].mean(), ancho_rival=float(np.median(o[:, 4])), cob_futuro=o[:, 5].mean(), cob_futuro1=o[0, 5], ancho_futuro=float(np.median(o[:, 6])),
                rec_mala=o[:, 7].mean(), recs=o[:, 8].mean(), coste_audit=o[:, 9].mean(), ecm=float((o[:, 10]**2).mean()), ecm_rival=float((o[:, 11]**2).mean()))
def comprueba():
    # mínimo de prueba para k de n, contra fuerza bruta sobre todos los subconjuntos, n<=6 y costes distintos
    q = 0
    for n in range(1, 7):
        for k in range(1, n+1):
            for vv in itertools.product((0, 1), repeat=n):
                c = [(3*i*i+i) % 7+1 for i in range(n)]; r = sum(vv) >= k; mejor = 1e9
                for S in range(1 << n):
                    u = sum(vv[i] for i in range(n) if S >> i & 1); f = n-bin(S).count('1')
                    if (u >= k) == (u+f >= k): mejor = min(mejor, sum(c[i] for i in range(n) if S >> i & 1))
                assert mejor == suelo_votos([(str(i), 0, 'voto', 'd', f'{k}/{n}', str(vv[i]), c[i]) for i in range(n)], 1); q += 1
    print('mínimos comprobados por fuerza bruta:', q)
def tabla(R, titulo):
    print(f'\n{titulo}\ntipo        verdad  candidatos  cobPat cobTot ancho | rival cob ancho | cobFut ancho | recMala recs audit')
    for t in list(TIPOS)+['TODOS']:
        g = [x for x in R if t in ('TODOS', x['tipo'])]
        if not g: continue
        m = lambda k: np.mean([x[k] for x in g]); md = lambda k: np.median([x[k] for x in g])
        cand = np.mean([sum(w for h, w in x['peso'].items() if h != 'resto') for x in g])
        print(f"{t:11s} {m('verdad'):.3f}  {cand:.3f}      {m('cob_patrones'):.3f}  {m('cob_total'):.3f}  {md('ancho'):.3f} | {m('cob_rival'):.3f} {md('ancho_rival'):.3f}  | {m('cob_futuro1'):.3f} {md('ancho_futuro'):.3f} | {m('rec_mala'):.3f} {m('recs'):.2f} {m('coste_audit'):.3f}")
    print('ECM patrones/ECM rival', round(np.mean([x['ecm'] for x in R])/np.mean([x['ecm_rival'] for x in R]), 3), ' µs por fila', round(1e6*sum(x['seg'] for x in R)/sum(x['filas'] for x in R), 2))
if __name__ == '__main__':
    modo = sys.argv[1]; t0 = time.time()
    if modo == 'ajuste': comprueba(); casos = [(t, s, 40, 0., None) for t in TIPOS for s in range(3)]
    if modo == 'examen': casos = [(t, s, 20, 0., None) for s in range(1000, 1015) for t in TIPOS]
    if modo == 'romper': casos = [(t, s, 20, .05, None) for s in range(2000, 2008) for t in TIPOS] + [(t, s, 20, 0., 14) for s in range(3000, 3008) for t in TIPOS]
    R = []
    with open(modo+'.jsonl', 'w') as f:
        for c in casos:
            R.append(uno(*c)); f.write(json.dumps(R[-1])+'\n'); f.flush()
            if time.time()-t0 > 28: print('PARADO por tiempo en', len(R), 'de', len(casos)); break
    if modo == 'romper': tabla(R[:56], '5 % de comprobaciones equivocadas'); tabla(R[56:], 'Cambio de régimen el día 14')
    else: tabla(R, modo)
    print('segundos', round(time.time()-t0, 1))
