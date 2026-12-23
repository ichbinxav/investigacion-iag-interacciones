"""Duda como intervalo: las leyes se ordenan UNA vez y toda duda del plan es un tramo (a, b) de esa lista."""
class Plan:
    def __init__(s, tabla, preguntas=None):
        "tabla[h][x] = respuesta de la ley h a la pregunta x; las leyes no pueden repetirse"
        s.T, s.X, s.hijo, s.preg, s.orden, s.M = tabla, preguntas or range(len(tabla[0])), {}, {}, [], {}
        s._abre(list(range(len(tabla)))); s.raiz = (0, len(tabla))
    def _abre(s, V):
        a = len(s.orden)
        if len(V) == 1: s.orden.append(V[0]); return (a, a + 1)
        def parte(x):
            P = {}
            for h in V: P.setdefault(s.T[h][x], []).append(h)
            return P
        x = min(s.X, key=lambda x: max(map(len, parte(x).values()))); P = parte(x)
        assert len(P) > 1, 'leyes repetidas'
        H = {y: s._abre(P[y]) for y in sorted(P)}; n = (a, len(s.orden)); s.preg[n], s.hijo[n] = x, H; return n
    def masc(s, x, y):
        "bits de las leyes, en el orden del plan, que responden y a x"
        if (x, y) not in s.M: s.M[x, y] = sum(1 << i for i, h in enumerate(s.orden) if s.T[h][x] == y)
        return s.M[x, y]
    def pregunta(s, d): return s.preg.get(d)                 # None: ya solo queda una ley
    def anota(s, d, y): return s.hijo[d].get(y)              # None: ninguna ley de la lista vale
    def vivas(s, d): return s.orden[d[0]:d[1]]
    def pasiva(s, d, x, y):
        "dato que nadie pidio: baja mientras una sola rama siga viva; nunca pierde la ley cierta"
        while d in s.hijo:
            K = [c for c in s.hijo[d].values() if any(s.T[h][x] == y for h in s.vivas(c))]
            if len(K) != 1: return d if K else None
            d = K[0]
        return d if s.T[s.orden[d[0]]][x] == y else None
class Duda:
    "duda EXACTA de un contexto: tramo del plan + resto minimo de datos que el plan no pidio. El Plan se comparte entre contextos"
    def __init__(s, plan): s.p, s.d, s.R = plan, plan.raiz, []
    def _v(s, R):
        a, b = s.d; v = (1 << b) - (1 << a)
        for x, y in R: v &= s.p.masc(x, y)
        return v
    def vivas(s): v = s._v(s.R); return [s.p.orden[i] for i in range(*s.d) if v >> i & 1]
    def pregunta(s): return s.p.pregunta(s.d)            # siempre descarta alguna ley viva
    def ve(s, x, y):
        "False: ninguna ley de la lista vale, hay que inventar otra"
        R = s.R + [(x, y)] * ((x, y) not in s.R); v = s._v(R)
        if not v: return False
        while s.d in s.p.hijo:                            # baja mientras los vivos quepan en un solo hijo
            K = [c for c in s.p.hijo[s.d].values() if v & ((1 << c[1]) - (1 << c[0]))]
            if len(K) > 1: break
            s.d = K[0]
        for r in list(R):                                 # tira los datos que ya no aportan
            Q = [q for q in R if q != r]
            if s._v(Q) == v: R = Q
        s.R = R; return True
