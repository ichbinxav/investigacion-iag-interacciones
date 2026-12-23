"""CZ_E: 'explicaciones minimas' de COGNITION ZERO H130 (rama paralela, H121) como pieza opcional de PHI CORE. LENGUAJES = [Minimas()].

Que hace. Para cada salida busca los grupos MAS PEQUENOS de mandos que bastan para explicar todo lo visto (cada par de entradas con
salida distinta obliga a incluir algun mando en que difieran) y predice con la tabla de esos mandos. Si varios grupos del mismo tamano
empatan, votan; si no hay voto, decide el vecino mas cercano. No ajusta numeros: solo elige de que depende cada salida.

De donde sale cada parte (ZIP COGNITION_ZERO_H130.zip, tambien dentro de COGNITION_ZERO_Traspaso_Maestro.zip en ramas_paralelas/h130/H130):
 - items()                      copiado tal cual de H130/h120/engine.py
 - order(), minimum(), refine() copiados tal cual de H130/agent.py
 - Concept (add, tables, infer) de H130/agent.py, con tres cambios y nada mas:
     1 la entrada es una tupla de mandos enteros, no un entero de 6 bits (x^z pasa a ser 'mandos en que difieren', x&s a 'los mandos de s');
     2 la salida puede tener mas de dos valores (el voto es por mayoria simple; con dos valores da lo mismo que el original, comprobado);
     3 donde el original hacia 'assert' (misma entrada, otra salida) aqui se abandona: el lenguaje devuelve [] y no molesta.
 - _valvulas, _rotores, _balanza (solo para la prueba del final) copiados de H130/holdout/worlds.py (_pressure, _phase, _load).
 NO se ha portado: Scientist.choose/proposals (elegir la pregunta) porque en PHI CORE eso lo hace nucleo._prueba y no se toca; ni las
 preguntas 'sobre efectos' (H123), que la revision agentes/cz_h130_h140 midio que empeoran.
Nuevo, escrito hoy para cumplir el contrato: Minimas (aplica, ajusta) y Modelo (bits, logp honrado, texto).

Limites: mundos SIN estado y SIN ruido, mandos enteros de pocos valores, salidas enteras. Con estado o con ruido aparece una
contradiccion y se retira. El error que declara (logp) sale de predecir cada entrada nueva antes de mirarla, en la segunda mitad de los datos.

Prueba en mundos propios (los tres tipos de H130, semillas nuevas):  python cz_e.py mundos n semilla0 cuantos salida.jsonl [seg]
   por cada mundo corre la maquina sola y la maquina con esta pieza y apunta funciones exactas (de 6) y bits acertados en entradas no vistas.
   python cz_e.py lee salida.jsonl   resume."""
import math, time
from functools import lru_cache

# ------------------------------------------------------------------ original: H130/h120/engine.py
def items(mask):
    while mask:
        b=mask&-mask
        yield b
        mask-=b

# ------------------------------------------------------------------ original: H130/agent.py
def order(s):
    return s.bit_count(), s

def minimum(sets):
    out=[]
    for s in sorted(set(sets),key=order):
        if not any((t & s)==t for t in out):
            out.append(s)
    return tuple(out)

@lru_cache(maxsize=16384)
def refine(front,diff):
    """Minimal hitting sets after adding a new distinguishing condition."""
    sets=[]
    for s in front:
        if s & diff: sets.append(s)
        else: sets.extend(s|b for b in items(diff))
    return minimum(sets)

# ------------------------------------------------------------------ adaptado de H130/agent.py (class Concept)
class _Fuera(Exception): pass
TOPE = 4000                                                       # grupos vivos como mucho; el original no tenia tope (solo 6 mandos)
def _dif(x, z): return sum(1 << i for i, (a, b) in enumerate(zip(x, z)) if a != b)          # original: x^z
@lru_cache(maxsize=4096)
def _pos(s): return tuple(i for i in range(s.bit_length()) if s >> i & 1)
def _proy(x, s): return tuple(x[i] for i in _pos(s))                                        # original: x&s
def _gana(votes):
    "el valor mas votado si es unico; None si hay empate o no hay votos (original: 2*sum(votes)!=len(votes))"
    if not votes: return None
    c = {}
    for v in votes: c[v] = c.get(v, 0) + 1
    m = max(c.values()); g = [v for v, k in c.items() if k == m]
    return g[0] if len(g) == 1 else None

