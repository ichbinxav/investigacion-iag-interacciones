"""Auditoria 04. Mide en los mundos de practica (sin tocarlos): reparto de operaciones por turnos y parejas ya vistas en la vida.
Uso: prueba_mundos2.py desde hasta [modulo]   (modulo: mundos_practica, o mundos_corregido de esta carpeta)"""
import sys, os, time, collections as C, importlib
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(AQ, '..', '..', 'automejora', 'maquina'), AQ]
W = importlib.import_module(sys.argv[3] if len(sys.argv) > 3 else 'mundos_practica')
ult = {}; vistos = set(); L = None; idx = lambda T: next((k for k, q in enumerate(L or []) if q is T), None)
bib = W.biblioteca
def biblioteca(r, prohibidas=()):
    "la biblioteca de la vida, exacta; las de usar y tirar, sin el filtro lento en_lenguaje (vidas equivalentes, no identicas)"
    global L
    if L is None: L = bib(r, prohibidas); return L
    q = W.en_lenguaje; W.en_lenguaje = lambda T: False
    try: return bib(r, prohibidas)
    finally: W.en_lenguaje = q
W.biblioteca = biblioteca
c2, so, me = W.cat2, W.solo, W.mete
def cat2(r): u = c2(r); ult['u'] = u[:3]; return u
def solo(T, r): f = so(T, r); f.k = idx(T); return f
def mete(f, r, usados=None): h = me(f, r); h.k = getattr(f, 'k', None); return h
W.cat2, W.solo, W.mete = cat2, solo, mete; W.PAPELES['solo'] = solo
de = W.PAPELES['dentro']
def dentro(T, r):
    f = de(T, r); k = idx(T)
    if k is not None: vistos.add((k, ult['u']))
    return f
W.PAPELES['dentro'] = dentro
for v in range(int(sys.argv[1]), int(sys.argv[2])):
    L = None; vistos.clear(); t = time.time(); T, B, vi = W.vida(v, 100); ce = W.cerca(v, B, vi); se = None
    n = C.Counter(); mal = 0; tot = 0
    for w in ce:
        for a in w['acciones_ajenas']:
            f = next(l for l in w['mundo'].E[a].values() if callable(l)); n[f.k] += 1; tot += 1; mal += (f.k, f.par) in vistos
    print(f"vida {v}: usos por operacion en 'cerca' {[n[k] for k in range(6)]}; pareja ya vista en el papel 'dentro' {mal}/{tot}; tipos {dict(C.Counter(w['tipo'] for w in T))}; {time.time()-t:.0f} s", flush=True)
