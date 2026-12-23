import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import csv, json, itertools
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'resultados'
OUT.mkdir(exist_ok=True)
def read(fn):
    with open(ROOT/'datos'/fn,encoding='utf-8') as f: return list(csv.DictReader(f))
def write(fn,cols,rows):
    with open(OUT/fn,'w',encoding='utf-8',newline='') as f:
        w=csv.writer(f)
        w.writerow(cols)
        w.writerows(rows)

def groups_ma():
    groups={}
    for r in read('ma_medias.csv'):
        a,b=r['odor A'],r['odor B']
        x,y,z=[float(r[v]) for v in ['IA','IB','IAB']]
        if b<a: a,b,x,y=b,a,y,x
        groups.setdefault((a,b),[]).append((int(r['Repeat'] or 1),int(r['Trial']),x,y,z))
    pairs=sorted(groups)
    return pairs,[sorted(groups[p]) for p in pairs]

def complete(pairs):
    """Subconjuntos en los que están presentes todos los pares, sin imputación."""
    G={}
    for i,j in pairs:
        G.setdefault(i,set()).add(j)
        G.setdefault(j,set()).add(i)
    def visit(k,p):
        for j in sorted(p):
            k1=k+(j,)
            if len(k1)>=3: yield k1
            yield from visit(k1,{a for a in p if a>j and a in G[j]})
    idx={p:i for i,p in enumerate(pairs)}
    sets={}
    for a in visit((),set(G)): sets.setdefault(len(a),[]).append(a)
    edges={k:np.array([[idx[p] for p in itertools.combinations(s,2)] for s in ss])
           for k,ss in sorted(sets.items())}
    return sets,edges

import sys,hashlib,io,urllib.request
import numpy as np
import pandas as pd
import json
filename='data_in_brief_V2.xlsx'
def load():
    ref='dc19c60a475a5ab703bb52c7d72853245226dd6a'
    if '--descargar' in sys.argv:
        data=urllib.request.urlopen('https://raw.githubusercontent.com/pyrfume/pyrfume-data/main/ma_2021/'+filename,timeout=60).read()
    else:
        data=Path(sys.argv[1] if len(sys.argv)>1 else filename).read_bytes()
    if hashlib.sha1(('blob %s\0'%len(data)).encode()+data).hexdigest()!=ref:
        raise ValueError('El libro no coincide con la versión de referencia.')
    src=pd.read_excel(io.BytesIO(data),sheet_name=2)
    src.columns=src.columns.str.strip()
    return src.loc[src['Sub.']!=47].copy()
def stats(t):
    return [float(x) for x in np.percentile(t,[2.5,50,97.5])]
def prepare():
    raw=load()
    P,H=groups_ma()
    trial_to_pair=np.zeros((222,len(P)))
    reference=np.zeros((222,3))
    for k,g in enumerate(H):
        for _,id_,a,b,y in g:
            trial_to_pair[id_-1,k]=1/len(g)
            reference[id_-1]=[a,b,y]
    participants,idx=np.unique(raw['Sub.'],return_inverse=True)
    trials=raw['Trial'].to_numpy()-1
    s=len(participants)
    assert s==59
    x=np.zeros((s,222,4))
    a,b,y=[raw[k].to_numpy() for k in ['IA','IB','IAB']]
    swap=raw['odor A'].to_numpy()>raw['odor B'].to_numpy()
    x[idx,trials,0]=1
    x[idx,trials,1:]=np.column_stack([np.where(swap,b,a),np.where(swap,a,b),y])
    assert x[:,:,0].sum()==len(raw)
    m=x.sum(0)
    dev=float(np.max(abs(m[:,1:]/m[:,0,None]-reference)))
    assert dev<.002
    def aggregate(weights):
        t=(weights@x.reshape(s,-1)).reshape(-1,222,4)
        assert np.min(t[:,:,0])>0
        return np.stack([(t[:,:,j]/t[:,:,0])@trial_to_pair for j in [1,2,3]])
    return P,aggregate,s,dev