class Concept:
    """An observable. front = grupos minimos de mandos que explican lo visto."""
    def __init__(self):
        self.obs={}
        self.front=(0,)
        self.cache=None
    def add(self,x,b):
        if x in self.obs:
            if self.obs[x]!=b: raise _Fuera('misma entrada, otra salida')                  # original: assert
            return
        for z,v in self.obs.items():
            if b!=v:
                self.front=refine(self.front,_dif(x,z))
                if len(self.front)>TOPE: raise _Fuera('demasiados grupos')
        self.obs[x]=b
        self.cache=None
    def tables(self):
        if self.cache is None:
            self.cache=[]
            for s in self.front:
                table={}
                for x,y in self.obs.items():
                    table.setdefault(_proy(x,s),(y,x))
                self.cache.append((s,table))
        return self.cache
    def infer(self,x):
        # Discrete model selection. No fitted coefficients.
        options=self.tables()
        k=options[0][0].bit_count()
        votes=[table[_proy(x,s)][0] for s,table in options
               if s.bit_count()==k and _proy(x,s) in table]
        g=_gana(votes)
        if g is not None: return g
        # Explicit fallback only for scoring point predictions, never a proof.
        d=min(_dif(x,z).bit_count() for z in self.obs)
        votes=[v for z,v in self.obs.items() if _dif(x,z).bit_count()==d]
        g=_gana(votes)
        return min(votes) if g is None else g                                               # original: empate -> 0

# ------------------------------------------------------------------ nuevo: contrato de PHI CORE
class Modelo:
    def __init__(s, C, fallos, cuenta, forma):
        s.C, s.m = C, len(C); s.V = [sorted(set(c.obs.values())) for c in C]; n = len(C[0].obs)
        s.e0 = .5 / (n + 1.)                                       # entrada ya vista: el mundo no tiene ruido (si lo tuviera, nos habriamos retirado)
        s.e = [min(.5, max(s.e0, (f + .5) / (cuenta + 1.))) for f in fallos]      # entrada nueva: fallos al predecirla antes de mirarla
        s.bits = float(sum(len(forma['entrada']) + len(c.tables()[0][1]) * math.log2(max(2, len(v))) for c, v in zip(C, s.V))); s.memo = {}
    def _p(s, u):
        x = tuple(int(v) for v in u)
        if x not in s.memo: s.memo[x] = tuple(c.obs[x] if x in c.obs else c.infer(x) for c in s.C)
        return x, s.memo[x]
    def inicia(s, o): return None
    def avanza(s, z, u, o): return None
    def predice(s, z, u): return s._p(u)[1]
    def logp(s, z, u, o):
        "1-e al valor previsto; e repartido entre los demas valores vistos y, con muy poco, los nunca vistos. Suma como mucho 1"
        x, p = s._p(u); r = 0.
        for j in range(s.m):
            e = s.e0 if x in s.C[j].obs else s.e[j]; k = len(s.V[j]); v = int(o[j])
            r += math.log(1 - e) if v == p[j] else math.log(e / k) if v in s.V[j] else math.log(e / k) - (abs(v) + 2) * math.log(2)
        return max(-30., r)
    def texto(s):
        T = []
        for j, c in enumerate(s.C):
            f = c.front; k = f[0].bit_count(); n = sum(q.bit_count() == k for q in f)
            T.append(f"y{j}=tabla[{','.join('u%d' % i for i in _pos(f[0])) or 'nada'}]" + (f' ({n} grupos empatan)' if n > 1 else ''))
        return 'explicacion minima: ' + '; '.join(T)

class Minimas:
    nombre = 'cz_minimas'
    def aplica(s, forma):
        E = forma['entrada']; return 2 <= len(E) <= 16 and all(e and b - a <= 15 for a, b, e in E) and len(forma['salida']) > 0 and all(t == 'entero' for t in forma['salida'])
    def ajusta(s, historia, forma, memoria, segundos):
        fin = time.process_time() + .8 * segundos; P = [(tuple(int(v) for v in u), tuple(int(v) for v in o)) for e in historia for u, o in e[1:]]
        D = set(x for x, _ in P)
        if len(D) < 6: return []
        m = len(forma['salida']); C = [Concept() for _ in range(m)]; fallos = [0] * m; cuenta = 0; mitad = len(D) // 2
        try:
            for x, y in P:
                if x not in C[0].obs and len(C[0].obs) >= mitad:           # entrada nueva en la segunda mitad: se predice ANTES de mirarla
                    cuenta += 1
                    for j in range(m): fallos[j] += C[j].infer(x) != y[j]
                for j in range(m): C[j].add(x, y[j])
                if time.process_time() > fin: return []
        except _Fuera: return []
        return [Modelo(C, fallos, cuenta, forma)]

LENGUAJES = [Minimas()]

# ------------------------------------------------------------------ prueba en mundos propios (no es el examen)
def _valvulas(rng):                                               # original: H130/holdout/worlds.py _pressure
    parents = [[], [], [0], [1] if rng.randrange(2) else [0, 1]]
    for i in (4, 5):
        parents.append(sorted(rng.sample(range(i), rng.choice([1, 2, 2, 3]))))
    def observe(x):
        pressure = []
        for gate, upstream in zip(x, parents):
            supply = not upstream or any(pressure[i] for i in upstream)
            pressure.append(int(gate and supply))
        return pressure
    return observe
def _rotores(rng):                                                # original: _phase
    size = rng.randint(3, 6)
    pairs = [(i, (i + 1) % size) for i in range(size)]
    pairs.extend((rng.randrange(i), i) for i in range(size, 6))
    offset = [rng.randrange(2) for _ in pairs]
    def observe(x):
        return [x[i] ^ x[j] ^ b for (i, j), b in zip(pairs, offset)]
    return observe
