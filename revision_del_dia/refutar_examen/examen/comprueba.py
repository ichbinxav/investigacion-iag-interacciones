"""Comprueba las condiciones (a) a (g) del examen y escribe examen/comprobacion.json.
  comprueba.py trozo DESDE HASTA CARPETA   -> medidas de esas vidas
  comprueba.py raras CARPETA               -> medidas de excepciones.py
  comprueba.py junta CARPETA               -> comprobacion.json
Las medidas se escriben aqui de nuevo, sin usar el filtro del generador."""
import os, sys, json, time, hashlib, itertools as it
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True
sys.path[:0] = [os.path.join(os.path.dirname(AQUI), 'comun'), AQUI]
import numpy as np
import examen_ajeno as X, excepciones as Z
from mundo import M, K, A, LEYES, valor, tarea, MundoCatalogo
PARES = list(it.combinations(range(M), 2)); TODOS = list(it.product(range(K), repeat=M))
TABLA = np.array([[valor(l, s) for s in TODOS] for l in LEYES], np.int8)            # las 355 leyes en los 3125 estados, con la funcion publica
PESO = np.array([K ** (M - 1 - i) for i in range(M)])

def firma(x):
    m = x['mundo']; f = repr((m.efectos, m.eps)) if isinstance(m, MundoCatalogo) else m.firma()
    return repr((f, x['tipo'], x['ajena'], x['acciones_ajenas']))
def huella(V): return hashlib.sha256('\n'.join(map(firma, V)).encode()).hexdigest()
def paseos(m, r, n, acciones, pasos=20):
    "estados (y ocultos) de paseos al azar con el ruido del mundo; en cada uno, el resultado sin ruido de cada accion pedida"
    S, H, Y = [], set(), {a: [] for a in acciones}
    for _ in range(n):
        s, h = m.inicio(r)
        for _ in range(pasos):
            S.append(s); H.add(h)
            for a in acciones: Y[a].append(m.dinamica(s, a, h)[0])
            s, h, _ = m.paso(s, int(r.integers(A)), h, r)
    return np.array(S), H, {a: np.array(y) for a, y in Y.items()}
def fallo_catalogo(S, y, i):
    P = TABLA[:, S @ PESO]; return float(1 - max((P == y).mean(1).max(), (S[:, i] == y).mean()))
def fallo_tabla2(S, y):
    mejor = 0
    for i, j in PARES:
        n = np.zeros((K * K, K), int); np.add.at(n, (S[:, i] * K + S[:, j], y), 1); mejor = max(mejor, n.max(1).sum() / len(y))
    return float(1 - mejor)

def aprendible(m, r, n_otras=60, pasos=300):
    """Extra: con 300 unidades de exploracion al azar y con ruido, ¿los datos distinguen la ley verdadera de otras de su familia?
    Devuelve, por accion, el fallo (sin ruido, en datos nuevos) de la que mejor ajusta entre la verdadera y n_otras al azar; los empates, contra la verdadera."""
    def datos(limpio, pasos):
        D = []; q = pasos
        while q > 1:
            s, h = m.inicio(r); q -= 1; ep = []
            for _ in range(min(20, q)):
                a = int(r.integers(A)); s2, h, l = m.paso(s, a, h, r); ep.append((s, a, l if limpio else s2)); s = s2; q -= 1
            D.append(ep)
        return D
    def errores(w, D, a, vs):
        e = n = 0
        for ep in D:
            op = []
            for h in (range(w.extra) if w.fam == 'humor' else (w.oculto0(None),)):
                x = 0
                for s, b, s2 in ep:
                    y, h = w.dinamica(s, b, h)
                    if b == a: x += sum(y[i] != s2[i] for i in vs)
                op.append(x)
            e += min(op); n += sum(b == a for _, b, _ in ep) * len(vs)
        return e / max(1, n)
    D, N, sal = datos(False, pasos), datos(True, 400), []
    for a in m.orden:
        p, t = m.ajenas[a]; vs = X.objetivos(m.fam, p, t); mejor = (errores(m, D, a, m.tocadas(a)), 1, m)
        for _ in range(n_otras):
            p2 = X.parametros(m.fam, r, [LEYES[int(q)] for q in r.choice(len(LEYES), 8)])
            if m.fam in ('acarreo', 'trasvase') and set(X.objetivos(m.fam, p2, t)) != set(vs): continue
            w = X.MundoAjeno(m.fam, m.efectos, {**m.ajenas, a: (p2, t)}, m.eps, m.extra); e = errores(w, D, a, m.tocadas(a))
            if (e, 0) < mejor[:2]: mejor = (e, 0, w)
        sal.append(0. if mejor[2] is m else errores(mejor[2], N, a, m.tocadas(a)))
    return sal

