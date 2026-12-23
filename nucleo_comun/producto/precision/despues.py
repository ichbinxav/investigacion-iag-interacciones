# Decidido DESPUÉS de ver los resultados: cascada para dígitos (faltaba ese rival) y comprobación de que los avisos numéricos no afectan.
import numpy as np, json, warnings
warnings.filterwarnings('ignore')
from sklearn.datasets import load_digits
from sklearn.linear_model import LogisticRegression
rng=np.random.default_rng(0);rng.permutation(569)
# mismo orden de sorteo que prueba.py: hay que consumir los dos sintéticos
rng.integers(0,256,(600,32));rng.integers(0,256,(600,32))
X,y=load_digits(return_X_y=True);Z=np.minimum(X,15).astype(np.int64);P=rng.permutation(len(X));k=len(X)//3
m=LogisticRegression(max_iter=3000).fit(Z[P[:k]],y[P[:k]]);W=np.rint(m.coef_*1000).astype(np.int64);c=np.rint(m.intercept_*1000).astype(np.int64)
def f(X,D):
    s=4-D;w=(1<<s)-1;S=2*(((X>>s)<<s)@W.T+c)+w*W.sum(1)   # enteros: sin coma flotante
    o=np.sort(S,1);return S.argmax(1),o[:,-1]-o[:,-2]
T,E=Z[P[k:2*k]],Z[P[2*k:]];rT,rE=f(T,4)[0],f(E,4)[0];best=None
for D in range(5):
    q,g=f(T,D);w=q!=rT;tau=g[w].max() if w.any() else -1;co=D+(4-D)*(g<=tau).mean()
    if best is None or co<best[0]:best=(co,D,tau)
_,D,tau=best;q,g=f(E,D);rep=g<=tau
r=dict(finito=bool(np.isfinite(m.coef_).all()),acierto=float((rE==y[P[2*k:]]).mean()),fijo_fallos=[int((f(E,d)[0]!=rE).sum()) for d in range(5)],cascada_planos=float(D+(4-D)*rep.mean()),D=D,tau=int(tau),cascada_mal=int(((q!=rE)&~rep).sum()),examen=len(E))
print(r);json.dump(r,open('despues.json','w'),default=float)
print(json.load(open('resultados.json'))['acierto_cancer'])
