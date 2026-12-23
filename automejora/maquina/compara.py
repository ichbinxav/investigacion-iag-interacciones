"""Varias maquinas en los mismos mundos sueltos. Uso: compara.py vida n maquinas(coma) [tipo de sexto|cerca|vida]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, mundos_practica as W, examinador as X; from motor import Maquina
v, n, ms = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3].split(','); q = sys.argv[4] if len(sys.argv) > 4 else 'cerca'; T, L = W.vida(v, max(n, 20)); C = W.cerca(v, L, n) if q == 'cerca' else T[:n] if q == 'vida' else W.sexto(v, L, q, n)
class Agente:
    "el agente conjunto congelado, desde una copia, con el mismo contrato"
    def __init__(s, **o):
        D = '/private/tmp/claude-501/s/366774785156/scratchpad/auto/ag/'; [sys.path.insert(0, D + x) for x in ('comun', 'piezas', 'rivales', 'agente') if D + x not in sys.path]
        from conjunto import Conjunto; s.a = Conjunto(semilla=v, memoria=False, usa=False)
    def nuevo_mundo(s): s.a.nuevo_mundo({})
    def explora(s, env): s.a.explora(env)
    def cierra(s): pass
    def fin_mundo(s): pass
    def pred(s, F):
        o = []
        for k, x in enumerate(F):
            e = tuple(int(z) for z in x[:5])
            if x[11] == 0: s.a.nuevo_episodio(e)
            o.append(s.a.predice(e, int(x[12])))
            if k + 1 < len(F) and F[k + 1][11] > 0: s.a.observa(e, int(x[12]), tuple(int(z) for z in F[k + 1][:5]))
        return np.array(o)
def nota(m, Q): X_, Y, T_ = Q; return float((m.pred(X_) == Y)[T_].mean()) if isinstance(m, Agente) else NOTA(m, Q)
NOTA = X.nota; X.nota = nota
for k, w in enumerate(C):
    for m in ms:
        q = Agente() if m == 'agente' else Maquina(m, v)
        if m == 'referencia': q.toma(L)
        r = X.mundo(q, w['mundo'], (v, k)); d = '' if m == 'agente' else ' '.join(f"{h[0][1]}:{h[0][0]:.2f}" for t, h in q.H.items() if t[0] in w['acciones_ajenas'])
        print(f"{v} {k} {w['tipo']:14s} {w['mundo'].eps:4} {m:10s} {r['coste']:5.0f}", ' '.join(f'{x:.2f}' for x in r['notas']), f"{r['seg']:.1f}s {d}", flush=True)