def main():
 P,H=groups_ma()
 assert len(P)==198
 keep=np.array([[float(set(i).isdisjoint(j)) for j in P] for i in P])
 def fit(data):
    a,b,y=data
    X=np.stack([np.ones_like(a),(a+b)/2,abs(a-b)],-1)
    XX=(X[:,:,:,None]*X[:,:,None,:]).reshape(len(a),len(P),-1)
    G=(keep@XX).reshape(len(a),len(P),3,3)
    v=keep@(X*y[:,:,None])
    beta=np.linalg.solve(G,v[...,None])[...,0]
    return (X*beta).sum(-1)
 def evalp(u,v):
    a,b=fit(u),fit(v)
    e,f=u[2]-a,v[2]-b
    def rmse(d):return np.sqrt((d*d).mean(-1))
    def ctr(d):return d-d.mean(-1,keepdims=True)
    corr=(ctr(e)*ctr(f)).mean(-1)/(e.std(-1)*f.std(-1))
    return dict(correlacion=corr,base=rmse(f),mitad=rmse(f-.5*e),entera=rmse(f-e),copiar=rmse(v[2]-u[2]),diferencia=rmse(f-.5*e)-rmse(f))
 avg=np.array([[p[2:] for p in (g[0],g[-1])] for g in H])
 dup=np.array([i for i,g in enumerate(H) if len(g)==2])
 assert len(dup)==24
 u,v=avg.transpose(1,2,0)
 # Cada regresión se ajusta a otras parejas, excluyendo ambos ingredientes.
 a=fit(u[:,None,:])[0,dup];b=fit(v[:,None,:])[0,dup]
 y=u[2,dup];z=v[2,dup]
 e=y-a;f=z-b
 rows=[]
 rmse=lambda x:float(np.sqrt(np.mean(x*x)))
 for w in [0,.5,1.]:
    rows.append([w,rmse(f-w*e),float(np.mean(abs(f-w*e)))])
 rows.append(['copiar',rmse(z-y),float(np.mean(abs(z-y)))])
 write('repeticiones_ma.csv',['A','B','ensayo1','ensayo2','intensidad1','intensidad2','pred1','pred2','residuo1','residuo2','corregida2'],[(*P[i],H[i][0][1],H[i][1][1],y[j],z[j],a[j],b[j],e[j],f[j],b[j]+.5*e[j]) for j,i in enumerate(dup)])
 r=dict(n=len(dup),r=float(np.corrcoef(e,f)[0,1]),metodos=rows)
 (OUT/'repeticiones.json').write_text(json.dumps(r,indent=2))
 print(r)
 # Se seleccionan cuatro cuartetos según la geometría inferida de las parejas medidas.
 aa,bb,yy=avg.mean(1).T
 c=(yy**2-aa**2-bb**2)/(2*aa*bb)
 sets,edges=complete(P)
 I=edges[4]
 G=np.tile(np.eye(4),(len(I),1,1))
 ii,jj=np.triu_indices(4,1);G[:,ii,jj]=G[:,jj,ii]=c[I]
 vals=np.linalg.eigvalsh(G)[:,0]
 order=vals.argsort()
 plan=[]
 for mid,idx in enumerate(order[[0,18,36,55]]):
    terms=sets[4][idx]
    for k in range(5):
       for comb in itertools.combinations(terms,k):
          plan.append([mid+1,vals[idx],' | '.join(terms),k,' | '.join(comb) or 'blanco',(-1)**(4-k)])
 write('diseno_olfato.csv',['serie','autovalor_min','cuarteto','n','condicion','signo_contraste_4'],plan)
 print([z[:3] for z in plan[::16]])
 if len(sys.argv)==1:return
 p,agg,s,dev=prepare()
 assert p==P
 rng=np.random.default_rng(312326)
 W=np.zeros((400,s))
 for row in W:row[rng.choice(s,s//2,replace=False)]=1
 A,B=agg(W),agg(1-W)
 m=evalp(A,B)
 write('particiones_ma.csv',list(m),zip(*m.values()))
 result=dict(rangos={k:stats(x) for k,x in m.items()},mejora=float(np.mean(m['diferencia']<0)),desviacion=dev)
 (OUT/'particiones.json').write_text(json.dumps(result,indent=2))
 print(result)
if __name__=='__main__':main()
