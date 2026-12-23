"""Pregunta 3 (el PHI-154 propuesto y no hecho): elegir experimentos por desacuerdo frente a entradas grandes al azar.
Tres leyes con el mismo arranque: sen x, x-x^3/6, x/(1+x^2/6). Mismo presupuesto y mismo rango permitido.
Parametros MIOS: a en [0,1 0,4], c en [0,1 0,3], b en [0,3 0,8]; los 4 coeficientes (x, previo, g, u) se estiman.
Uso: 06_experimentos.py directo | dinamico | medida | tiempos | ajuste"""
import json, os, sys, time
import numpy as np, numba as nb
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from din import g, mgs_rss
HITOS = np.array([10, 20, 40, 80, 160, 320])

@nb.njit
def resuelve(G, h):
    """G w = h con eliminacion y un pelin de regularizacion"""
    k = len(h); A = G.copy(); b = h.copy()
    for i in range(k): A[i, i] += 1e-12*(1+A[i, i])
    for i in range(k):
        for j in range(i+1, k):
            f = A[j, i]/A[i, i]
            for l in range(i, k): A[j, l] -= f*A[i, l]
            b[j] -= f*b[i]
    for i in range(k-1, -1, -1):
        for l in range(i+1, k): b[i] -= A[i, l]*b[l]
        b[i] /= A[i, i]
    return b
@nb.njit
def dos_mejores(G, H, yy):
    W = np.empty((3, 4)); r = np.empty(3)
    for m in range(3):
        W[m] = resuelve(G[m], H[m]); r[m] = yy-W[m] @ H[m]
    o = np.argsort(r); return W, o[0], o[1]
@nb.njit
def ley(w, m, x, p): return w[0]*x+w[1]*p+w[2]*g(m, x)

@nb.njit
def decide(X, Y, n):
    """indice de la ley con menos residuo y su peso (posterior con ruido desconocido)"""
    r = np.empty(3); R = np.empty((n, 4))
    for m in range(3):
        for i in range(n):
            R[i, 0] = X[i, 0]; R[i, 1] = X[i, 1]; R[i, 2] = g(m, X[i, 0]); R[i, 3] = X[i, 2]
        r[m] = max(mgs_rss(R, Y[:n], 15, 0), 1e-27*n)
    k = np.argmin(r); return k, 1/np.sum((r/r[k])**(-n/2))

# estrategias dinamicas: 0 pequenas al azar, 1 azar uniforme, 2 extremos al azar, 3 niveles grandes sostenidos al azar,
#                        4 desacuerdo a un paso, 5 desacuerdo a dos pasos, 6 desacuerdo planeando 4 pasos
@nb.njit
def corre_din(est, v, a, c, b, U, s, med, E, V, N, hitos, soltar, sec):
    x = 0.; p = 0.; ox = s*E[N]*med; op = 0.; X = np.empty((N, 3)); Y = np.empty(N); u = 0.
    G = np.zeros((3, 4, 4)); H = np.zeros((3, 4)); yy = 0.; ok = np.zeros(len(hitos)); pes = np.zeros(len(hitos)); jh = 0; f = np.empty(4)
    for t in range(N):
        activo = 4 <= est <= 6 and t >= 6
        if est == 0: u = .2*U*V[t, 0]
        elif est == 2: u = U if V[t, 0] > 0 else -U
        elif est == 3:
            if t == 0 or V[t, 1] < soltar: u = (U if V[t, 0] > 0 else -U)*(1-.4*abs(V[t, 2]))
        elif est == 7: u = U*sec[t % len(sec)]
        else: u = U*V[t, 0]
        if activo:
            W, i, j = dos_mejores(G, H, yy); mejor = -1.; u = 0.
            if est == 4:
                for k in range(21):
                    q = -U+k*U/10; d = abs(ley(W[i], i, ox, op)+W[i, 3]*q-ley(W[j], j, ox, op)-W[j, 3]*q)
                    if d > mejor: mejor = d; u = q
            elif est == 5:
                for k in range(21):
                    q = -U+k*U/10; z = ley(W[i], i, ox, op)+W[i, 3]*q; d = abs(ley(W[i], i, z, ox)-ley(W[j], j, z, ox))
                    if d > mejor: mejor = d; u = q
            else:
                for k in range(81):
                    z, w = ox, op; d = 0.; kk = k; u0 = 0.
                    for h in range(4):
                        q = U*(kk % 3-1); kk //= 3
                        if h == 0: u0 = q
                        nz = ley(W[i], i, z, w)+W[i, 3]*q; w = z; z = nz; d += (ley(W[i], i, z, w)-ley(W[j], j, z, w))**2
                    if d > mejor: mejor = d; u = u0
        nx = a*x+c*p+b*g(v, x)+u+(0. if med else s*E[t]); p = x; x = nx
        if abs(x) > 1e3: return ok, pes, np.abs(X[:t, 0]).max()
        no = x+(s*E[N+1+t] if med else 0.); X[t, 0] = ox; X[t, 1] = op; X[t, 2] = u; Y[t] = no
        yy += no*no
        for m in range(3):
            f[0] = ox; f[1] = op; f[2] = g(m, ox); f[3] = u
            for i_ in range(4):
                H[m, i_] += f[i_]*no
                for j_ in range(4): G[m, i_, j_] += f[i_]*f[j_]
        op = ox; ox = no
        if jh < len(hitos) and t+1 == hitos[jh]:
            k, w_ = decide(X, Y, t+1); ok[jh] = k == v; pes[jh] = w_; jh += 1
    return ok, pes, np.abs(X[:, 0]).max()

