import json, numpy as np
from sklearn.datasets import load_digits
from sklearn.svm import SVC
D = load_digits(); p = np.random.default_rng(0).permutation(1797); a, b = p[:1000], p[1000:]; X, y = D.data / 16, D.target; out = []
for C, g in [(1, .1), (10, .1), (10, .03), (100, .01)]:
    f = lambda i: SVC(C=C, gamma=g, tol=1e-6).fit(X[i], y[i])
    m = f(a); S = a[np.sort(m.support_)]; q = m.predict(X[b]); s = f(S); r = [np.mean(f(np.random.default_rng(k).choice(a, len(S), False)).predict(X[b]) != q) for k in range(5)]
    out.append(dict(C=C, gamma=g, fraccion_soporte=len(S) / 1000, distintas_soporte=int((s.predict(X[b]) != q).sum()), dif_max_decision=float(np.abs(s.decision_function(X[b]) - m.decision_function(X[b])).max()), distintas_azar=float(np.mean(r)), aciertos=float((q == y[b]).mean())))
json.dump(out, open('res_c.json', 'w'), indent=1); print(json.dumps(out))
