"""CPU por pregunta del selector E y de BM25, en este Mac.
La función features() se copia literalmente de learn.py (LXIX), sin importar el resto del archivo.
Los pesos originales del selector no están guardados: se usan clasificadores del mismo tipo y tamaño, ajustados con 600
preguntas de este banco SOLO para cronometrar; su calidad no se usa. E necesita además el filtro previo de documentos
(LXII), cuya CPU no se puede repetir: se toma la archivada (51,93 s en 2.000 preguntas; mediana 17,8 ms)."""
import os,sys,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from comun import *
from sklearn.ensemble import HistGradientBoostingClassifier as G
from sklearn.feature_extraction.text import HashingVectorizer,ENGLISH_STOP_WORDS
from sklearn.linear_model import LogisticRegression
from scipy.special import expit
src=open(W+'work/audit_interacciones/Leonardo_Extra_LXIX/learn.py').read()
a=src.index('def ws(s)');b=src.index('def encode(');c=src.index('def features(');d=src.index('\nout=[]')
exec(src[a:b]+src[c:d])   # solo definiciones de funciones, revisadas
rows=load();fit=rows[-600:];test=rows[:400]
def doc(s): return dict(question=s['question'],context=dict(title=s['titles'],sentences=s['sentences']))
def ids(s): return sorted({j for j,k in s['plans']['prior']})
X=[];T=[];Y=[]
for s in fit:
    x,t,ix=features(doc(s),ids(s));g=set(zip(s['support']['title'],s['support']['sent_id']))
    X.append(x);T+=t;Y+=[(s['titles'][j],l) in g for j,l in ix]
clf=G(max_iter=200,max_leaf_nodes=15,min_samples_leaf=20,learning_rate=.07,early_stopping=False,random_state=6901).fit(np.vstack(X),Y)
v=HashingVectorizer(n_features=2**17,alternate_sign=False,token_pattern=r'(?u)\b\w+\b',dtype=np.float32)
reg=LogisticRegression(C=1.,max_iter=200,solver='liblinear',random_state=6901).fit(v.transform(T),Y)
def bm25(s,k=2,k1=1.5,b_=.75):
    D=[ws(t+' '+' '.join(b)) for t,b in zip(s['titles'],s['sentences'])];q=set(ws(s['question']));N=len(D);av=sum(map(len,D))/N
    C=[Counter(x) for x in D];df={u:sum(u in c for c in C) for u in q}
    sc=[sum(math.log(1+(N-df[u]+.5)/(df[u]+.5))*c[u]*(k1+1)/(c[u]+k1*(1-b_+b_*len(x)/av)) for u in q if u in c) for c,x in zip(C,D)]
    return sorted(range(N),key=lambda i:-sc[i])[:k]
out=[]
for n,s in enumerate(test):
    t=time.process_time();x,tt,ix=features(doc(s),ids(s));t1=time.process_time()
    p=expit(.8*clf.decision_function(x)+.2*reg.decision_function(v.transform(tt)));t2=time.process_time();bm25(s);t3=time.process_time()
    if n>=10: out.append(dict(id=s['id'],feat=t1-t,modelo=t2-t1,E=t2-t,bm25=t3-t2,frases=len(ix),chars=len(render(s,'full'))))
import json
q=lambda k:[r[k]*1000 for r in out]
r={k:dict(media_ms=float(np.mean(q(k))),mediana_ms=float(np.median(q(k))),p95_ms=float(np.percentile(q(k),95))) for k in('feat','modelo','E','bm25')}
r['n']=len(out);r['LXII_archivado_media_ms']=51.93/2000*1000
json.dump(dict(resumen=r,filas=out),open(RES+'cpu_selector.json','w'),indent=0);print(json.dumps(r,indent=1))
