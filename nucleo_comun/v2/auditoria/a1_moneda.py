"""(b) Garantía de aprende(): moneda sintética con el riesgo JUSTO en el límite, fugas entre partes y prueba por fuerza bruta del orden fijo.
  a1_moneda.py fuga                       ¿cambia lo elegido/aprendido si se cambian SOLO los casos que prueban? + fuerza bruta de cada sucesión aceptada
  a1_moneda.py tasa ESC S0 [todo|sin]     cuántas veces sale (o se acepta) una política con riesgo real > r. ESC = A (todo ruido, fallo seguro) o B (un rasgo informa)
Los casos se generan directamente como matrices (no hay adaptador): T pasos, 4 rasgos discretos; el sorteo z hace continuo el riesgo de toda familia."""
from comun import *
import nucleo2 as N
from scipy.stats import binom
T = 4; R = .05; DELTA = .05


class AD: exacto = False; nombre = 'moneda al límite'


def gen(rng, n, esc):
    x0 = rng.integers(0, 100, (n, T + 1)) / 100.0; x1 = np.broadcast_to(np.arange(T + 1.0), (n, T + 1)); x2 = rng.integers(0, 4, (n, T + 1)).astype(float)
    if esc == 'A': x3 = rng.integers(0, 21, (n, T + 1)) / 20.0; b = np.ones(n)
    else: h = rng.random(n); b = (rng.random(n) < .5 * h).astype(float); x3 = np.clip(np.round((h[:, None] + rng.normal(0, .25, (n, T + 1))) * 20), 0, 20) / 20
    F = np.repeat(b[:, None], T + 1, 1); F[:, T] = 0; P = np.ones((n, T + 1), bool); P[:, T] = False
    return dict(X=np.stack([x0, x1, x2, x3], 2), G=np.broadcast_to(np.arange(T + 1.0), (n, T + 1)).copy(), F=F, P=P, U=np.zeros((n, T + 1)), L=np.full(n, T)), rng.random(n)


def caminos(c, z): return N.Caminos(n=len(z), z=z, nombres=['a'], cam={None: c, 'a': c})
def copia(c): return {k: v.copy() for k, v in c.items() if k in 'XGFPUL'}


def fallos(d, c, z, sc=None):
    t = para_matriz(d, c['X'], z, c['P'], sc=sc); i = np.arange(len(z)); return c['F'][i, np.where(t >= 0, t, c['L'])]


def fuga():
    espia = []; orig = N._entrena
    def _e(c, lams, semilla=0, vueltas=(6, 3)):
        o = orig(c, lams, semilla, vueltas); espia.append(json.dumps([o[0], o[1], [list(m) for m in o[2]], list(map(float, lams))], sort_keys=True)); return o
    N._entrena = _e; res = []
    for s in range(3):
        n = 1000; o = np.array(random.Random(f'reparto-{s}').sample(range(n), n)); rng = np.random.default_rng([s, 77]); c1, z1 = gen(rng, n, 'B'); c2, z2 = gen(rng, n, 'B'); fam = {}; mod = {}
        for nombre, fijo in (('original', n), ('cambia el 60 % que prueba lo aprendido', 400), ('cambia el 80 % que prueba lo elegido', 200)):
            c = copia(c1); z = z1.copy(); q = o[fijo:]
            for k in c: c[k][q] = c2[k][q]
            z[q] = z2[q]; det = []; espia.clear(); N.aprende(AD, range(n), R, DELTA, semilla=s, caminos=caminos(c, z), detalle=det)
            fam[nombre] = [(d['escalon'], d['accion'], d['claves'], d['margen'], d['casos']) for d in det if d['escalon'] in ('elegida', 'mixta', 'aprendida')]; mod[nombre] = list(espia)
        res.append(dict(semilla=s, modelo_igual_al_cambiar_los_que_prueban=mod['original'] == mod['cambia el 60 % que prueba lo aprendido'], familias_y_margen_iguales_60=fam['original'] == fam['cambia el 60 % que prueba lo aprendido'],
                        elegidas_iguales_80=[x for x in fam['original'] if x[0] == 'elegida'] == [x for x in fam['cambia el 80 % que prueba lo elegido'] if x[0] == 'elegida'],
                        modelo_cambia_si_cambia_su_parte=mod['original'] != mod['cambia el 80 % que prueba lo elegido'], pruebas=fam['original']))
    N._entrena = orig
    guarda(que='fugas entre partes', ok=all(x['modelo_igual_al_cambiar_los_que_prueban'] and x['familias_y_margen_iguales_60'] and x['elegidas_iguales_80'] for x in res), detalle=res)
    # fuerza bruta: para cada sucesión, recorro TODOS los umbrales posibles de mayor a menor con mi evaluador y corto en el primer suspenso
    comp = dist = 0; malos = []; marg = []
    for s in range(10, 16):
        if time.time() - T0 > 45: break
        n = 300; rng = np.random.default_rng([s, 78]); c, z = gen(rng, n, 'AB'[s % 2]); det = []; N.aprende(AD, range(n), .1, DELTA, semilla=s, caminos=caminos(c, z), detalle=det)
        o = np.array(random.Random(f'reparto-{s}').sample(range(n), n)); n1, n2 = int(.2 * n), int(.4 * n); X, P = c['X'], c['P']; marg.append(sum(d['margen'] for d in det if 'margen' in d))
        for d in det:
            if d['escalon'] == 'referencia': continue
            dentro = np.ones(n, bool)
            if d['escalon'] == 'elegida': dentro[o[:n1]] = False
            if d['escalon'] in ('aprendida', 'mixta'): dentro[o[:n2]] = False
            assert dentro.sum() == d['casos'] and N.k_max(d['casos'], .1, d['margen']) == d['tope'] and abs(binom.cdf(d['tope'], d['casos'], .1) - min(binom.cdf(d['tope'], d['casos'], .1), d['margen'])) < 1e-15 and binom.cdf(d['tope'] + 1, d['casos'], .1) > d['margen']
            if d['escalon'] in ('aprendida', 'mixta') and d['_pol'] is None: continue      # sin política no tengo el modelo para repetirla
            base = dict(tipo='x', claves=d['claves']); sc = None
            if d['escalon'] in ('aprendida', 'mixta'): base.update({k: d['_pol'].d[k] for k in ('p', 'p0', 'c')}); sc = puntos(base, X.reshape(-1, 4)).reshape(n, T + 1)
            K = [g * X[:, :, j] for j, g in d['claves']] + ([sc] if sc is not None else []); cand = sorted({tuple(float(k[i, t]) for k in K) + (float(z[i]),) for i in range(n) for t in range(T + 1) if P[i, t]}, reverse=True); ok = None
            for th in cand:
                if fallos(dict(base, umbral=list(th[:-1]), sorteo=th[-1]), c, z, sc)[dentro].sum() > d['tope']: break
                ok = th
            suyo = None if d['_pol'] is None else tuple(d['_pol'].d['umbral']) + (d['_pol'].d['sorteo'],); comp += 1
            pm = lambda th: para_matriz(dict(base, umbral=list(th[:-1]), sorteo=th[-1]), X, z, P, sc=sc)      # mismo umbral, o uno más alto que deja las mismas paradas en todos los casos
            igual = (ok is None and suyo is None) or (ok is not None and suyo is not None and tuple(suyo) >= tuple(x - 1e-9 * max(1, abs(x)) for x in ok) and (pm(ok) == pm(suyo)).all())
            if not igual: dist += 1; malos.append((s, d['escalon'], d['claves'], ok, suyo))
    guarda(que='orden fijo por fuerza bruta', sucesiones_comparadas=comp, distintas=dist, ejemplos=malos[:5], suma_de_margenes_por_aprendizaje=marg, ok=dist == 0 and max(marg) <= DELTA * (1 + 1e-9))


