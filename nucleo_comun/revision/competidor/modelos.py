from comun import *
import pickle, warnings; warnings.filterwarnings('ignore')
from sklearn.ensemble import HistGradientBoostingClassifier as HGB, ExtraTreesClassifier as ET
from sklearn.linear_model import LogisticRegression as LR
from sklearn.pipeline import make_pipeline; from sklearn.preprocessing import StandardScaler
def lee(n): return pickle.load(open(os.path.join(AQUI,f'rasgos_{n}.pkl'),'rb'))
def clas(tipo,s=0):
    if tipo=='log': return make_pipeline(StandardScaler(),LR(C=.3,max_iter=2000))
    if tipo=='hgb': return HGB(max_iter=120,learning_rate=.05,max_leaf_nodes=8,min_samples_leaf=20,l2_regularization=5,random_state=s)
    return ET(300,min_samples_leaf=5,max_features=.5,random_state=s,n_jobs=1)
NOWIKI=[j for j in range(24) if j!=12]; SINPLAN=[j for j in range(12)]+[23]; NOLINK=[2,1,3,8,9]+list(range(13,24))
# --- parada por tamaño (selector) y por paso (documentos)
class Parada:
    """riesgo de parar en cada punto de una cadena fija; decide el primer punto con riesgo<=t (modo umbral)"""
    def __init__(s,app,tipo): s.app,s.tipo=app,tipo
    def X(s,q): return q['RS'][1:6] if s.app=='selector' else q['pasos'][1:]
    def y(s,q):
        if s.app=='selector': return np.array([not q['ev']<=u for u in q['U'][1:6]],int)
        return np.array([not q['hace']<=set(q['orden'][:k]) for k in range(1,len(q['orden']))],int)
    def costes(s,q): return q['c'][1:] if s.app=='selector' else np.cumsum(q['tok'][q['orden']])
    def fit(s,Q): s.m=clas(s.tipo).fit(np.vstack([s.X(q) for q in Q]),np.concatenate([s.y(q) for q in Q])); return s
    def punt(s,Q):
        n=[len(s.X(q)) for q in Q]; p=s.m.predict_proba(np.vstack([s.X(q) for q in Q]))[:,1]; return np.split(p,np.cumsum(n)[:-1])
    def curva(s,Q,T):
        C=np.zeros((len(T),len(Q)));F=np.zeros((len(T),len(Q)))
        for r,(q,p) in enumerate(zip(Q,s.punt(Q))):
            c=s.costes(q); y=np.append(s.y(q),0); k=np.array([np.argmax(np.append(p<=t,True)) for t in T]); C[:,r]=c[k]; F[:,r]=y[k]
        return C,F
    T=np.exp(np.linspace(np.log(1e-4),np.log(.6),60))
# --- selección por unidad (frase o documento): incluye las que tengan probabilidad/coste alto
class Unidad:
    def __init__(s,app,tipo,cols=None): s.app,s.tipo,s.cols=app,tipo,cols
    def X(s,q): 
        if s.app=='selector': X=q['FS']; b=list(range(24,X.shape[1])); return X[:,(s.cols or NOWIKI)+b]
        return q['FD'][:,s.cols or NOWIKI]
    def y(s,q): return np.array([u in q['ev'] for u in q['ids']],int) if s.app=='selector' else np.array([j in q['hace'] for j in range(len(q['tok']))],int)
    def fit(s,Q): s.m=clas(s.tipo).fit(np.vstack([s.X(q) for q in Q]),np.concatenate([s.y(q) for q in Q])); return s
    def curva(s,Q,T):
        n=[len(s.X(q)) for q in Q]; P=np.split(s.m.predict_proba(np.vstack([s.X(q) for q in Q]))[:,1],np.cumsum(n)[:-1]); C=np.zeros((len(T),len(Q)));F=np.zeros((len(T),len(Q)))
        for r,(q,p) in enumerate(zip(Q,P)):
            y=s.y(q).astype(bool); w=q['ts'] if s.app=='selector' else q['tok']; d=np.array([j for j,_ in q['ids']]) if s.app=='selector' else None
            v=p/(w+3)*50                            # probabilidad por 50 tokens
            for a,t in enumerate(T):
                g=v>=t; C[a,r]=w[g].sum()+(q['tt'][np.unique(d[g])].sum() if d is not None else 0); F[a,r]=(y&~g).any()
        return C,F
    T=np.exp(np.linspace(np.log(1e-5),np.log(.5),60))
def frontera(C,F,obj):                             # coste más bajo con tasa <= obj (solo para comparar en desarrollo)
    f=F.mean(1); c=C.mean(1); return min(c[f<=obj],default=np.nan)
