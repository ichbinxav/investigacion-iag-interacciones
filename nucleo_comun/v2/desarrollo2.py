"""Medidas de la versión 2 en la mitad de desarrollo. Cada orden tarda menos de un minuto y guarda lo que saca en desarrollo.jsonl.
  caminos APP              calcula y guarda los recorridos (repetir hasta que diga «completo»)
  v1 APP SEMILLA...        la versión 1 congelada
  v2 APP SEMILLA...        la versión 2 y los rivales, con los mismos casos de ajuste (70 %) y de juicio (30 %)
  techo APP [clase]        suelo certificado de coste
  pruebas [cuál]           comprobaciones del núcleo sin ninguna aplicación
  resumen [CÓDIGO DESDE HASTA]  tabla con lo guardado (por defecto, la versión actual de nucleo2.py y las semillas 20 a 25)"""
import sys, os, json, time, math, random
import numpy as np
import banco2 as K
N, N1, B = K.N, K.N1, K.B
SALIDA = os.path.join(K.AQUI, 'desarrollo.jsonl')
import hashlib
CODIGO = hashlib.sha256(open(os.path.join(K.AQUI, 'nucleo2.py'), 'rb').read()).hexdigest()[:10]      # qué versión de nucleo2.py dio cada línea
def guarda(**d):
    d = dict(d, codigo=CODIGO); s = json.dumps(d, default=float, ensure_ascii=False); print(s[:300], flush=True); open(SALIDA, 'a').write(s + '\n')


def orden_v1(nom, sems):
    ad, D = K.desarrollo(nom)
    for sem in sems:
        p, g, f, t = K.v1(nom, ad, D, sem); np.savez(f'{K.TMP}/v1_{nom}_{sem}.npz', g=g, f=f)
        guarda(que='v1', app=nom, semilla=sem, coste=g.mean(), fallos=f.mean(), tipo=p.d['tipo'], regla={k: p.d[k] for k in ('rasgo', 'signo', 'umbral', 'accion') if k in p.d}, segundos=t)


def orden_v2(nom, sems):
    ad, D = K.desarrollo(nom); Call = K.caminos(nom, ad, D, plazo=0); r = K.RIESGO[nom]; assert Call is not None, 'faltan recorridos: ./… desarrollo2.py caminos ' + nom
    for sem in sems:
        t0 = time.time(); A, T = K.partes(D, sem); CA = K.trozo(Call, A, sem); CT = K.trozo(Call, T, 10 ** 6 + sem); i = np.arange(CT.n); ref = CT.cam[None]['G'][i, CT.cam[None]['L']]
        det = []; p = N.aprende(ad, [D[j] for j in A], r, semilla=sem, caminos=CA, detalle=det); t2 = time.time() - t0; g, f, _ = N.mide_caminos(p, CT)
        k = 15; R = [N.raiz(ad, D[j], CT.z[q]) for q, j in enumerate(T[:k])]; g_, f_, _ = N.mide(ad, N.Politica(**json.loads(json.dumps(p.d))), R); assert np.allclose(g_, g[:k]) and (f_ == f[:k]).all(), 'la política guardada no reproduce la medida'
        esc = [d for d in det if d.get('_pol') is p][0]['escalon']; acept = {}
        for d in det:
            if d.get('_pol') is not None: acept[d['escalon']] = min(acept.get(d['escalon'], np.inf), d['merito'])
        o = dict(que='comparacion', app=nom, semilla=sem, ajuste=len(A), juicio=len(T), riesgo=r, referencia=ref.mean(), v2=dict(coste=g.mean(), fallos=f.mean(), escalon=esc, politica=p.texto(), segundos=t2, mejor_por_escalon=acept))
        det2 = []; N.aprende(ad, [D[j] for j in A], r, semilla=sem, caminos=CA, detalle=det2, propuesta=K.PROPUESTA[nom], escalones=('fijas',))     # variante con la familia propuesta: solo cambia el primer escalón
        m = min([d for d in det2 + [d for d in det if d['escalon'] in ('elegida', 'aprendida', 'mixta')] if d.get('_pol') is not None], key=lambda d: d['merito']); gp, fp, _ = N.mide_caminos(m['_pol'], CT)
        o['v2_con_propuesta'] = dict(coste=gp.mean(), fallos=fp.mean(), escalon=m['escalon'], politica=m['_pol'].texto()); S = {'v2': g, 'v2 con propuesta': gp}; riv = {}
        for q, fam in K.familias(nom).items():
            pr = K.ajusta(fam, CA, r); a, b, _ = N.mide_caminos(pr, CT); S[q] = a; riv[q] = dict(coste=a.mean(), fallos=b.mean(), ajuste=pr.d.get('umbral', [None])[0])
        if nom == 'votos':
            ab = K.dos_rasgos(CA, r); a, b = K.mide_ab(*(ab or (99, 99)), CT); S['dos rasgos del competidor'] = a; riv['dos rasgos del competidor'] = dict(coste=a.mean(), fallos=b.mean(), ajuste=ab)
        else:
            t1 = time.time(); a, b, lam = K.d1(CA, CT, r); S['D1 del competidor'] = a; riv['D1 del competidor'] = dict(coste=a.mean(), fallos=b.mean(), ajuste=lam, segundos=time.time() - t1)
        f1 = f'{K.TMP}/v1_{nom}_{sem}.npz'
        if os.path.exists(f1): z = np.load(f1); S['v1'] = z['g']; o['v1'] = dict(coste=z['g'].mean(), fallos=z['f'].mean())
        o['rivales'] = riv; o['v2_entre'] = {q: K.razon(g, a) for q, a in S.items() if q not in ('v2',)}; o['v2_con_propuesta_entre'] = {q: K.razon(gp, a) for q, a in S.items() if q not in ('v2', 'v2 con propuesta')}
        o['pruebas'] = [{k: v for k, v in d.items() if k != '_pol'} for d in det if d['escalon'] in ('elegida', 'aprendida', 'mixta', 'referencia') or d.get('politica')]; o['segundos'] = time.time() - t0; guarda(**o)


