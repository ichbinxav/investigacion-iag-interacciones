"""Reune los cuatro tramos de 2Wiki de LXII y LXIII: parejas frente a mezcla. Uso: python -I -B parejas_reunidas.py ZIP_DE_4_PARTES"""
import sys, io, zipfile, numpy as np, pandas as pd
from scipy.stats import binomtest
P = zipfile.ZipFile(zipfile.ZipFile(sys.argv[1]).open('Interacciones_Auditoria_Parte_03.zip'))
S = zipfile.ZipFile(io.BytesIO(P.read('originales/Interacciones_LXIII_Recuperacion_Auditada.zip')))
H = zipfile.ZipFile(io.BytesIO(S.read('Historico/Interacciones_LXII.zip')))
T = {'LXII test': H.open('LXII/test.csv'), 'LXII frontier': H.open('LXII/frontier.csv'), 'LXII aps': H.open('LXII/aps.csv'), 'LXIII': S.open('LXIII/budget_results.csv')}
R = []
for n, f in T.items():
    d = pd.read_csv(f); a, b, c = [d[d.method == m].set_index('i')[['tokens', 'hit']] for m in ['pair', 'mix', 'full']]
    b, c = b.loc[a.index], c.loc[a.index]; R.append(pd.DataFrame(dict(ph=a.hit, mh=b.hit, pt=a.tokens, mt=b.tokens, ft=c.tokens, tramo=n)))
def di(x, n):
    g, l = int((x.ph > x.mh).sum()), int((x.ph < x.mh).sum())
    print(f'{n:14s} n={len(x)} filas {x.index.min()}-{x.index.max()} parejas {x.ph.sum()} mezcla {x.mh.sum()} gana/pierde {g}/{l} p={binomtest(g, g+l).pvalue if g+l else 1:.3f} ahorro {1-x.pt.sum()/x.ft.sum():.2%} y {1-x.mt.sum()/x.ft.sum():.2%}')
for x in R: di(x, x.tramo.iloc[0])
D = pd.concat(R); print('filas repetidas entre tramos', D.index.duplicated().sum()); di(D, 'reunido')
d = (D.pt-D.mt).to_numpy(); r = np.random.default_rng(20); q = [d[r.integers(0, len(d), len(d))].sum()/D.mt.sum() for _ in range(1000)]
print('tokens parejas contra mezcla: %.2f%% [%.2f, %.2f]' % (100*d.sum()/D.mt.sum(), *100*np.quantile(q, [.025, .975])))