def trozo(d, h, carpeta):
    F = []
    for v in range(d, h):
        t = time.time(); V = X.vida(v); seg = time.time() - t; W = X.vida(v); r = np.random.default_rng([88417, v]); mundos = []
        iguales = huella(V) == huella(W)
        for x, y in zip(V, W):                                                      # ademas de la firma, el mismo comportamiento
            s, o = x['mundo'].inicio(np.random.default_rng(v)); s2, o2 = y['mundo'].inicio(np.random.default_rng(v)); iguales &= (s, o) == (s2, o2)
            for a in range(A):
                iguales &= x['mundo'].dinamica(s, a, o) == y['mundo'].dinamica(s, a, o) and x['mundo'].tocadas(a) == y['mundo'].tocadas(a)
        for k, x in enumerate(V):
            m, aj = x['mundo'], x['acciones_ajenas']; rt = np.random.default_rng([9100, v, k, 3])     # la misma semilla de tareas que correr.py
            g = dict(tipo=x['tipo'], ajena=x['ajena'], eps=m.eps, tareas=sum(tarea(m, rt) is not None for _ in range(8)), acciones=[])
            if x['ajena']:
                S, H, Y = paseos(m, r, 200, aj); g['ocultos'] = len(H); ap = aprendible(m, r)
                for a, q in zip(aj, ap):
                    y = Y[a]; vs = m.tocadas(a); fuera = [i for i in range(M) if i not in vs]
                    assert not (y[:, fuera] != S[:, fuera]).any(), 'cambia una variable no declarada'
                    g['acciones'].append(dict(catalogo=max(fallo_catalogo(S, y[:, i], i) for i in vs), tabla2=max(fallo_tabla2(S, y[:, i]) for i in vs),
                                              cambia=float((y != S).any(1).mean()), elegida=q, tocadas=len(vs)))
            else: assert not aj and isinstance(m, MundoCatalogo)
            mundos.append(g)
        F.append(dict(vida=v, seg=seg, iguales=bool(iguales), huella=huella(V), mundos=mundos))
    json.dump(F, open(os.path.join(carpeta, f'trozo_{d:02d}.json'), 'w'))

def raras(carpeta):
    F = []
    for v in range(10):
        V = Z.vida(v); assert huella(V) == huella(Z.vida(v)); r = np.random.default_rng([88517, v])
        for k, x in enumerate(V):
            m = x['mundo']; n = {a: 0 for a in x['acciones_ajenas']}
            for _ in range(250):
                s, h = m.inicio(r)
                for _ in range(20):
                    for a in n: n[a] += m.rara(s, a, h)
                    s, h, _ = m.paso(s, int(r.integers(A)), h, r)
            rt = np.random.default_rng([9100, v, k, 3])
            F.append(dict(tipo=x['tipo'], frecuencia=[q / 5000 for q in n.values()], tareas=sum(tarea(m, rt) is not None for _ in range(8))))
    json.dump(F, open(os.path.join(carpeta, 'raras.json'), 'w'))