def orden_techo(nom, clases):
    ad, D = K.desarrollo(nom); r = K.RIESGO[nom]
    for cl in clases:
        t0 = time.time(); Call = K.caminos(nom, ad, D, plazo=0) if cl == 'rasgos' else None; o = N.techo(ad, D, r, clase=cl, caminos=Call); guarda(que='techo', app=nom, riesgo=r, segundos=time.time() - t0, **o)


class Moneda(N.Adaptador):
    """Ejemplo mínimo: hacia qué lado está cargada una moneda (80 %), 15 tiradas como mucho. La referencia es la respuesta de las 15."""
    nombre = 'moneda'
    def __init__(s, P=.8, T=15): s.P, s.T, s.m = P, T, {}
    def tira(s, c):
        if c not in s.m: r = random.Random(c); lado = r.random() < .5; v = [1 if (r.random() < s.P) == lado else -1 for _ in range(s.T)]; s.m[c] = v, sum(v) > 0
        return s.m[c]
    def inicio(s, c): return c, 0, 0
    def acciones(s, e): return [('tirar', 1.0)] if e[1] < s.T else []
    def aplica(s, e, a): return e[0], e[1] + 1, e[2] + s.tira(e[0])[0][e[1]]
    def rasgos(s, e): return abs(e[2]), e[2]
    def fallo(s, e): return float((e[2] > 0) != s.tira(e[0])[1])
class Segura(Moneda):
    """exacto = True siguiendo el contrato al pie de la letra: puede_parar cuando el resultado ya es seguro, y sigue ofreciendo acciones."""
    exacto = True
    def puede_parar(s, e): return abs(e[2]) > s.T - e[1]
    def acciones(s, e): return [('tirar', 1.0), ('mirar dos veces', 2.5)] if e[1] < s.T else []
class Vacias(Moneda):
    """Uno de cada cuatro casos nace sin acciones."""
    def acciones(s, e): return [] if e[0] % 4 == 0 else Moneda.acciones(s, e)
    def fallo(s, e): return 0.0 if e[0] % 4 == 0 else Moneda.fallo(s, e)


