"""El agente conjunto congelado (una copia; el original no se toca) con el contrato de esta prueba. Nace nuevo en cada mundo: es otra 'Nueva', hecha por otra conversacion."""
import sys, numpy as np
D = '/private/tmp/claude-501/s/366774785156/scratchpad/auto/ag/'
class Agente:
    H = {}; lib = []
    def __init__(s, semilla=0):
        [sys.path.append(D + x) for x in ('comun', 'piezas', 'rivales', 'agente') if D + x not in sys.path]
        from conjunto import Conjunto; s.a = Conjunto(semilla=semilla, memoria=False, usa=False)
    def nuevo_mundo(s): s.a.nuevo_mundo({})
    def explora(s, env): s.a.explora(env)
    def cierra(s): pass
    def fin_mundo(s): pass
    def predice_todo(s, F):
        "predice paso a paso, viendo solo el pasado de cada paseo"
        o = []
        for k, x in enumerate(F):
            e = tuple(int(z) for z in x[:5])
            if x[11] == 0: s.a.nuevo_episodio(e)
            o.append(s.a.predice(e, int(x[12])))
            if k + 1 < len(F) and F[k + 1][11] > 0: s.a.observa(e, int(x[12]), tuple(int(z) for z in F[k + 1][:5]))
        return np.array(o)
