"""Lenguaje 'copias' + episodio eco (39.md). La salida tras x1..xn se trata como f(x1..xn) y se busca f(x)=g(puntas, f(copias menores)).
Sin choques: ninguna clave (puntas, valores de las copias) aparece con dos salidas distintas."""
import math
from collections import Counter
HIP = ('i', 't', 'c', 'it', 'itc')           # i: sin la ultima letra (cabo)  t: sin la primera (cola)  c: sin las dos (centro)
def clave(h, a, b, vi, vt, vc):
    return h, (a if h != 'i' else 0), (b if h != 't' else 0), *(v for q, v in zip('itc', (vi, vt, vc)) if q in h)
class Copias:
    def __init__(s, h, g, base, vals, resto): s.h, s.g, s.base, s.V, s.r = h, g, base, vals, resto; s.bits = 3 + (len(g) + len(base)) * math.log2(max(2, len(vals)))
    def inicia(s, o): return ((), (o,))          # palabra y columna: f(x[i..n]) para cada i, y f(vacio) al final
    def _col(s, z, u):
        w, C = z; w = w + (u,); n = len(w); N = [None] * n + [C[-1]]
        for i in range(n - 1, -1, -1):
            N[i] = s.base.get(u) if i == n - 1 else s.g.get(clave(s.h, w[i], u, C[i], N[i + 1], C[i + 1]))
        return w, tuple(N)
    def predice(s, z, u): p = s._col(z, u)[1][0]; return s.r if p is None else p      # None: casilla nunca vista; la duda se arrastra, no se rellena
    def vacia(s, z, u):
        "la letra u llevaria a una casilla de g que aun no se ha visto, con todas sus copias ya sabidas"
        N = s._col(z, u)[1]; w, C = z[0] + (u,), z[1]; v = (C[0], N[1], C[1] if len(C) > 1 else 0)
        return N[0] is None and all(x is not None for q, x in zip('itc', v) if q in s.h)
    def avanza(s, z, u, o): w, N = s._col(z, u); return w, (o,) + N[1:]
    def logp(s, z, u, o):
        if s._col(z, u)[1][0] is None: return math.log((s.V.get(o, 0) + .5) / (sum(s.V.values()) + .5 * (len(s.V) + 1)))
        return math.log(.99 + .01 / (len(s.V) + 1)) if o == s.predice(z, u) else math.log(.01 / (len(s.V) + 1))
    def texto(s): return f"f(x)=g(puntas, {', '.join(dict(i='f(sin la ultima)', t='f(sin la primera)', c='f(sin las puntas)')[q] for q in s.h)}); {len(s.g)} casillas"
class Lenguaje:
    nombre = 'copias'
    def aplica(s, f): return all(e for *_, e in f['entrada']) and all(t == 'entero' for t in f['salida'])
    def ajusta(s, E, forma, mem, seg):
        F = {}
        for e in E:
            w = (); F.setdefault(w, e[0][1])
            for u, o in e[1:]:
                w += (u,)
                if F.setdefault(w, o) != o: return []      # misma palabra, dos salidas: no es una funcion de la palabra
        vals = Counter(F.values()); r = vals.most_common(1)[0][0]; base = {w[0]: o for w, o in F.items() if len(w) == 1}; R = []
        for h in HIP:
            g = {}; rep = 0
            for w, o in F.items():
                if len(w) < 2: continue
                v = F.get(w[:-1]), F.get(w[1:]), F.get(w[1:-1])
                if any(x is None for q, x in zip('itc', v) if q in h): continue
                k = clave(h, w[0], w[-1], *v)
                if k in g: rep += 1
                if g.setdefault(k, o) != o: break           # CHOQUE: esta copia no existe, para siempre
            else:
                if rep >= 10: R.append(Copias(h, g, base, vals, r))
        return sorted(R, key=lambda m: m.bits)
LENGUAJES = [Lenguaje()]
def con_eco(PhiCore, nivel=2):
    "dos de cada tres episodios repiten el anterior sin su primera letra: cada paso da una ecuacion entre un problema y su copia"
    class Eco(PhiCore):
        eco = nivel                              # 1: solo repetir   2: ademas, preguntar por casillas vacias
        def _prueba(s):
            p = len(s.E[-1]) - 1; j = len(s.E) - 1
            if j % 3 and len(s.E[j - 1]) > p + 2: return s.E[j - 1][p + 2][0]
            if s.eco == 2 and len(s.forma['entrada']) == 1:
                (a, b, _), = s.forma['entrada']
                for (_, m, *_), z in zip(s.C[:5], s.zs):
                    if isinstance(m, Copias):
                        U = [u for u in range(a, b + 1) if m.vacia(z, (u,))]
                        if U: return (int(s.r.choice(U)),)
            return super()._prueba()
    return Eco
