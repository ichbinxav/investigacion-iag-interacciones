"""Auditoria 08. El tercer aviso del original (nucleo) y «avisa alguno de los tres», en las leyes no previstas. 40 semillas (el nucleo es lento).
Uso: nucleo_no_previstas.py ruido entrada trozo_del_nombre"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fuera_no_previstas import *
s, U0 = float(sys.argv[1]), float(sys.argv[2])
for nom, f in NUEVAS.items():
    if sys.argv[3] not in nom: continue
    R = []
    for sem in range(40):
        rng = np.random.default_rng([157, sem]); x, u = serie(nom, f, 300, U0, s, rng); X, y = ns['matriz'](x, u); n = len(y); m = bic_exhaustivo(X, y)[0]; J = [j for j in range(7) if (m >> j) & 1]
        Q0 = np.linalg.qr(X[:, J])[0]; r = y-Q0@(Q0.T@y); z = r-r.mean(); ac = np.array([z[k:]@z[:-k] for k in range(1, 11)])/(z@z); p1 = stats.chi2.sf(n*(n+2)*np.sum(ac**2/(n-np.arange(1, 11))), 10)
        a = [p1 < .05/3, pF(ns['extra'](x, u), Q0, r, n, len(J)) < .05/3, nucleo(x, u, X, y, J)]; p4 = pF(general(x, u, np.random.default_rng(8)), Q0, r, n, len(J)); R.append(a+[any(a), p4 < .05/3, any(a[:2]) or p4 < .05/3])
    print(f'ruido {s:g} entrada {U0:g} {nom:28s} de 40: memoria, diccionario, nucleo, ALGUNO DEL ORIGINAL, general | memoria+diccionario+general', np.sum(R, 0).tolist(), flush=True)
