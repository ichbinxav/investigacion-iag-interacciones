from modelos import *
import modelos as M1
_clas=M1.clas
class Media:
    def __init__(s,ts): s.ts=ts
    def fit(s,X,y): s.m=[_clas(t,k).fit(X,y) for k,t in enumerate(s.ts)]; return s
    def predict_proba(s,X): p=np.mean([m.predict_proba(X)[:,1] for m in s.m],0); return np.column_stack([1-p,p])
M1.clas=lambda tipo,s=0: Media(tipo.split('+')) if '+' in tipo else _clas(tipo,s)
class ParadaL(Parada):
    """Mira hacia delante: elige el punto con menor coste + lam*riesgo (los costes se conocen de antemano)"""
    T=np.exp(np.linspace(np.log(300),np.log(3e5),60))[::-1]
    def curva(s,Q,T):
        C=np.zeros((len(T),len(Q)));F=np.zeros((len(T),len(Q)))
        for r,(q,p) in enumerate(zip(Q,s.punt(Q))):
            c=s.costes(q); y=np.append(s.y(q),0); p=np.append(np.minimum.accumulate(p),0); k=(c[None]+T[:,None]*p[None]).argmin(1); C[:,r]=c[k]; F[:,r]=y[k]
        return C,F
def fijo(Q):                                       # tamaños fijos del selector
    C=np.array([q['c'][1:] for q in Q]).T; F=np.array([[not q['ev']<=u for u in q['U'][1:]] for q in Q]).T; return C,F
