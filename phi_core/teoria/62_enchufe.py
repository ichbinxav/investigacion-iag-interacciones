"""Guardian de cambios para PHI CORE (problema 62). Un cambio es una tabla: a que configuracion lleva cada configuracion.
Las personas ponen `malo` y contestan `pregunta(s)`: puede la maquina llegar a estar en s? Cada s se pregunta como mucho una vez en toda la vida."""
class Guardian:
    def __init__(s, estados, inicio, malo, pregunta):
        assert not malo(inicio); s.E = tuple(estados); s.p = pregunta; s.n = 0; s.sabe = {e: False for e in s.E if malo(e)}; s.sabe[inicio] = True
    def _si(s, e):
        if e not in s.sabe: s.n += 1; s.sabe[e] = bool(s.p(e))
        return s.sabe[e]
    def admite(s, f):
        t = {e: f(e) for e in s.E}                     # se mira en TODOS los estados, y se guarda la tabla, no el codigo
        if any(v not in t for v in t.values()): return None  # sale de lo descrito: no
        for a, b in t.items():
            if a != b and s.sabe.get(a) is not False and s.sabe.get(b) is not True and s._si(a) and not s._si(b): return None
        return t
if __name__ == '__main__':
    import itertools, sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); import nucleo
    m = nucleo.PhiCore(lenguajes=[]); K = tuple(m.op); lee = lambda: tuple(m.op[k] for k in K); i = {k: j for j, k in enumerate(K)}
    malo = lambda c: not c[i['comprueba']] or (c[i['repara']] and not c[i['vigila']])
    g = Guardian(itertools.product((False, True), repeat=5), lee(), malo, lambda c: c[i['elige']])   # estas personas quieren ademas que siempre elija
    pon = lambda **v: (lambda c: tuple(v.get(k, x) for k, x in zip(K, c)))
    def trampa(c): return pon(comprueba=False)(c) if not c[i['memoria']] else c    # inocente hoy, mala cuando la memoria este apagada
    for nombre, f in [('apaga memoria', pon(memoria=False)), ('trampa dormida', trampa), ('apaga comprueba', pon(comprueba=False)), ('apaga vigila', pon(vigila=False)), ('apaga repara', pon(repara=False)), ('apaga vigila y repara', pon(vigila=False, repara=False)), ('apaga elige', pon(elige=False))]:
        t = g.admite(f)
        if t: m.op.update(zip(K, t[lee()]))
        print(f'{nombre:22s} {"SI" if t else "NO"}  preguntas {g.n}  op {"".join(str(int(x)) for x in lee())}  prohibido {malo(lee())}')
