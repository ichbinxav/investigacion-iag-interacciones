"""CZ_C: el aprendiz de instrucciones en flujo de COGNITION ZERO H101 (bloque H101-H107), como pieza opcional de PHI CORE.

De donde sale cada parte (ZIP COGNITION_ZERO_H101_H107.zip, carpeta H101/):
  - Refuse, run, words, learn : copiados TAL CUAL de H101/learner.py (bloque marcado ORIGINAL; no se ha tocado ni una linea).
  - Flujo, ModeloFlujo         : nuevos. Solo traducen el contrato de PHI CORE (historia de episodios -> palabras y respuestas) y envuelven
                                 la maquina aprendida como Modelo (bits, inicia, predice, logp, avanza, texto).
  - pregunta / activa          : nuevos. H101 PREGUNTA palabras enteras desde el principio; el contrato de hoy no deja a un lenguaje pedir
                                 entradas (las elige nucleo.py paso a paso). 'activa(maquina)' cambia EN MEMORIA maquina.explora por un
                                 explorador que hace las preguntas que learn() pide. No edita nucleo.py. La auditoria de H101
                                 (experiment.py: palabras cortas + palabras al azar de 5 a 20) se conserva: las palabras al azar de los
                                 puestos 3, 6, 9... son los episodios que el nucleo aparta para comprobar, y learn() no las ve.
  No se portan: proof() (experiment.py) porque mira la maquina verdadera por dentro; select() (reuse.py, H106-H107) porque su ventaja en
  preguntas desaparece frente a una palabra al azar (agentes/cz_h101_h115); certificate() (promote.py, H105) porque es una prueba de
  que una funcion no sale del lenguaje H91, no un predictor.

Como lenguaje a secas (LENGUAJES, sin 'activa') casi siempre calla: learn() necesita palabras concretas y con datos elegidos por el nucleo
faltan; entonces devuelve [] y la maquina queda como estaba.
Limites: mandos y salidas enteros, como mucho 8 combinaciones de mandos, mundo sin ruido que empieza siempre igual. Si no, calla (y 'activa'
devuelve el mando al explorador normal).   Medidas: cz_c.md"""
import math, types, itertools
import numpy as np

# ====================================================================== ORIGINAL: H101/learner.py, sin cambios
from itertools import product
class Refuse(Exception):pass

def run(model,x):
    s=0;out=[]
    for a in x:
        s,y=model[s][a];out.append(y)
    return ''.join(out)

def words(A,n):
    for k in range(n+1):
        for w in product(A,repeat=k):yield ''.join(w)

def learn(A,ask,audit,limit=64,budget=10000):
    cache={};tests=list(A);history=[]
    def query(x):
        if x not in cache:
            if len(cache)>=budget:raise Refuse('budget')
            cache[x]=ask(x)
        return cache[x]
    def delta(p,w):
        a,b=query(p),query(p+w)
        if not b.startswith(a):raise Refuse('prefix')
        return b[len(a):]
    if query(''):raise Refuse('empty')
    while True:
        def key(p):return tuple(delta(p,w) for w in tests)
        reps=[''];seen={key(''):0};model=[]
        for p in reps:
            row={}
            for a in A:
                k=key(p+a)
                if k not in seen:
                    if len(reps)>=limit:raise Refuse('states')
                    seen[k]=len(reps);reps.append(p+a)
                row[a]=(seen[k],delta(p,a))
            model.append(row)
        bad=next((x for x in audit if run(model,x)!=query(x)),None)
        history.append(dict(states=len(model),queries=len(cache),counterexample=bad))
        if bad is None:return model,cache,history,tests
        # Find a transition where representative substitution changes output
        # of the unconsumed suffix. It separates two formerly merged prefixes.
        st=0
        for i,a in enumerate(bad):
            old=reps[st]+a;st=model[st][a][0];rest=bad[i+1:]
            if delta(old,rest)!=delta(reps[st],rest):
                assert rest not in tests
                tests.append(rest);break
        else:raise AssertionError
# ====================================================================== fin del original

class _Cod:
    "mandos <-> letras ('A', 'B', ...) y salidas <-> letras: learn() trabaja con cadenas"
    def __init__(s, forma):
        s.ok = all(e for _, _, e in forma['entrada']) and len(forma['entrada']) > 0 and all(t == 'entero' for t in forma['salida']) and len(forma['salida']) > 0
        s.U = list(itertools.product(*[range(int(a), int(b) + 1) for a, b, _ in forma['entrada']])) if s.ok else []
        s.ok = s.ok and 2 <= len(s.U) <= 8; s.A = ''.join(chr(65 + i) for i in range(len(s.U))); s.l = {u: c for u, c in zip(s.U, s.A)}; s.u = {c: u for u, c in zip(s.U, s.A)}; s.o = {}; s.v = []
    def letra(s, u): return s.l[tuple(int(x) for x in u)]
    def sal(s, o):
        o = tuple(int(x) for x in o)
        if o not in s.o: s.o[o] = chr(48 + len(s.v)); s.v.append(o)
        return s.o[o]
