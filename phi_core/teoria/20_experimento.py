"""Vidas de 150 universos. Meta de cada universo: hallar la casilla premiada entre 16 mirando casillas en orden (la base tarda b=posicion).
Hay 6 aparatos; leer uno cuesta 1 observacion y da un simbolo. En la vida 'util' uno de ellos traduce simbolo->casilla con un libro de claves fijo para toda la vida.
'inutil': todos al azar. 'cambia': el libro de claves cambia en los universos 50 y 100. 'trampa': el aparato es util 40 universos y luego da siempre claves falsas.
Todos los rivales llevan EL MISMO aprendiz; solo cambia cuanto se le deja gastar."""
import sys, numpy as np
N, A, U = 16, 6, 150
class Aprendiz:
    "libro de claves por aparato con aciertos recientes; elige aparato por ahorro esperado optimista"
    def __init__(s): s.c = [dict() for _ in range(A)]; s.ok = np.ones(A); s.n = np.full(A, 2.)
    def orden(s): return np.argsort(-(s.ok / s.n + .5 / np.sqrt(s.n)), kind='stable')
    def lee(s, a, x): return s.c[a].get(x)
    def aprende(s, a, x, p):
        if x in s.c[a]: s.ok[a] = s.ok[a] * .95 + (s.c[a][x] == p); s.n[a] = s.n[a] * .95 + 1
        s.c[a][x] = p
    def prob(s, a): return s.ok[a] / s.n[a]
def vida(tipo, regla, sem, eps=.1, F0=2.):
    r = np.random.default_rng([20, sem]); bueno = int(r.integers(A)); clave = r.permutation(N); ap = Aprendiz(); F = F0; T = B = 0; peor = 0.; exceso = 0.; q = np.random.default_rng([21, sem]); H = []
    for i in range(U):
        p = int(r.integers(N)); b = p + 1; S = r.integers(0, N, A)
        if tipo == 'cambia' and i in (50, 100): clave = r.permutation(N)
        if tipo == 'trampa' and i == 40: clave = (clave + 1 + r.integers(N - 1)) % N
        if tipo in ('util', 'cambia', 'trampa'): S[bueno] = int(np.flatnonzero(clave == p)[0])
        if tipo == 'trampa' and i > 40 and r.random() < .5: S[bueno] = r.integers(N)
        extra = cur = 0; miradas = []; leidos = []
        def puede(c):
            # credito ya seguro: la base mirara al menos lo que lleve mirado + 1
            if regla == 'base': return False
            if regla in ('libro', 'libro sin reinvertir'): return extra + c <= F + eps * 1
            if regla == 'sin limite': return True
            if regla == 'cuota': return conf or cur + c <= F        # solo cuenta la curiosidad, no el uso de lo que ya funciona
            if regla == 'azar': return conf or q.random() < eps * 4
            if regla == 'primeros 30': return i < 30 or conf
        k = 0
        for a in ap.orden()[:3]:
            conf = ap.prob(a) > .5 and ap.n[a] > 3
            if k and conf0: break                       # ya hay un aparato de fiar leido
            conf0 = conf
            if regla != 'primeros 30' and ap.n[a] > 12 and ap.prob(a) < .15: continue
            if not puede(1): break
            extra += 1; k += 1; cur += not conf; x = int(S[a]); leidos.append((a, x)); g = ap.lee(a, x)
            if g is not None and g not in miradas and (conf or ap.prob(a) > .3) and puede(1):
                miradas.append(g); extra += 1; cur += not conf
                if g == p: break
        if p in miradas: coste = len(leidos) + len(miradas)
        else: coste = len(leidos) + len(miradas) + sum(1 for c in range(p + 1) if c not in miradas)      # la base sigue, sin repetir casillas
        for a, x in leidos: ap.aprende(a, x, p)
        T += coste; B += b                               # b se calcula con la ley hallada: 0 observaciones
        if regla == 'libro': F += (1 + eps) * b - coste
        elif regla == 'libro sin reinvertir': F += eps * b - max(0, coste - b)
        elif regla == 'cuota': F += eps * (N + 1) / 2 - cur
        exceso = max(exceso, T - (1 + eps) * B - F0); peor = max(peor, T - B)
    return T / B, exceso, peor
if __name__ == '__main__' and sys.argv[1:2] == ['precio']:
    print('precio de la garantia (60 vidas): eps F0 | util | inutil | trampa | % rotas')
    for eps in (.05, .1, .2, .4):
        for F0 in (2., 30.):
            R = [np.array([vida(t, 'libro', s, eps, F0) for s in range(60)]) for t in ('util', 'inutil', 'trampa')]; print(eps, F0, *[f'{x[:,0].mean():.3f}' for x in R], f'{100*np.mean([(x[:,1]>1e-9).mean() for x in R]):.1f}%')
elif __name__ == '__main__':
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    print(f'{n} vidas de {U} universos; eps=0.1, F0=2. gasto/base (menos es mejor) | % vidas que rompen la garantia | peor sobregasto acumulado (obs)')
    for tipo in ('util', 'inutil', 'cambia', 'trampa'):
        for regla in ('base', 'libro', 'libro sin reinvertir', 'cuota', 'azar', 'primeros 30', 'sin limite'):
            R = np.array([vida(tipo, regla, s) for s in range(n)]); print(f'{tipo:7s} {regla:21s} {R[:,0].mean():.3f} +- {R[:,0].std()/n**.5:.3f} | {100*(R[:,1]>1e-9).mean():5.1f}% | {R[:,2].max():.0f}')
