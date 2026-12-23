"""Rasgos por frase de las 3.205 preguntas. Uso: rasgos.py LXX salida.npz . Solo lee; reutiliza feats() de all_docs.py."""
import sys,os,json,gzip
import numpy as np,pandas as pd
O,sal=sys.argv[1:3];L=O+'/LXIX/';os.environ['IX_BASE']=O+'/LXVIII'
src=open(L+'all_docs.py').read().split('out=[]')[0].replace(',pyarrow.parquet as pq','').replace('Path(__file__)','Path(".")')
ns={};exec(src,ns);feats=ns['feats']
S=[json.loads(l) for l in gzip.open(O+'/IX_Lanzar/questions.jsonl.gz','rt')]
def prof(f,flt,orden):
 # cuantas reglas (de floja a estricta) conservan cada frase
 d=pd.read_csv(L+f);d=d[flt(d)&d.rule.isin(orden)];z={}
 for r in d.itertuples():
  for t in json.loads(r.plan):z[r.domain+':'+str(r.i),t[0],t[1]]=z.get((r.domain+':'+str(r.i),t[0],t[1]),0)+1
 return z
D=[prof('old_bridge.csv.gz',lambda d:d.rule>-9,[-1,0,1,2,3,5,8,10,15,20,25,30,50,100]),
 prof('new_plans.csv.gz',lambda d:(d.model=='dense')&(d.anchor==0),[-1,0,1,3,5,10,20,30,50,75,100]),
 prof('new_plans.csv.gz',lambda d:(d.model=='hybrid')&(d.anchor==0),[-1,0,1,3,5,10,20,30,50,75,100]),
 prof('alldoc_plans.csv.gz',lambda d:d.rule>-9,[0,1,3,5,10,20,30,50,75,100])]
X=[];Y=[];q=[];J=[];K=[]
for n,s in enumerate(S):
 x,ix=feats(dict(question=s['question'],context=dict(title=s['titles'],sentences=s['sentences'])))
 g=set(zip(s['support']['title'],s['support']['sent_id']))
 e=np.array([[z.get((s['id'],j,l),0) for z in D] for j,l in ix],dtype='f')
 X.append(np.c_[x,e,np.full(len(ix),s['domain']=='hot')]);Y+=[(s['titles'][j],l) in g for j,l in ix];q+=[n]*len(ix);J+=[j for j,l in ix];K+=[l for j,l in ix]
np.savez_compressed(sal,X=np.vstack(X).astype('f'),Y=np.array(Y),q=np.array(q),J=np.array(J),K=np.array(K));print(np.vstack(X).shape,sum(Y))
