"""31: separa el reinicio de la eleccion. La regla de PHI (h=1), el azar y h=3 reinician justo cuando reinicia el plan."""
import sys, os, random, statistics as st
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '31_aperturas.py')).read(); G = {}
exec(src[:src.rindex("{'exhaustivo'")], G)
viejo = "rein = edad >= largo"; assert viejo in src
src2 = src[:src.rindex("{'exhaustivo'")].replace(viejo, "rein = mejor(L, z, V) is None"); G2 = {}; exec(src2, G2)
r = random.Random(3)
for n in (4, 12):
    for cierto in (True, False):
        R = {}
        for s in range(40):
            while True:
                W = G['azar'](r, n, 3, 2); L = [W] if cierto else []
                for _ in range(300):
                    if len(L) == 5: break
                    X = G['muta'](r, W, 2)
                    if all(G['plan'](X, Y, 0, 0) for Y in L + [W]): L.append(X)
                if len(L) == 5: break
            for k in ('azar', 'phi', 'h3'):
                R.setdefault(k + ' reinicio 12', []).append(G['corre'](L, W, k, random.Random(s), 2000)); R.setdefault(k + ' reinicio del plan', []).append(G2['corre'](L, W, k, random.Random(s), 2000))
            R.setdefault('plan', []).append(G['corre'](L, W, 'plan', random.Random(s), 2000))
        print(n, cierto, {k: round(st.mean(v), 1) for k, v in R.items()}, flush=True)
