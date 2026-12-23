"""Problema 02. Vidas de 30 universos con ruido: 8 tipos x 8 leyes, respuestas 0/1 que mienten el 5% de las veces.
Mide observaciones hasta parar y fallos. Uso: 02_vidas.py [vidas=12] [primera semilla=100] (0-4 se usaron para disenar)"""
import sys, time, numpy as np
K, B, RU, FIN, V = 8, 8, .05, .99, 30; L = K * B; tipo = np.repeat(np.arange(K), B); vidas = int(sys.argv[1]) if len(sys.argv) > 1 else 12; ini = int(sys.argv[2]) if len(sys.argv) > 2 else 100
def mundo(c, r):
    "filas = leyes, columnas = preguntas"
    if c == 'llaves': return np.eye(L)                                    # cada pregunta solo prueba UNA ley
    if c == 'comunes': return np.hstack([(np.arange(L)[:, None] >> np.arange(3) & 1), np.eye(K)[tipo]])   # 3 preguntas valen para todos los tipos; el tipo es una llave
    return (r.random((L, 40)) < .5).astype(float)                         # preguntas al azar: cada una informa de todo
def h2(p): p = np.clip(p, 1e-12, 1 - 1e-12); return -p * np.log(p) - (1 - p) * np.log(1 - p)
def norma(l): p = np.exp(l - l.max()); return p / p.sum()
def vive(M, ley, r, modo, cont, tope=4000):
    """devuelve (observaciones, acierto). solo: nada. oraculo: sabe el tipo. creida: frecuencias de tipo, para cuando ELLA se convence.
    bayes: pregunta con las frecuencias, para con a priori plano. precinto: resuelve dentro del tipo favorito y luego solo refuta. sello: pregunta como bayes y, en cuanto tiene favorita, duelo de esa ley contra todas."""
    lik1 = np.log(np.where(M > 0, 1 - RU, RU)); lik0 = np.log(np.where(M > 0, RU, 1 - RU)); P1 = np.exp(lik1); f = (cont + .1) / (cont + .1).sum(); pr = np.log(f[tipo] / B)
    if modo == 'oraculo': pr = np.where(tipo == tipo[ley], 0., -1e9)
    if modo == 'solo': pr = np.zeros(L)
    e = np.zeros(L); A = tipo == f.argmax()
    for n in range(tope):
        w = norma(e + pr); plano = norma(e); para = w if modo in ('oraculo', 'creida', 'solo') else plano
        if para.max() > FIN: return n, para.argmax() == ley
        if modo == 'precinto':
            d = np.where(A, e, -1e9); a = norma(d)
            if plano[A].sum() < .02 / K or cont.sum() == 0: x = plano      # la memoria ha quedado refutada: a solas
            elif a.max() < .9: x = a                                      # dentro del precinto
            else:                                                         # sello: el favorito contra todos los demas, mitad y mitad
                x = plano.copy(); j = a.argmax(); x[j] = 0; x = x / x.sum() * .5; x[j] = .5
        elif modo == 'sello' and w.max() > .9: x = plano.copy(); j = w.argmax(); x[j] = 0; x = x / x.sum() * .5; x[j] = .5   # pregunta con la memoria; en cuanto tiene favorita, duelo
        else: x = w
        m = x @ P1; i = int((h2(m) + 1e-7 * r.random(len(m))).argmax()); o = r.random() < P1[ley, i]; e = e + (lik1 if o else lik0)[:, i]
    return tope, False
t = time.time(); modos = ['solo', 'oraculo', 'creida', 'bayes', 'precinto', 'sello']
print('mundo     memoria        ' + ''.join(f'{m:>18s}' for m in modos) + '    (observaciones por universo desde el 2o / % fallos)')
for c in ('llaves', 'comunes', 'azar'):
    for reg, pf in (('mismo tipo', 1.), ('80% mismo', .8), ('tipo al azar', 0.), ('cambia al 16', -1.)):
        N = {m: [] for m in modos}
        for v in range(ini, ini + vidas):
            r = np.random.default_rng([2, v]); M = mundo(c, r); g = r.integers(K); g2 = (g + 1 + r.integers(K - 1)) % K; leyes = []
            for u in range(V):
                fijo = g if pf >= 0 or u < 16 else g2; leyes.append(r.integers(B) + B * (fijo if pf < 0 or r.random() < pf else r.integers(K)))
            for m in modos:
                cont = np.zeros(K)
                for u, y in enumerate(leyes):
                    q = np.random.default_rng([3, v, u]); n, ok = vive(M, y, q, m, cont)
                    if m not in ('solo', 'oraculo'): cont = cont * .95; cont[tipo[y]] += 1       # al acabar el universo el tipo se sabe (hipotesis a favor de todas)
                    if u: N[m].append((n, not ok))
        print(f'{c:10s}{reg:14s}' + ''.join(f'{np.mean([a for a, _ in N[m]]):11.1f} /{100 * np.mean([b for _, b in N[m]]):4.1f}%' for m in modos), flush=True)
print(f'{time.time() - t:.0f} s')