def tasa(esc, s0, modo):
    NB = 300000; cb, zb = gen(np.random.default_rng([999, ord(esc)]), NB, esc); Xb = cb['X']; cod = np.rint(((Xb[:, :, 0] * 100 * 5 + Xb[:, :, 1]) * 4 + Xb[:, :, 2]) * 21 + Xb[:, :, 3] * 20).astype(np.int64)
    u, pri, inv = np.unique(cod.ravel(), return_index=True, return_inverse=True); Xu = Xb.reshape(-1, 4)[pri]; n = 1000; filas = []; s = s0; esca = ('fijas', 'elegidas', 'aprendida') if modo == 'todo' else ('fijas', 'elegidas')
    def riesgo(p):
        d = p.d
        if d['tipo'] == 'referencia': return 0.0
        sc = puntos(d, Xu)[inv].reshape(NB, T + 1) if 'c' in d else None; return float(fallos(d, cb, zb, sc).mean())
    base = float(cb['F'][:, 0].mean()); ee = math.sqrt(R / base * (1 - R / base) / NB) * base
    while time.time() - T0 < 44:
        c, z = gen(np.random.default_rng([s, 5]), n, esc); det = []; p = N.aprende(AD, range(n), R, DELTA, semilla=s, caminos=caminos(c, z), detalle=det, escalones=esca)
        niv = sum(float(binom.cdf(d['tope'], d['casos'], R)) for d in det if d.get('tope', -1) >= 0); rr = riesgo(p); ac = [(d['escalon'], riesgo(d['_pol'])) for d in det if d.get('_pol') is not None and d['escalon'] != 'referencia']
        filas.append((s, [d['escalon'] for d in det if d.get('_pol') is p][0], round(rr, 5), round(max([x for _, x in ac], default=0), 5), round(niv, 5), sorted({e for e, x in ac if x > R}))); s += 1
    f = np.array([[x[2], x[3], x[4]] for x in filas])
    guarda(que='moneda al límite', escenario=esc, escalones=modo, r=R, delta=DELTA, casos=n, semillas=[s0, s], aprendizajes=len(filas), casos_para_medir=NB, error_tipico_de_la_medida=ee,
           devuelta_mala=int((f[:, 0] > R).sum()), devuelta_mala_clara=int((f[:, 0] > R + 2 * ee).sum()), alguna_aceptada_mala=int((f[:, 1] > R).sum()), alguna_aceptada_mala_clara=int((f[:, 1] > R + 2 * ee).sum()),
           nivel_nominal_medio=float(f[:, 2].mean()), riesgo_medio_devuelta=float(f[:, 0].mean()), riesgo_maximo_devuelta=float(f[:, 0].max()), devuelta_por_escalon={e: sum(x[1] == e for x in filas) for e in {x[1] for x in filas}},
           malas_por_escalon={e: sum(e in x[5] for x in filas) for e in {q for x in filas for q in x[5]}}, segundos=time.time() - T0)


if __name__ == '__main__':
    if sys.argv[1] == 'fuga': fuga()
    else: tasa(sys.argv[2], int(sys.argv[3]), sys.argv[4] if len(sys.argv) > 4 else 'todo')