# experimentos directos: se fija x (y el previo, al azar). 0 azar uniforme, 1 grandes al azar (|x| en [0,7X X]), 2 extremos +-X,
#                        3 rejilla fija de 8 puntos, 4 desacuerdo
@nb.njit
def corre_dir(est, v, a, c, b, Xm, s, E, V, N, hitos, forma):
    X = np.empty((N, 3)); Y = np.empty(N); G = np.zeros((3, 4, 4)); H = np.zeros((3, 4)); yy = 0.; f = np.empty(4)
    ok = np.zeros(len(hitos)); pes = np.zeros(len(hitos)); jh = 0
    for t in range(N):
        x = Xm*V[t, 0]; p = Xm*V[t, 1]
        if est == 1: x = (Xm if V[t, 0] > 0 else -Xm)*(.7+.3*abs(V[t, 2]))
        elif est == 2: x = Xm if V[t, 0] > 0 else -Xm
        elif est == 3: x = Xm*forma[t % len(forma)]*(1 if (t//len(forma)) % 2 == 0 else -1)
        elif est == 4 and t >= 6:
            W, i, j = dos_mejores(G, H, yy); mejor = -1.
            for k in range(41):
                q = -Xm+k*Xm/20; d = abs(ley(W[i], i, q, p)-ley(W[j], j, q, p))
                if d > mejor: mejor = d; x = q
        y = a*x+c*p+b*g(v, x)+s*E[t]; X[t, 0] = x; X[t, 1] = p; X[t, 2] = 0.; Y[t] = y; yy += y*y
        for m in range(3):
            f[0] = x; f[1] = p; f[2] = g(m, x); f[3] = 0.
            for i_ in range(4):
                H[m, i_] += f[i_]*y
                for j_ in range(4): G[m, i_, j_] += f[i_]*f[j_]
        if jh < len(hitos) and t+1 == hitos[jh]:
            k, w_ = decide(X, Y, t+1); ok[jh] = k == v; pes[jh] = w_; jh += 1
    return ok, pes, Xm

_f = os.path.join(AQUI, "secuencia.json"); SEC = np.array(json.load(open(_f))) if os.path.exists(_f) else np.ones(1)   # la hace el modo «secuencia»
DIN = ["pequenas al azar (20 % del rango)", "azar uniforme", "extremos al azar", "grandes sostenidas al azar", "desacuerdo a 1 paso", "desacuerdo a 2 pasos", "desacuerdo planeando 4 pasos", "secuencia fija optimizada antes"]
DIR = ["azar uniforme", "grandes al azar", "solo extremos +-X", "rejilla fija", "desacuerdo"]
FORMA = np.array([1., .8, -.45, -1., .45, -.8, .2, -.2])
def sorteo(sem, N):
    r = np.random.default_rng([154, sem]); return sem % 3, r.uniform(.1, .4), r.uniform(.1, .3), r.uniform(.3, .8), r.normal(size=2*N+2), r.uniform(-1, 1, (N, 3))
def tanda(modo, est, R, pr, med=0, M=600, N=320, soltar=.2, base=0):
    O, P, A = [], [], []
    for sem in range(base, base+M):
        v, a, c, b, E, V = sorteo(sem, N); V = V.copy()
        if modo == "din":
            V[:, 1] = (V[:, 1]+1)/2; o, p, m = corre_din(est, v, a, c, b, R, pr*R, med, E, V, N, HITOS, soltar, SEC)
        else: o, p, m = corre_dir(est, v, a, c, b, R, pr*R, E, V, N, HITOS, FORMA)
        O.append(o); P.append(p); A.append(m)
    return np.array(O), np.array(P), np.array(A)
def g_vec(m, x): return [np.sin(x), x-x**3/6, x/(1+x*x/6)][m]
def simula_ley(v, a, c, b, z, n):
    x = [0., 0.]
    for t in range(n): x.append(a*x[-1]+c*x[-2]+b*float(g_vec(v, x[-1]))+z[t % len(z)])
    return np.array(x)
def guarda(nom, v):
    p = os.path.join(AQUI, "res_06.json"); d = json.load(open(p)) if os.path.exists(p) else {}
    d[nom] = v; json.dump(d, open(p, "w"), indent=1, ensure_ascii=False)
def informe(modo, nombres, rangos, med=0):
    out = {}
    for R in rangos:
        for pr in (0., .01, .05):
            ref = None
            for e, nom in enumerate(nombres):
                O, P, A = tanda(modo, e, R, pr, med); D = P > .95
                fila = {"acierto % con N=10,20,40,80,160,320": [round(100*float(x), 1) for x in O.mean(0)], "|x| maximo mediano": round(float(np.median(A)), 2),
                        "con N=80: % que se declara / % de error al declarar": [round(100*float(D[:, 3].mean()), 1), round(100*float(1-O[:, 3][D[:, 3]].mean()), 1) if D[:, 3].any() else None],
                        "con N=320: idem": [round(100*float(D[:, 5].mean()), 1), round(100*float(1-O[:, 5][D[:, 5]].mean()), 1) if D[:, 5].any() else None]}
                out[f"rango {R:g} ruido {100*pr:g} % | {nom}"] = fila
                print(f"R={R:g} r={100*pr:g}% {nom:34s}", *fila.values())
    return out
if __name__ == "__main__":
    modo = sys.argv[1]
    if modo == "ajuste":                        # elegir la probabilidad de soltar con semillas aparte
        r = {}
        for q in (.05, .1, .2, .3, .5, 1.): r[q] = [round(100*float(x), 1) for x in tanda("din", 3, 1., .01, M=300, soltar=q, base=100000)[0].mean(0)]; print(q, r[q])
        guarda("ajuste de la probabilidad de cambiar de nivel (semillas aparte)", r)
    if modo == "secuencia":
        # rival fuerte: una sola lista de 40 entradas, elegida antes entre 400 al azar con 45 universos aparte, sin ruido y sin adaptarse
        rr = np.random.default_rng(777); t0 = time.process_time(); mejor = (-1e9, None); uni = [sorteo(200000+i, 1)[:4] for i in range(45)]
        for q in range(400):
            sol = rr.choice([.2, .5, 1.]); z = np.empty(40); u = 0.
            for t in range(40):
                if t == 0 or rr.random() < sol: u = rr.choice([-1, 1])*(1-rr.choice([0, .4, 1.])*rr.random())
                z[t] = u
            pun = 0.
            for v, a, c, b in uni:
                x = simula_ley(v, a, c, b, z, 80); P, Q = x[1:-1], x[:-2]; w = np.tile(z, 2); m_ = np.inf
                for m in range(3):
                    if m == v: continue
                    R = np.stack([P, Q, g_vec(m, P), w], 1); m_ = min(m_, mgs_rss(R, x[2:], 15, 0))
                pun += np.log(m_/80)
            if pun > mejor[0]: mejor = (pun, z.copy())
        json.dump([round(float(q), 4) for q in mejor[1]], open(_f, "w")); print("segundos de preparacion", time.process_time()-t0, mejor)
        guarda("secuencia fija: segundos de preparacion (una vez)", time.process_time()-t0)
    if modo == "resumen":
        out = {}; n80 = {}
        for R in (.5, 1.):
            for pr in (.01, .05):
                T = {e: tanda("din", e, R, pr, M=1500, N=320)[0] for e in (1, 2, 3, 5, 6, 7)}; k = f"rango {R:g} ruido {100*pr:g} %"
                for e in T:
                    m = T[e].mean(0); n80[f"{k} | {DIN[e]}"] = {f"N para acertar {int(100*q)} %": (round(float(np.exp(np.interp(q, np.maximum.accumulate(m), np.log(HITOS)))), 0) if m.max() >= q and m[0] < q else ("<=10" if m[0] >= q else ">320")) for q in (.7, .8, .9)}
                for e in (2, 3, 7):
                    for j, n in ((2, 40), (3, 80), (5, 320)):
                        d = T[5][:, j]-T[e][:, j]; out[f"{k} | desacuerdo 2 pasos menos {DIN[e]} | N={n}"] = [round(100*float(d.mean()), 1), round(196*float(d.std()/np.sqrt(len(d))), 1)]
        guarda("N necesario (1500 universos)", n80); guarda("diferencia pareada en puntos [media, +-IC95]", out)
        for q, v in {**n80, **out}.items(): print(q, v)
    if modo == "tiempos":
        r = {e: [] for e in range(8)}
        for e in r: tanda("din", e, 1., .05, M=1)
        for rep in range(15):
            for e in np.random.default_rng(rep).permutation(8):
                t = time.process_time(); tanda("din", int(e), 1., .05, M=30); r[int(e)].append((time.process_time()-t)/30/320*1e6)
        o = {DIN[e]: [round(float(np.median(v)), 2), round(float(np.min(v)), 2), round(float(np.max(v)), 2)] for e, v in r.items()}
        guarda("microsegundos por experimento, incluye sorteo y ajuste [mediana,min,max]", o); print(o)
    if modo == "directo": guarda("directo", informe("dir", DIR, (1., 2., 3.)))
    if modo == "dinamico": guarda("dinamico, ruido en el sistema", informe("din", DIN, (.5, 1.)))
    if modo == "medida": guarda("dinamico, ruido en la medida", informe("din", DIN, (1.,), med=1))
