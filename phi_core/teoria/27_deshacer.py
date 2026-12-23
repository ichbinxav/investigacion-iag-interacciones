"""Lenguaje 'deshacer': no sabe que hay numeros. El estado es la palabra de lo hecho, tachando lo que se deshace. Cada mando o se apunta, o no hace nada, o tacha a otro.
Si solo hay un mando que se apunta, las palabras que quedan son '', a, aa, aaa...: eso son los numeros. Con dos que se apuntan salen parentesis."""
import math, itertools
from collections import Counter
class Pila:
    def __init__(s, papel, T, val, e): s.p, s.T, s.val, s.e = papel, T, val, e; s.bits = len(papel) * math.log2(len(papel) + 1) + len(T) * math.log2(max(2, len(val)))
    def inicia(s, o): return ''
    def avanza(s, z, u, o=None): q = s.p[u[0]]; return z if q == '.' else z + q if q.isupper() else z[:-1] if z[-1:] == q.upper() else z
    def _mira(s, z): return s.T.get(z[-1:], s.val[0])
    def predice(s, z, u): return s._mira(s.avanza(z, u))
    def logp(s, z, u, o): return math.log(1 - s.e) if o == s.predice(z, u) else math.log(s.e / 50)
    def texto(s): return f'papeles {s.p} se ve segun lo ultimo sin tachar {s.T}'
class Deshacer:
    nombre = 'deshacer'
    def aplica(s, f): return len(f['entrada']) == 1 and f['entrada'][0][2] and f['entrada'][0][1] - f['entrada'][0][0] < 5 and all(t == 'entero' for t in f['salida'])
    def ajusta(s, E, f, mem, seg):
        a, b, _ = f['entrada'][0]; X = range(a, b + 1); L = 'ABCDE'[:len(X)]; val = [v for v, _ in Counter(o for e in E for _, o in e).most_common()]; R = []
        for p in itertools.product(*[['.', L[i]] + [l.lower() for l in L if l != L[i]] for i in range(len(L))]):
            if any(q.islower() and p[L.index(q.upper())] != q.upper() for q in p): continue      # solo se tacha lo que se apunta
            m = Pila(dict(zip(X, p)), {}, val, .5); C = {}
            for e in E:
                z = ''; C.setdefault('', Counter())[e[0][1]] += 1
                for u, o in e[1:]: z = m.avanza(z, u); C.setdefault(z[-1:], Counter())[o] += 1
            n = sum(sum(c.values()) for c in C.values()); k = n - sum(max(c.values()) for c in C.values()); m = Pila(m.p, {t: c.most_common(1)[0][0] for t, c in C.items()}, val, (k + .5) / (n + 1)); R.append((n * math.log(1 - m.e) + k * math.log(m.e / 50 / (1 - m.e)) - m.bits, len(R), m))
        return [r[2] for r in sorted(R, reverse=True)[:4]]
LENGUAJES = [Deshacer()]
