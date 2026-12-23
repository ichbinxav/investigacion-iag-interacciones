import json, itertools, random, time
import numpy as np
L, H = 20.5, 21.5
# °C/h: calor, ganancia máxima; tau h; temperatura del entorno [lo,hi]
ED = {'lento': dict(q=3., g=1.5, tau=30., a=(-5., 20.)), 'rapido': dict(q=12., g=8., tau=2., a=(12., 20.))}
sale = {}
def guarda(k, v): sale[k] = v; json.dump(sale, open('resultados.json', 'w'), indent=1, ensure_ascii=False); print(k, v, flush=True)

# ---------- Prueba 0: minimalidad por fuerza bruta (enteros exactos) ----------
def fuerza(rng):
    n = rng.randint(4, 10); lo, hi = rng.choice([(-1, 1), (-1, 2), (-2, 1), (0, 1)]); q = rng.randint(1, 3); l, h = 0, rng.randint(2, 6)
    x = [rng.randint(l, h)]; u = [rng.randint(0, 1)]
    dec = lambda x, u: 1 if x < l else 0 if x > h else u
    u0 = u[0]; u[0] = dec(x[0], u0)
    for k in range(1, n): x.append(x[-1] + (q if u[-1] else -1) + rng.randint(lo, hi)); u.append(dec(x[-1], u[-1]))
    def dudoso(a, b, up): return len({dec(v, up) for v in range(a, b + 1)}) > 1
    def valido(S):
        a = b = None
        for k in range(n):
            if k in S: a = b = x[k]
            elif a is None: return False
            else:
                d = q if u[k-1] else -1; a, b = a + d + lo, b + d + hi
                if dudoso(a, b, u[k-1]): return False
        return True
    S = [0]; a = b = x[0]
    for k in range(1, n):
        d = q if u[k-1] else -1; a, b = a + d + lo, b + d + hi
        if dudoso(a, b, u[k-1]): S.append(k); a = b = x[k]
    m = next(r for r in range(1, n + 1) if any(valido(set(c)) for c in itertools.combinations(range(n), r)))
    return len(S), m, valido(set(S)), n
def ruido():
    """Contraejemplo: x=0 siempre, 0<=w<=1, umbral 10, error <=5. Devuelve lecturas del voraz y del calendario {0,5}."""
    e = lambda k: 0 if k == 0 else -5 if k == 5 else 5
    b = 5; v = 1
    for k in range(1, 16):
        b += 1
        if b > 10: v += 1; b = min(b, e(k) + 5)
    b = 5; ok = True
    for k in range(1, 16):
        b += 1
        if k == 5: b = min(b, e(k) + 5)
        ok &= b <= 10
    return dict(voraz=v, alternativa=2, alternativa_valida=ok)

# ---------- Simulación ----------
def mundo(ed, zonas, dias, sem, ventana=False):
    r = np.random.default_rng(sem); p = ED[ed]; n = dias * 1440; t = np.arange(n) / 60
    out = []
    for z in range(zonas):
        a0, a1 = p['a']; m = r.uniform(a0 + 3, a1 - 3)
        amb = np.clip(m + 3 * np.sin(2 * np.pi * (t - 9) / 24) + np.cumsum(r.normal(0, .02, n)), a0, a1)
        ocup = np.zeros(n); k = 0
        while k < n:
            d = int(r.exponential(90)) + 5; h = (k / 60) % 24
            ocup[k:k+d] = r.uniform(0, 1) if 8 < h < 20 else r.uniform(0, .15); k += d
        sol = r.uniform(0, .5) * np.clip(np.sin(2 * np.pi * (t - 8) / 24), 0, 1)
        g = p['g'] * np.clip(ocup * .7 + sol + r.normal(0, .03, n), 0, 1)
        if ventana:
            k = r.integers(600, n - 200); g[k:k+45] -= 4 * p['g']
        out.append((amb.tolist(), g.tolist(), float(r.uniform(L, H))))
    return out
