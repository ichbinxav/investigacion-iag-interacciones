"""11. Familias anidadas en general (arbol cualquiera, tamanos cualesquiera): formula cerrada, techo de altura y busqueda voraz."""
import numpy as np, numba as nb, sys
@nb.njit
def prueba(sem, N):
    np.random.seed(sem); mal_f = mal_h = mal_s = peor = pos = 0; q = 1.; hmax = 0.; ejm = np.zeros(1); 
    for _ in range(N):
        m = np.random.randint(1, 10); c = np.random.randint(1, 6); r = np.random.randint(0, 14); d = np.random.randint(0, 12); pa = np.full(m, -1); k = np.zeros(m, nb.int64); hj = np.zeros(m, nb.int64)
        for v in range(m):
            pa[v] = np.random.randint(-1, v) if v else -1
            k[v] = (k[pa[v]] if pa[v] >= 0 else 0) + np.random.randint(1, 6); hj[v] = np.random.randint(0, 5)
        for v in range(m - 1, -1, -1):                       # toda pieza cerrada tiene al menos dos usos debajo
            h = hj[v] + (pa == v).sum()
            if h < 2: hj[v] += 2 - h
        sg = c * k - r; n = hj.sum(); G = np.zeros(1 << m, nb.int64)
        for S in range(1 << m):
            g = 0; h = np.zeros(m, nb.int64); f = 0; ok = True
            for v in range(m):                                # filas y definiciones: la mejor pieza de S que tengan debajo
                b = 0; u = v; pr = -1
                while u >= 0:
                    if S >> u & 1:
                        if pr < 0: pr = u
                        b = max(b, sg[u])
                    u = pa[u]
                g += hj[v] * b
                if pr >= 0: h[pr] += hj[v]
                if S >> v & 1:
                    b = 0; u = pa[v]; pr = -1
                    while u >= 0:
                        if S >> u & 1:
                            if pr < 0: pr = u
                            b = max(b, sg[u])
                        u = pa[u]
                    g += b - c * k[v] - d
                    if pr >= 0: h[pr] += 1
                    if sg[v] < 0: ok = False
            G[S] = g
            if ok:
                for v in range(m):
                    if S >> v & 1: f += (h[v] - 1) * sg[v] - r - d
                if f != g: mal_f += 1
        op = G.max(); So = 0
        for S in range(1 << m):
            if G[S] == op: So = S; break                       # el mejor con menos piezas (por mascara)
            
        util = True
        for v in range(m):
            if So >> v & 1 and G[So & ~(1 << v)] >= op: util = False
        if util and So and r + d > 0:
            for v in range(m):
                L = 0; u = v
                while u >= 0: L += So >> u & 1; u = pa[u]
                x = L / np.sqrt((n - 1) * k[v] * c / (r + d)); hmax = max(hmax, x); mal_h += x >= 1
        for S in range(1 << m):
            for u in range(m):
                for v in range(u):
                    if not S >> u & 1 and not S >> v & 1 and G[S | 1 << u | 1 << v] + G[S] > G[S | 1 << u] + G[S | 1 << v]: mal_s += 1
        S = 0
        while True:
            b = -1; bg = G[S]
            for u in range(m):
                if not S >> u & 1 and G[S | 1 << u] > bg: bg = G[S | 1 << u]; b = u
            if b < 0: break
            S |= 1 << b
        pos += op > 0
        if op > 0 and G[S] < op:
            peor += 1
            if G[S] / op < q: q = G[S] / op; ejm = np.array([c, r, d, G[S], op] + list(pa) + list(k) + list(hj)).astype(np.float64)
    return mal_f, mal_s, mal_h, hmax, peor, pos, q, ejm
if __name__ == '__main__':
    x = prueba(int(sys.argv[1]), int(sys.argv[2])); print('arboles', sys.argv[2], '| formula falla', x[0], '| sinergias', x[1], '| techo de altura roto', x[2], 'maximo altura/techo', round(x[3], 3), '| voraz peor que el optimo', x[4], 'de', x[5], 'peor cociente', round(x[6], 3)); print('[c r d voraz optimo, padres, casillas, filas]', x[7].astype(int).tolist())