def pruebas(cual):
    if cual in ('todas', 'cuentas'):
        from scipy.stats import beta, binom
        e = max(abs(N.cota(k, n, d) - beta.ppf(1 - d, k + 1, n - k)) for n in (50, 700, 2500, 10000, 40000, 10 ** 6) for k in (0, 1, 7, 40, n // 100, n // 10, n // 5) for d in (.05, .0167, 1e-4))
        print('cota = Clopper-Pearson de scipy, también con muchos casos (error máximo %.1e):' % e, e < 1e-9, '| ejemplos del auditor:', round(N.cota(990, 10000, .05), 6), round(N.cota(790, 40000, .05), 6), round(N.cota(1000, 5000, .05), 6))
        ok = all((binom.cdf(N.k_max(n, r, d), n, r) <= d * (1 + 1e-9)) and binom.cdf(N.k_max(n, r, d) + 1, n, r) > d and (N.cota(max(N.k_max(n, r, d), 0), n, d) <= r or N.k_max(n, r, d) < 0) and N.cota(N.k_max(n, r, d) + 1, n, d) > r
                 for n in (30, 495, 1101, 3601, 50000, 400000) for r in (.01, .02, .1) for d in (.05, .0125, 3e-4)); print('k_max es el mayor tope con cola <= d y equivale a cota <= r:', ok)
    if cual in ('todas', 'moneda'):
        ad = Moneda(); det = []; t = time.time(); p = N.aprende(ad, range(3000), .02, detalle=det); t = time.time() - t; R = N.raices(ad, range(50000, 53000), 7); g, f, _ = N.mide(ad, p, R)
        print(f'moneda: elegida [{p.texto()}] en {t:.1f} s; coste {g.mean():.3f}, fallos {f.mean():.4f}; por escalón', {e: round(min(d['merito'] for d in det if d['escalon'] == e and d['politica']), 3) for e in sorted({d['escalon'] for d in det if d['politica']})})
        C = N.Caminos(ad, range(50000, 53000), 7); ok = True
        for d in det:
            if d['_pol'] is not None: q = N.Politica(**json.loads(json.dumps(d['_pol'].d))); a = N.mide(ad, q, R); b = N.mide_caminos(q, C); ok &= np.allclose(a[0], b[0]) and (a[1] == b[1]).all()
        print('medida paso a paso con la política pasada por JSON = medida sobre matrices, en las', sum(d['_pol'] is not None for d in det), 'políticas aceptadas:', ok)
        class SinRespuesta(Moneda):
            def fallo(s, e): raise RuntimeError('ha mirado la respuesta')
        sr = SinRespuesta(); p.corre(sr, N.raiz(sr, 50000, conoce=False), False); print('al ejecutar no mira la respuesta: True')
        from sklearn.ensemble import HistGradientBoostingClassifier as HC, HistGradientBoostingRegressor as HR
        rng = np.random.default_rng(0); X = rng.normal(size=(3000, 5)).round(1); y = (X[:, 0] + X[:, 1] * X[:, 2] + rng.normal(size=3000) > 1).astype(int); m = HC(max_iter=40, max_leaf_nodes=8, early_stopping=False).fit(X, y); m2 = HR(max_iter=40, max_leaf_nodes=8, early_stopping=False).fit(X, X[:, 3] ** 2 + y)
        e1 = np.abs(1 / (1 + np.exp(-N._evalua(N._compila(json.loads(json.dumps(N._bosque(m)))), X))) - m.predict_proba(X)[:, 1]).max(); e2 = np.abs(N._evalua(N._compila(N._bosque(m2)), X) - m2.predict(X)).max(); print('árboles guardados en JSON = scikit-learn (error máximo):', e1, e2, e1 < 1e-9 and e2 < 1e-9)
    if cual in ('todas', 'defectos'):
        ad = Segura(); p = N.aprende(ad, range(2000), .02); R = N.raices(ad, range(50000, 52000)); g, f, _ = N.mide(ad, p, R); gr = N.mide(ad, N.REFERENCIA, R)[0]
        print(f'exacto=True con puede_parar: elegida [{p.texto()}], coste {g.mean():.3f} (referencia {gr.mean():.3f}; parar en cuanto es seguro, según el auditor, 10,676), fallos {f.sum():.0f}')
        ad = Vacias(); det = []; p = N.aprende(ad, range(3000), .02, detalle=det); R = N.raices(ad, range(50000, 52000), 3); g, f, _ = N.mide(ad, p, R); C = N.Caminos(ad, range(50000, 52000), 3); b = N.mide_caminos(p, C)
        print(f'raíces sin acciones (una de cada cuatro): elegida [{p.texto()}], coste {g.mean():.3f}, fallos {f.mean():.4f}; coste 0 en las vacías: {bool((g[::4] == 0).all())}; matrices = paso a paso: {bool(np.allclose(g, b[0]))}')
    if cual == 'riesgo':                           # ¿cuántas veces sale una política que incumple? Moneda, riesgo real medido con 20.000 casos nuevos
        ad = Moneda(); a, b = int(sys.argv[3]), int(sys.argv[4]); nv = int(sys.argv[5]) if len(sys.argv) > 5 else 20000; VR = N.Caminos(ad, range(10 ** 6, 10 ** 6 + nv), 1); malas = 0; L = []; E = []
        for s in range(a, b):
            det = []; p = N.aprende(ad, range(s * 1000, s * 1000 + 700), .05, semilla=s, detalle=det); g, f, _ = N.mide_caminos(p, VR); L.append(f.mean()); malas += f.mean() > .05; E.append([d for d in det if d['_pol'] is p][0]['escalon'])
        guarda(que='prueba de riesgo con la moneda', semillas=[a, b], casos_para_medir=nv, aprendizajes=len(L), incumplen_el_5_por_ciento=int(malas), riesgo_medio=np.mean(L), riesgo_maximo=max(L), escalones={e: E.count(e) for e in set(E)})


def resumen(cod=None, lo=20, hi=25):
    """Tabla de las semillas lo..hi medidas con la versión 'cod' de nucleo2.py (por defecto, la actual)."""
    cod = cod or CODIGO; R = [json.loads(l) for l in open(SALIDA)]; C = {(x['app'], x['semilla']): x for x in R if x['que'] == 'comparacion' and x.get('codigo') == cod and lo <= x['semilla'] <= hi}
    print(f'nucleo2.py {cod}, semillas {lo} a {hi}. «gana» = intervalo del 95 % del cociente emparejado entero por debajo de 1; «pierde» = entero por encima')
    for nom in ('votos', 'documentos', 'selector'):
        L = [v for (a, _), v in sorted(C.items()) if a == nom]
        if not L: continue
        print(f'\n{nom}: semillas {[x["semilla"] for x in L]}; ajusta con {L[0]["ajuste"]} casos y juzga con {L[0]["juicio"]}; riesgo {L[0]["riesgo"]}; referencia {np.mean([x["referencia"] for x in L]):.2f}')
        M = {'v2': [(x['v2']['coste'], x['v2']['fallos']) for x in L], 'v2 con propuesta': [(x['v2_con_propuesta']['coste'], x['v2_con_propuesta']['fallos']) for x in L]}
        if all('v1' in x for x in L): M['v1'] = [(x['v1']['coste'], x['v1']['fallos']) for x in L]
        for q in L[0]['rivales']: M[q] = [(x['rivales'][q]['coste'], x['rivales'][q]['fallos']) for x in L]
        for q, v in M.items():
            v = np.array(v); e = [x['v2_entre'].get(q, [1, 1, 1]) for x in L]; gana = sum(z[2] < 1 for z in e); pierde = sum(z[1] > 1 for z in e)
            print(f'  {q:26s} coste {v[:, 0].mean():9.3f}  fallos {100 * v[:, 1].mean():.2f} % (máx {100 * v[:, 1].max():.2f} %)  v2/este: medias {M["v2"] and np.mean([m[0] for m in M["v2"]]) / v[:, 0].mean():.3f}; gana {gana}, pierde {pierde}, empata {len(L) - gana - pierde}; por semilla ' + ' '.join(f'{z[0]:.3f}' for z in e))
        print('  escalón elegido por v2:', [x['v2']['escalon'] for x in L])
    for x in R:
        if x['que'] == 'techo' and x.get('codigo') == cod: print(f"techo {x['app']:10s} clase {x['clase']:8s} casos {x['casos']} suelo estimado {x['suelo_estimado']:.2f} certificado {x['suelo_certificado']:.2f} ({x['vale_para']})")
    P = [x for x in R if x['que'].startswith('prueba de riesgo') and x.get('codigo') == cod]
    if P: print('moneda, riesgo real medido con casos nuevos (20.000 u 8.000):', sum(x['aprendizajes'] for x in P), 'aprendizajes,', sum(x['incumplen_el_5_por_ciento'] for x in P), 'por encima del 5 % prometido; máximo', max(x['riesgo_maximo'] for x in P))


if __name__ == '__main__':
    q = sys.argv[1]; os.makedirs(K.TMP, exist_ok=True)
    if q == 'caminos': ad, D = K.desarrollo(sys.argv[2]); t = time.time(); C = K.caminos(sys.argv[2], ad, D, plazo=int(sys.argv[3]) if len(sys.argv) > 3 else 30); print(sys.argv[2], 'completo' if C is not None else 'faltan trozos', f'{time.time() - t:.0f} s', None if C is None else {str(a): c['X'].shape for a, c in C.cam.items()})
    elif q == 'v1': orden_v1(sys.argv[2], list(map(int, sys.argv[3:])))
    elif q == 'v2': orden_v2(sys.argv[2], list(map(int, sys.argv[3:])))
    elif q == 'techo': orden_techo(sys.argv[2], sys.argv[3:] or ['oraculo', 'rasgos'])
    elif q == 'pruebas': pruebas(sys.argv[2] if len(sys.argv) > 2 else 'todas')
    elif q == 'resumen': resumen(*([sys.argv[2]] + list(map(int, sys.argv[3:5])) if len(sys.argv) > 2 else []))