def paso(p, x, u, a, g): return x + ((p['q'] if u else 0.) + g - (x - a) / p['tau']) / 60
def corre(ed, caso, espera, delta, cert=False):
    """espera(x,u) -> minutos hasta la próxima lectura; con cert=True se usan las cotas físicas."""
    p = ED[ed]; A, G, x = caso; u = 1; n = len(A); lect = cambios = aviso = 0; prox = 0; falla = set(); calor = 0; lo = hi = None; traza = 0.
    for k in range(n):
        if cert:
            if k == 0: leer = True
            else:
                lo = paso(p, lo, u, p['a'][0], 0.); hi = paso(p, hi, u, p['a'][1], p['g'])
                leer = hi > H + delta if u else lo < L - delta
        else: leer = k >= prox
        if leer:
            lect += 1
            if cert:
                if k and not (lo - 1e-9 <= x <= hi + 1e-9): aviso += 1
                lo = hi = x
            v = 1 if x < L else 0 if x > H else u
            cambios += v != u; u = v
            if not cert: prox = k + max(1, int(espera(x, u)))
        if (u and x > H + delta) or (not u and x < L - delta): falla.add(k // 1440)
        calor += u; traza += x; x = paso(p, x, u, A[k], G[k])
    d = n / 1440
    return lect / d, len(falla) / d, calor * p['q'] / 60 / d, cambios / d, aviso, traza / n
def media(ed, W, f, delta, cert=False):
    r = np.array([corre(ed, c, f, delta, cert) for c in W]); m = r.mean(0)
    return dict(lect_dia=round(m[0], 1), fallo_zona_dia=round(m[1], 4), calor_grados_dia=round(m[2], 2), cambios_dia=round(m[3], 1), zonas_con_aviso=int((r[:, 4] > 0).sum()), T_media=round(m[5], 3)), r
def rapida(ed, W, delta, v): return lambda x, u: max(1, (H + delta - x) / v[0] if u else (x - L + delta) / v[1])

if __name__ == '__main__':
    t0 = time.time(); rng = random.Random(0)
    R = [fuerza(rng) for _ in range(1500)]
    guarda('0_fuerza_bruta', dict(casos=len(R), iguales=sum(a == b and v for a, b, v, _ in R), con_ahorro=sum(a < n for a, _, _, n in R))); guarda('0_ruido', ruido())
    for ed in ED:
        aj, ex = mundo(ed, 30, 2, 1), mundo(ed, 60, 3, 2); p = ED[ed]
        for delta in (.5, 0.):
            T = 1
            for c in (2, 3, 4, 5, 6, 8, 10, 12, 15, 20, 25, 30, 40, 60):
                if media(ed, aj, lambda x, u: c, delta)[0]['fallo_zona_dia'] > .01: break
                T = c
            # velocidades máximas físicas en °C/min por modo, y factor aprendido
            vm = ((p['q'] + p['g'] - (H - p['a'][1]) / p['tau']) / 60, (H - p['a'][0]) / p['tau'] / 60); B = 1.
            for b in (.9, .8, .7, .6, .5, .4, .3, .2):
                if media(ed, aj, rapida(ed, aj, delta, (vm[0] * b, vm[1] * b)), delta)[0]['fallo_zona_dia'] > .01: break
                B = b
            res = {'periodo': T, 'factor': B}
            for nom, f, ce in (('cada_minuto', lambda x, u: 1, False), ('fijo_ajustado', lambda x, u: T, False), ('velocidad_aprendida', rapida(ed, ex, delta, (vm[0] * B, vm[1] * B)), False), ('certificado', None, True)):
                res[nom], r = media(ed, ex, f, delta, ce)
                if nom == 'fijo_ajustado': base = r[:, 0]
                if nom == 'certificado':
                    q = r[:, 0] / base; bs = [q[np.random.default_rng(s).integers(0, 60, 60)].mean() for s in range(500)]
                    res['cociente_cert_fijo'] = [round(float(v), 3) for v in (q.mean(), *np.quantile(bs, [.025, .975]), q.max())]
            guarda(f'{ed}_delta{delta}', res)
        guarda(f'{ed}_ventana', media(ed, mundo(ed, 60, 3, 3, True), None, .5, True)[0])
    guarda('segundos', round(time.time() - t0, 1))
