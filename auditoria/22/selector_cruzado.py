"""Selector de frases con ajuste cruzado (criterio en CRITERIO.txt). Ordenes cortas, una por pliegue:
 selector_cruzado.py ajusta rasgos.npz LXX carpeta semilla pliegue   (modelo)
 selector_cruzado.py corta  rasgos.npz LXX carpeta semilla pliegue   (corte por coste, sin etiquetas, y examen)
 selector_cruzado.py resume rasgos.npz LXX carpeta semilla           (tabla y contraste)"""
import sys,os,json,gzip
import numpy as np,pandas as pd
from scipy.stats import binomtest
from sklearn.model_selection import StratifiedKFold
modo,ras,O,carp,sem=sys.argv[1:6];sem=int(sem)
Z=np.load(ras);q=Z['q'];N=3205;ini=np.searchsorted(q,np.arange(N+1))
S=[json.loads(l) for l in gzip.open(O+'/IX_Lanzar/questions.jsonl.gz','rt')]
pl=np.zeros(N,int)
for k,(_,t) in enumerate(StratifiedKFold(5,shuffle=True,random_state=sem).split(np.zeros(N),[s['domain'] for s in S])):pl[t]=k
if modo=='ajusta':
 from sklearn.ensemble import HistGradientBoostingClassifier as G
 k=int(sys.argv[6]);X=Z['X'];tr=(pl[q]!=k)&(pl[q]!=(k+1)%5)
 m=G(max_iter=150,max_leaf_nodes=15,min_samples_leaf=40,learning_rate=.06,l2_regularization=1.,early_stopping=False,random_state=sem).fit(X[tr],Z['Y'][tr])
 p=np.zeros(len(q));u=~tr;p[u]=m.predict_proba(X[u])[:,1];np.save(f'{carp}/p{sem}_{k}.npy',p.astype('f'));print('ok',sem,k);sys.exit()
if modo=='corta':
 from tokenizers import Tokenizer
 tok=Tokenizer.from_file(O+'/LXVIII/q63tok');J,K=Z['J'],Z['K']
 def texto(s,ix):
  t,b=s['titles'],s['sentences'];ix=sorted(ix)
  return 'Answer the question with a short answer.\nQuestion: '+s['question']+'\nContext: '+'\n'.join(t[j]+'\n'+''.join(b[j][l] for a,l in ix if a==j) for j in sorted({a for a,l in ix}))+'\nAnswer:'
 coste=lambda s,ix:len(tok.encode(texto(s,ix)).ids)
 r=pd.read_csv(O+'/LXIX/oracle.csv').query("method=='B'").set_index('id');full=r.loc[[s['id'] for s in S]].full.to_numpy();assert full.sum()==3713627
 # coste aproximado aditivo, solo para fijar el corte en el pliegue de corte
 ts=[]
 for s in S:
  for b in s['sentences']:ts+=b
 ts=np.array([len(e.ids) for e in tok.encode_batch(ts)])
 assert len(ts)==len(q)
 def plan(n,p,c):
  a,b=ini[n],ini[n+1];v=p[a:b]>=c
  if not v.any():v[np.argmax(p[a:b])]=True
  if len(S[n]['titles'])!=len(set(S[n]['titles'])):v[:]=True
  return [(int(J[a+i]),int(K[a+i])) for i in np.flatnonzero(v)]
 tt=[len(e.ids) for e in tok.encode_batch([t+'\n' for s in S for t in s['titles']])];it=np.r_[0,np.cumsum([len(s['titles']) for s in S])];tq=[len(e.ids)+14 for e in tok.encode_batch([s['question'] for s in S])]
 doc=np.concatenate([it[n]+J[ini[n]:ini[n+1]] for n in range(N)]);tt=np.array(tt)
 tq=np.array(tq)
 def adis(cal,sc,p,c): # suma aditiva; sc = frases de esas preguntas
  v=sc[p[sc]>=c];return tq[cal].sum()+ts[v].sum()+tt[np.unique(doc[v])].sum()
 obj=[.60,.62,.65,.68];filas=[]
 for k in [int(sys.argv[6])]:
  p=np.load(f'{carp}/p{sem}_{k}.npy');cal=np.flatnonzero(pl==(k+1)%5);te=np.flatnonzero(pl==k);sc=np.flatnonzero(pl[q]==(k+1)%5)
  for ob in obj:
   # corte por biseccion con coste aditivo, corregido con la razon exacto/aditivo del pliegue de corte (sin etiquetas)
   razon=1.
   for vuelta in range(2):
    lo,hi=1e-6,1.
    for _ in range(18):
     c=float(np.sqrt(lo*hi))
     if razon*adis(cal,sc,p,c)<=(1-ob)*full[cal].sum():hi=c
     else:lo=c
    razon=sum(coste(S[n],plan(n,p,hi)) for n in cal)/adis(cal,sc,p,hi)
   for n in te:
    z=plan(n,p,hi);g=set(zip(S[n]['support']['title'],S[n]['support']['sent_id']))
    filas.append((S[n]['id'],k,ob,hi,coste(S[n],z),int(g<={(S[n]['titles'][j],l) for j,l in z}),full[n]))
 pd.DataFrame(filas,columns='id pliegue objetivo corte coste acierto completo'.split()).to_csv(f'{carp}/c{sem}_{k}.csv',index=False);print('ok corte',sem,k);sys.exit()
d=pd.concat(pd.read_csv(f'{carp}/c{sem}_{k}.csv') for k in range(5));full=d[d.objetivo==.6].completo
ids=[s['id'] for s in S]
r=pd.read_csv(O+'/LXIX/rescue_crossfit.csv.gz');e=pd.read_csv(O+'/LXIX/ensemble_cf.csv.gz',usecols=['id','target','hit','cost'])
ref={'L':r[np.isclose(r.target,.6)].set_index('id').loc[ids],'G':e[np.isclose(e.target,.6)].set_index('id').loc[ids]}
for ob,x in d.groupby('objetivo'):
 x=x.set_index('id').loc[ids];h=x.acierto.to_numpy();print(f'semilla {sem} objetivo {ob}: ahorro {1-x.coste.sum()/full.sum():.4f} evidencia {h.sum()}',end='')
 for n,v in ref.items():
  y=v.hit.to_numpy();g=int((h>y).sum());l=int((h<y).sum());print(f' | vs {n} ({y.sum()}) +{g}/-{l} p={binomtest(g,g+l).pvalue if g+l else 1:.4f}',end='')
 print()
