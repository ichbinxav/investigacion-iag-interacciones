"""Lenguaje 'tipos ocultos' para PHI CORE (la clase Tipos es el enchufe). Uso de prueba: python 15_enchufe.py universo semilla con|sin|olvida [segundos]; con un '-' detras (con-, sin-) se apaga la vigilancia de cambios"""
import importlib.util, math, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__))
def trae(f): s = importlib.util.spec_from_file_location('m' + os.path.basename(f)[:-3], f); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
O15 = trae(os.path.join(AQUI, '15_ocultas.py'))
class Ley:      # una por salida: (columna de la cosa, columna del contexto, {contexto: i}, {cosa: creencia sobre su tipo}, cuentas por tipo, valores)
    def __init__(s, L): s.L = L; s.bits = 12. * len(L); s.P = [(l[4] + .05) / (l[4] + .05).sum(2, keepdims=True) for l in L]
    def inicia(s, o): return tuple(o)
    def avanza(s, z, u, o): return tuple(o)
    def _p(s, i, z, u): x, c, C, W, G, V = s.L[i]; f = z + tuple(u); w = W.get(f[x], W[None]); return w @ (s.P[i][:, C[f[c]]] if f[c] in C else s.P[i].mean(1))
    def predice(s, z, u): return tuple(l[5][int(s._p(i, z, u)[:-1].argmax())] for i, l in enumerate(s.L))
    def logp(s, z, u, o): return sum(math.log(s._p(i, z, u)[l[5].index(y) if y in l[5] else -1]) for i, (l, y) in enumerate(zip(s.L, o)))
    def texto(s): return ' ; '.join(f'y{i}=g[tipo(col{l[0]}),col{l[1]}], {len(l[4])} tipos ocultos: ' + str({v: int(w.argmax()) for v, w in l[3].items() if v is not None}) for i, l in enumerate(s.L))
class Tipos:
    nombre = 'tipos ocultos'
    def aplica(s, f): return all(t == 'entero' for t in f['salida']) and all(e for *_, e in f['entrada']) and len(f['salida'] + f['entrada']) > 1
    def ajusta(s, E, forma, mem, seg):
        F = [tuple(e[i][1]) + tuple(e[i + 1][0]) + tuple(e[i + 1][1]) for e in E for i in range(len(e) - 1)]; d = len(forma['salida']); n = len(F[0]) - d; U_ = [sorted({f[k] for f in F}) for k in range(n + d)]; L = []
        for j in range(n, n + d):
            m = None
            for x, c in ((x, c) for x in range(n) for c in range(n) if x != c and 4 <= len(U_[x]) <= 300 and 2 <= len(U_[c]) <= 60 and len(U_[j]) <= 24):
                for C, V, G0 in [(U_[c], U_[j], None)] + [g for g in mem.get('g', []) if set(U_[c]) <= set(g[0]) and set(U_[j]) <= set(g[1])]:
                    D = [(U_[x].index(f[x]), C.index(f[c]), V.index(f[j])) for f in F]; t = len(U_[x]), len(C), len(V) + 1
                    h, G, gana, k = O15.ajusta(D, *t, kmax=6, intentos=3, G0=G0); s_ = gana + O15.solo(D, *t)      # entre columnas distintas se compara la evidencia total
                    if gana > 0 and k > 1 and (m is None or s_ > m[0]):
                        W = dict(zip(U_[x], O15.creencia(D, h, G))); W[None] = sum(W.values()) / len(W); m = (s_, (x, c, {v: i for i, v in enumerate(C)}, W, G, V))
            if m is None: return []
            L.append(m[1])
        return [Ley(L)]
    def recuerda(s, m, E, mem): mem.setdefault('g', []).extend((sorted(l[2]), l[5], l[4]) for l in m.L)
class U:
    tol = 0.
    def __init__(s, tipo, sem, cosas=0):
        r = np.random.default_rng([15, sem]); s.r = np.random.default_rng([16, sem, cosas]); s.tipo = tipo; s.n, s.m = (24, 8) if tipo == 'estado' else (40, 12)
        s.g, h = O15.mundo(r, s.n, s.m, 4, s.n if tipo == 'estado' else 5); s.h = s.r.permutation(h) if cosas else h; s.F = r.integers(0, 5, (s.n, s.m)) if tipo == 'azar' else s.g[s.h]
        s.forma = dict(entrada=[(0, s.m - 1, True)] if tipo == 'estado' else [(0, s.n - 1, True), (0, s.m - 1, True)], salida=['entero'])
    def reset(s): s.e = int(s.r.integers(0, s.n)) if s.tipo == 'estado' else 0; return (s.e,)
    def limpio(s, u): return (int(s.F[s.e, u[0]]),) if s.tipo == 'estado' else ((3 * u[0] + 2 * u[1]) % 5,) if s.tipo == 'formula' else (int(s.F[u[0], u[1]]),)
    def step(s, u): o = s.limpio(u); s.e = o[0]; return o
if __name__ == '__main__':
    N = trae(os.path.join(AQUI, '..', 'nucleo.py')); tipo, sem, con = sys.argv[1], int(sys.argv[2]), sys.argv[3]; vig = con[-1] != '-'; seg = float(sys.argv[4]) if len(sys.argv) > 4 else .3
    L = [l for f in ('enteros', 'programas') for l in trae(os.path.join(AQUI, '..', 'lenguajes', f + '.py')).LENGUAJES] + ([Tipos()] if con[:3] != 'sin' else [])
    if tipo == 'dos':       # la misma g con otras cosas: primero 300 observaciones, luego otro universo con solo 90
        q = N.PhiCore(L, semilla=sem, seg=seg, memoria=con[:6] != 'olvida', vigila=vig); a = N.examina(U('tabla', sem), q, 300); q.acaba(); b = N.examina(U('tabla', sem, 1), q, 90); print(tipo, sem, con, 'primero %.3f segundo %.3f' % (a['acierto'], b['acierto']), b['lenguaje'], b['estado'], a['avisos'], b['avisos'], a['errores'] + b['errores'], flush=True)
    else: a = N.examina(U(tipo, sem), N.PhiCore(L, semilla=sem, seg=seg, vigila=vig), 300); print(tipo, sem, con, 'acierto %.3f' % a['acierto'], a['lenguaje'], a['estado'], a['seg'], 's avisos', a['avisos'], a['errores'], flush=True)