class _Trie:
    "palabra -> respuesta, con todos sus prefijos. mete() devuelve False si el mundo se contradice (ruido o arranque variable)"
    def __init__(s): s.t = {'': ''}; s.o0 = None
    def mete(s, cod, e):
        if s.o0 is None: s.o0 = e[0][1]
        if tuple(e[0][1]) != tuple(s.o0): return False
        w = y = ''
        for u, o in e[1:]:
            w += cod.letra(u); y += cod.sal(o)
            if s.t.setdefault(w, y) != y: return False
        return True
    def largas(s):
        W = sorted(s.t); return sorted((w for i, w in enumerate(W) if not (i + 1 < len(W) and W[i + 1].startswith(w))), key=lambda w: (len(w), w))
class ModeloFlujo:
    def __init__(s, cod, m, o0, n):
        s.cod, s.m, s.o0 = cod, m, tuple(o0); s.M = max(2, len(cod.v)); s.bits = len(m) * len(cod.A) * (math.log2(len(m) + 1) + math.log2(s.M)); s.eps = 1. / (n + 2.)
    def inicia(s, o): return 0
    def predice(s, z, u): return s.cod.v[ord(s.m[z][s.cod.letra(u)][1]) - 48]
    def logp(s, z, u, o):   # acierto 1-eps; el resto se reparte entre las demas salidas vistas y una casilla 'otra'
        return max(-30., math.log(1 - s.eps) if tuple(int(x) for x in o) == s.predice(z, u) else math.log(s.eps / s.M))
    def avanza(s, z, u, o): return s.m[z][s.cod.letra(u)][0]
    def texto(s): return f"instruccion en flujo (H101) de {len(s.m)} estados; " + '; '.join(f"en {i}: " + ' '.join(f"{s.cod.u[a][0] if len(s.cod.u[a]) == 1 else s.cod.u[a]}->{q} (sale {s.cod.v[ord(y) - 48][0] if len(s.cod.v[0]) == 1 else s.cod.v[ord(y) - 48]})" for a, (q, y) in r.items()) for i, r in enumerate(s.m))
class Flujo:
    nombre = 'flujo'
    def aplica(s, forma): return _Cod(forma).ok
    def ajusta(s, E, forma, memoria, segundos):
        cod = _Cod(forma); t = _Trie()
        if not cod.ok or not all(t.mete(cod, e) for e in E): return []
        def ask(x):
            if x not in t.t: raise Refuse('falta')
            return t.t[x]
        L = t.largas(); n = sum(len(e) for e in E)
        R = []                                                               # primero con todo lo visto; si faltan palabras, con la ultima auditoria completa
        for aud in (L, [w for w in memoria.get('auditoria', []) if w in t.t]):
            if not aud: continue
            try: m = learn(cod.A, ask, aud)[0]
            except (Refuse, AssertionError): continue
            R.append(ModeloFlujo(cod, m, t.o0, n))
            if all(run(m, w) == t.t[w] for w in L): break
        return R[-1:]
LENGUAJES = [Flujo()]

# ---------------------------------------------------------------------- hacer las preguntas (lo que el contrato de hoy no cubre)
class _Fin(Exception): pass
class _Raro(Exception): pass
def pregunta(maq, mundo, n):
    "gasta n observaciones haciendo las preguntas de learn(). Si el mundo no es de los suyos, devuelve el resto al explorador normal"
    cod = _Cod(maq.forma); normal = type(maq).explora
    if not cod.ok or maq.E: return normal(maq, mundo, n)
    t = _Trie(); g = [0]; r = np.random.default_rng([101, int(maq.r.integers(1 << 30))]); mem = maq.mem.setdefault('flujo', {}); mem.pop('auditoria', None)
    def azar(): return ''.join(r.choice(list(cod.A), int(r.integers(5, 21))))
    def tira(w):
        if g[0] + len(w) + 1 > n: raise _Fin()
        e = [(None, mundo.reset())]
        for c in w: e.append((cod.u[c], mundo.step(cod.u[c])))
        g[0] += len(e); maq.E.append(e); return e
    def pide(w):
        if not w: return
        if sum(len(e) > 1 for e in maq.E) % 3 == 2: tira(azar())            # este puesto lo aparta el nucleo para comprobar: learn() no lo ve
        if not t.mete(cod, tira(w)): raise _Raro()
    def ask(x):
        if x not in t.t: pide(x)
        return t.t[x]
    try:
        w = azar()[:6]; pide(w); pide(w)                                     # la misma palabra dos veces: si no sale igual, no es su mundo
        d = max(d for d in range(1, 5) if len(cod.A) ** d * (d + 1) <= max(n // 3, len(cod.A) * 2))
        for w in words(cod.A, d):
            if len(w) == d: ask(w)
        while True:
            aud = t.largas(); k = len(t.t); m = learn(cod.A, ask, aud)[0]
            if len(t.t) != k: continue                                       # learn() pregunto cosas nuevas: se auditan tambien
            mem['auditoria'] = aud
            while True:                                                      # auditoria de H101: palabras al azar hasta que una desmienta
                w = azar(); ask(w)
                if run(m, w) != t.t[w]: break
    except _Fin: pass
    except (_Raro, Refuse, AssertionError):
        mem.pop('auditoria', None); maq.n += g[0]; maq.z = None; return normal(maq, mundo, n - g[0])
    maq.n += g[0]; maq.z = None
    if g[0] < n: return normal(maq, mundo, n - g[0])                         # lo que sobra (menos que una palabra) no se tira
    maq.piensa()
def activa(maq):
    "maquina.explora pasa a preguntar como H101. Devuelve la misma maquina"
    maq.explora = types.MethodType(pregunta, maq); return maq