def junta(carpeta):
    V = sorted((v for f in sorted(os.listdir(carpeta)) if f.startswith('trozo_') for v in json.load(open(os.path.join(carpeta, f)))), key=lambda v: v['vida'])
    assert [v['vida'] for v in V] == list(range(60)), 'faltan vidas'
    otra = all(huella(X.vida(v['vida'])) == v['huella'] for v in V)                  # tercera llamada, en otro proceso
    G = [g for v in V for g in v['mundos']]; J = [g for g in G if g['ajena']]; Q = [a for g in J for a in g['acciones']]
    fams = sorted({g['tipo'] for g in J}, key=lambda f: int(f[1:])); R = {}
    for f in fams:
        g = [x for x in J if x['tipo'] == f]; a = [y for x in g for y in x['acciones']]; c = lambda k, h: round(float(h([y[k] for y in a])), 4)
        R[f] = dict(mundos=len(g), acciones=len(a), catalogo_min=c('catalogo', min), catalogo_media=c('catalogo', np.mean), tabla2_min=c('tabla2', min), tabla2_media=c('tabla2', np.mean),
                    cambia_min=c('cambia', min), tareas_media=float(np.mean([x['tareas'] for x in g])), tareas_min=min(x['tareas'] for x in g), ocultos_max=max(x['ocultos'] for x in g),
                    fallo_de_la_mejor_ajustada=c('elegida', np.mean))
    por_vida = [sum(g['ajena'] for g in v['mundos']) for v in V]; n_f = [R[f]['mundos'] for f in fams]; no2 = [f for f in fams if R[f]['tabla2_min'] >= .10]
    lug = [k for v in V for k, g in enumerate(v['mundos']) if g['ajena']]; T = [g['tareas'] for g in J]; Tc = [g['tareas'] for g in G if not g['ajena']]
    ra = json.load(open(os.path.join(carpeta, 'raras.json'))); fr = [q for g in ra for q in g['frecuencia']]
    o = dict(
        a=dict(cumple=set(por_vida) == {5} and len(G) == 600 and len(set(n_f)) == 1 and len(fams) >= 6 and {len(g['acciones']) for g in J} <= {1, 2, 3},
               mundos=len(G), ajenos=len(J), ajenos_por_vida=sorted(set(por_vida)), familias=len(fams), mundos_por_familia=sorted(set(n_f)),
               acciones_ajenas=len(Q), mundos_con_1_2_3_acciones=[sum(len(g['acciones']) == n for g in J) for n in (1, 2, 3)], ajenos_por_posicion=np.bincount(lug, minlength=10).tolist()),
        b=dict(cumple=min(q['catalogo'] for q in Q) >= .25, minimo=min(q['catalogo'] for q in Q), media=float(np.mean([q['catalogo'] for q in Q]))),
        c=dict(cumple=len(no2) >= 2, familias_con_todas_sus_acciones_en_10_o_mas=len(no2), cuales=no2),
        d=dict(cumple=float(np.mean(T)) >= 7 and min(T) > 0, media=float(np.mean(T)), minimo=min(T), media_catalogo=float(np.mean(Tc)), minimo_catalogo=min(Tc)),
        e=dict(cumple=min(q['cambia'] for q in Q) >= .30, minimo=min(q['cambia'] for q in Q), media=float(np.mean([q['cambia'] for q in Q]))),
        f=dict(cumple=all(v['iguales'] for v in V) and otra, vidas_iguales=sum(v['iguales'] for v in V), iguales_en_otro_proceso=otra),
        g=dict(cumple=max(v['seg'] for v in V) < 3, maximo_s=round(max(v['seg'] for v in V), 3), media_s=round(float(np.mean([v['seg'] for v in V])), 3)),
        extra=dict(ruido_ajenos={str(e): sum(g['eps'] == e for g in J) for e in X.RUIDOS}, ruido_catalogo={str(e): sum(g['eps'] == e for g in G if not g['ajena']) for e in X.RUIDOS},
                   ocultos_max=max(g['ocultos'] for g in J), fallo_de_la_mejor_ajustada=float(np.mean([q['elegida'] for q in Q]))),
        por_familia=R,
        excepciones=dict(cumple=min(fr) >= .01 and max(fr) <= .10 and len(ra) == 100, mundos=len(ra), tipos=len({g['tipo'] for g in ra}), frecuencia_min=min(fr), frecuencia_max=max(fr),
                         frecuencia_media=float(np.mean(fr)), tareas_media=float(np.mean([g['tareas'] for g in ra])), tareas_min=min(g['tareas'] for g in ra)))
    json.dump(o, open(os.path.join(AQUI, 'comprobacion.json'), 'w'), indent=1, ensure_ascii=False); print(json.dumps(o, indent=1, ensure_ascii=False))
if __name__ == '__main__':
    q = sys.argv[1]
    if q == 'trozo': trozo(int(sys.argv[2]), int(sys.argv[3]), sys.argv[4])
    elif q == 'raras': raras(sys.argv[2])
    else: junta(sys.argv[2])
