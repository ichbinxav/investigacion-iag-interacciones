"""Simulacion por casos (salta de auditoria en auditoria). Guarda cada resultado segun sale."""
import json, sys, time, numpy as np
V = np.array([1.5, 2, 3, 5, 10]); K = np.array([.1, .2, .4, .7]); t0 = time.time()
def corre(tipo, r, p0, q, nu, n, tope, g, A=None, baja=.05, alta=.05, umb=np.inf, m=2000):
    """Devuelve caso del primer aviso (inf si no llega a tope) y auditorias gastadas. tope en casos."""
    T = np.full(n, np.inf); aud = np.zeros(n); vivo = np.arange(n); t = np.zeros(n); a = np.full(n, baja)
    up, dn = (1+K*(1-r)/r, 1-K) if tipo == 'actual' else (V, (1-V*r)/(1-r)); R = np.ones((n, 4)) if tipo == 'actual' else np.zeros((n, 5))
    while len(vivo):
        s = g.geometric(a); t0_ = t; t = t+s; f = g.random(len(t)) < np.where(t > nu, q, p0)
        if tipo == 'sr': R = R+s[:, None]
        if tipo == 'vida': R = R+(m/(t0_+m)-m/(t+m))[:, None]            # masa previa de los casos t0_+1..t
        R = R*np.where(f[:, None], up, dn); M = R.mean(1); fin = t > tope; av = ~fin & (M >= (A if tipo == 'sr' else 20)); T[vivo[av]] = t[av]
        aud[vivo] += ~fin; a = np.where(M >= umb, alta, baja); k = ~(fin | av); vivo, t, R, a = vivo[k], t[k], R[k], a[k]
    return T, aud
def anota(**d): print(json.dumps(d, default=float), flush=True); open('simula.jsonl', 'a').write(json.dumps(d, default=float)+'\n')
if __name__ == '__main__':
    # Ajuste (semilla 1, riesgo igual a la promesa, gasto <= 5 %): hecho para r=0,01 y guardado en simula.jsonl; dio estas fracciones de A.
    # Para r=0,02 no se ajusto (se corto por tiempo): se reutilizan, y el gasto se mide en la fase "sin cambio".
    fase, r = sys.argv[1], float(sys.argv[2]); esc = {(r, 1e5): .1, (r, 2e6): .01}; g = np.random.default_rng([2, fase == 'cambio', int(100*r)])
    def mets(r):
        yield 'actual', dict(tipo='actual')
        yield 'vida', dict(tipo='vida')
        for A in (1e5, 2e6):
            yield f'SR A={A:.0e}', dict(tipo='sr', A=A); yield f'SR A={A:.0e} variable', dict(tipo='sr', A=A, baja=.025, alta=.5, umb=esc[r, A]*A)
    if fase == 'nulo':
        for nom, kw in mets(r):
            for p0 in (r, .41*r):
                T, aud = corre(r=r, p0=p0, q=p0, nu=0, n=500, tope=100000, g=g, **kw); anota(fase='sin cambio', r=r, metodo=nom, p0=p0, avisan_en_100000=np.isfinite(T).mean(), tasa_auditoria=aud.sum()/np.minimum(T, 100000).sum(), s=time.time()-t0)
    if fase == 'cambio':
        for nu in (2500, 50000):
            for q in ((2*r, 3*r, .0344) if r == .01 else (2*r, 3*r)):
                for nom, kw in mets(r):
                    T, aud = corre(r=r, p0=.41*r, q=q, nu=nu, n=400, tope=nu+100000, g=g, **kw); ok = T > nu; d = T[ok]-nu
                    anota(fase='cambio', r=r, nu=nu, q=q, metodo=nom, falsas=1-ok.mean(), mediana=np.median(d), p90=np.quantile(d, .9, method='higher'), media_recortada=np.minimum(d, 1e5).mean(), en_5000=(d <= 5000).mean(), nunca_en_100000=np.isinf(d).mean(), s=time.time()-t0)
    if fase == 'cero':                                                  # peor estado inicial (R=0) y comprobacion cruzada con detector.py
        for q in (2*r, 3*r):
            for nom, kw in mets(r):
                T, aud = corre(r=r, p0=r, q=q, nu=0, n=1000, tope=100000, g=g, **kw); anota(fase='cambio desde el inicio', r=r, q=q, metodo=nom, mediana=np.median(T), media_recortada=np.minimum(T, 1e5).mean(), auditorias=aud.mean(), nunca_en_100000=np.isinf(T).mean(), s=time.time()-t0)
        import random; from detector import Alarma; h = random.Random(7); L = []
        for _ in range(150):
            d = Alarma(r, 1e5, baja=.025, alta=.5, umbral=1e4); t = 0
            while True:
                t += 1
                if d.caso((h.random() < 3*r) if h.random() < d.tasa else None): break
            L.append(t)
        anota(fase='cruce detector.py', r=r, q=3*r, media=np.mean(L), error=np.std(L)/150**.5, mediana=np.median(L), s=time.time()-t0)