def _balanza(rng):                                                # original: _load
    masses = [rng.randint(1, 3) for _ in range(6)]
    arms = [-3, -2, -1, 1, 2, 3]
    local = [rng.choice([1, sum(masses[i:i+2])]) for i in (0, 2, 4)]
    total = sum(masses)
    low = rng.randint(total // 3, total // 2)
    high = total - low + 1
    def observe(x):
        loads = [m * v for m, v in zip(masses, x)]
        pair = [sum(loads[i:i+2]) for i in (0, 2, 4)]
        torque = sum(a * w for a, w in zip(arms, loads))
        return [int(w >= t) for w, t in zip(pair, local)] + [
            int(sum(loads) >= low), int(sum(loads) >= high), int(torque > 0)]
    return observe
def _build(seed):                                                 # original: build(), sin la leyenda
    from random import Random
    rng = Random(seed); observe = (_valvulas, _rotores, _balanza)[seed % 3](rng)
    inputs, outputs = list(range(6)), list(range(6)); rng.shuffle(inputs); rng.shuffle(outputs); rows = []
    for mask in range(64):
        signals = observe([(mask >> j) & 1 for j in inputs]); rows.append(sum(val << j for val, j in zip(signals, outputs)))
    return rows, ('valvulas', 'rotores', 'balanza')[seed % 3]
class _Mundo:
    tol = 0
    def __init__(s, rows): s.rows = rows; s.forma = dict(entrada=[(0, 1, True)] * 6, salida=['entero'] * 6); s.vistos = set()
    def _f(s, u): y = s.rows[sum(int(b) << i for i, b in enumerate(u))]; return tuple((y >> j) & 1 for j in range(6))
    def limpio(s, u): return s._f(u)
    def reset(s): return (0,) * 6
    def step(s, u): s.vistos.add(tuple(int(b) for b in u)); return s._f(u)
def _mundos(a):
    import sys, os, json; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); import numpy as np, nucleo
    n, s0, cu, sal = int(a[0]), int(a[1]), int(a[2]), a[3]; seg = float(a[4]) if len(a) > 4 else 1.5; hechos = set()
    try: hechos = {json.loads(l)['k'] for l in open(sal)}
    except Exception: pass
    for k in range(s0, s0 + cu):
        if k in hechos: continue
        rows, fam = _build(k); d = dict(k=k, familia=fam, n=n, seg=seg)
        for brazo in ('base', 'con'):
            L = [l for x in nucleo.carga('lenguajes', 'LENGUAJES') for l in x] + ([Minimas()] if brazo == 'con' else [])
            w = _Mundo(rows); t = time.time(); M = nucleo.PhiCore(L, semilla=k, seg=seg); M.nuevo(w.forma); M.explora(nucleo._grifo(w, n), n); M.acaba(); m = M.predictor()
            r = np.random.default_rng([9, k]); ok = [True] * 6; b = tot = 0
            for x in range(64):
                u = tuple((x >> i) & 1 for i in range(6)); v = w._f(u); up = tuple(int(q) for q in r.integers(0, 2, 6)); p = m.predice(m.avanza(m.inicia((0,) * 6), up, w._f(up)), u)
                for j in range(6):
                    c = int(p[j]) == v[j]; ok[j] &= c
                    if u not in w.vistos: b += c; tot += 1
            d[brazo] = dict(funciones=sum(ok), bits=b, de=tot, distintas=len(w.vistos), estado=M.estado, lenguaje=getattr(M.C[0][3], 'nombre', None), reloj=round(time.time() - t, 1))
        open(sal, 'a').write(json.dumps(d) + '\n')
def _lee(a):
    import json; R = [json.loads(l) for l in open(a[0])]
    for f in ('valvulas', 'rotores', 'balanza', 'todas'):
        Q = [r for r in R if f in (r['familia'], 'todas')]
        if not Q: continue
        g = sum(r['con']['funciones'] > r['base']['funciones'] for r in Q); p = sum(r['con']['funciones'] < r['base']['funciones'] for r in Q)
        print(f"{f:9s} mundos {len(Q):3d}  funciones exactas base {sum(r['base']['funciones'] for r in Q)} -> con {sum(r['con']['funciones'] for r in Q)} de {6 * len(Q)}"
              f"  gana/empata/pierde {g}/{len(Q) - g - p}/{p}  bits no vistos {sum(r['base']['bits'] for r in Q)}/{sum(r['base']['de'] for r in Q)} -> {sum(r['con']['bits'] for r in Q)}/{sum(r['con']['de'] for r in Q)}"
              f"  elegida la pieza en {sum(r['con']['lenguaje'] == 'cz_minimas' for r in Q)}  reloj {sum(r['base']['reloj'] for r in Q):.0f} -> {sum(r['con']['reloj'] for r in Q):.0f} s")
if __name__ == '__main__':
    import sys
    dict(mundos=_mundos, lee=_lee)[sys.argv[1]](sys.argv[2:])
