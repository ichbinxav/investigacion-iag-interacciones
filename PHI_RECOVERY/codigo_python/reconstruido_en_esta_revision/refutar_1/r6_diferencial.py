"""La idea que PHI propone como posible patente (adquisicion diferencial certificada) solo tiene una prueba ejecutable en el ZIP:
reconstructed/bench.py, differential(). 1) la ejecuto tal cual; 2) la repito con 200 semillas y tres ordenes de pregunta."""
import sys, numpy as np, statistics as st
sys.dont_write_bytecode = True; g = {}; exec(open('/private/tmp/claude-501/s/366774785156/scratchpad/phi_zip/PHI_RESEARCH/reconstructed/bench.py').read(), g)
for n in ('circuits', 'differential', 'active', 'hidden'): print(n, g[n]())
def una(r, orden, K=64, N=128, B=10, iguales=0.):
    a = r.integers(0, 2, (K, N))
    if iguales: base = r.integers(0, 2, N); a = np.where(r.random((K, N)) < iguales, base, a)
    d = r.integers(-B, B+1, N); viv = np.arange(K); p = np.zeros(K, int); un = np.ones(N, bool); q = 0; verdad = a@d
    while True:
        j = viv[np.argmin(p[viv])]; dl = a[viv]-a[j]; viv = viv[p[viv]-p[j]-B*np.abs(dl[:, un]).sum(1) <= 0]
        if len(viv) == 1 or not un.any(): break
        A = a[viv]; dis = (A != A[0]).any(0) & un
        if not dis.any(): break                                   # las vivas empatan en todo lo que falta
        if orden == 'lista': k = int(np.flatnonzero(un)[0])
        elif orden == 'salta iguales': k = int(np.flatnonzero(dis)[0])
        else: m = A.mean(0); k = int(np.argmax(np.where(un, m*(1-m), -1)))
        p += a[:, k]*d[k]; un[k] = False; q += 1
    assert verdad[viv].min() == verdad.min(); return q
for ig in (0., .8, .95):
    print('estrategias iguales en', ig, {o: (st.mean(x := [una(np.random.default_rng(1000+s), o, iguales=ig) for s in range(150)]), min(x), max(x)) for o in ('lista', 'salta iguales', 'mayor desacuerdo')}, 'de 128')
