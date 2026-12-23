"""Criterios 4 (sin estructura) y 5 (se da cuenta de los cambios)."""
import sys, json, random, numpy as np, nucleo as N, banco as B
nom, parte = sys.argv[1:3]; ad = B.app(nom); D, E = B.reparto(nom, ad); r = B.RIESGO[nom]
def baraja(ad):                                    # misma aplicación, pero la señal ya no dice nada de la respuesta
    q = B.app(nom)
    if nom == 'votos':
        g = np.random.default_rng(5); q.v = [g.integers(0, 10, len(v)) for v in q.v]; q.gana = [np.flatnonzero(np.bincount(v, minlength=10) == np.bincount(v, minlength=10).max()) for v in q.v]
    else:
        pre = q.pre; memo = {}
        def nuevo(i):
            if i not in memo:
                o, b, t, h, cita, enq, *x = pre(i); g = random.Random(i); n = len(b); s = g.sample(range(n), n); b2 = [b[j] for j in s]; memo[i] = (sorted(range(n), key=lambda j: -b2[j]), b2, t, h, [[c[j] for j in g.sample(range(n), n)] for c in cita], [enq[j] for j in g.sample(range(n), n)], *x)
            return memo[i]
        q.pre = nuevo
    return q
if parte == 'azar':
    q = baraja(ad); p = N.aprende(q, D, r, semilla=0); R = B.raices(q, E); g, f, _ = N.mide(q, p, R); ref = N.mide(q, N.REFERENCIA, R)[0]; print(json.dumps(dict(prueba='sin estructura', app=nom, tipo=p.d['tipo'], coste_entre_referencia=g.sum() / ref.sum(), tasa=f.mean(), permitido=r), default=float))
else:
    p = N.Politica(**json.load(open(f'politica_{nom}.json'))); falsas = 0; det = []; danos = []; aud = []
    if nom == 'votos': acu = [np.bincount(v, minlength=10).max() / len(v) for v in ad.v]; mal, dif = ad, [i for i in E if acu[i] < .9]
    else: mal, dif = baraja(ad), E
    for s in range(40):
        g = random.Random(s); o = E[:]; g.shuffle(o); m = N.Ejecutor(ad, p, r, semilla=s); c = sum(m.caso(i)[1] for i in o); falsas += m.alarma; aud.append(c)
        m = N.Ejecutor(ad, p, r, semilla=1000 + s); [m.caso(i) for i in o[:len(o) // 2]]; ya = m.alarma; m.ad = mal; n = err = 0
        while not m.alarma and n < 5000: i = g.choice(dif); nodo, _ = m.caso(i); err += mal.fallo(nodo.e); n += 1
        if not ya: det.append(n); danos.append(err)
    base = N.mide(ad, p, B.raices(ad, E)); mg, mf, _ = N.mide(mal, p, B.raices(mal, dif))
    print(json.dumps(dict(prueba='cambio', app=nom, falsas_alarmas=falsas, de=40, casos_hasta_avisar=dict(mediana=np.median(det), p90=np.quantile(det, .9), max=max(det)), fallos_antes_de_avisar=dict(mediana=np.median(danos), max=max(danos)), tasa_tras_el_cambio=mf.mean(), tasa_normal=base[1].mean(), sobrecoste_auditoria=np.mean(aud) / base[0].sum() - 1), default=float))
