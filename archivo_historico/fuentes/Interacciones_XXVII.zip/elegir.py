from banco import *
def elige():
 df=pd.read_csv('bloques.csv');rows=[];history=[]
 for (name,k),f in df.groupby(['base','k']):
  d=np.load('datos/'+name+'.npz');x=d['x'].astype(float);y=d['y'].astype(int)
  C=f[['c'+str(i) for i in range(6)]].to_numpy();P=f[['p'+str(i) for i in range(6)]].to_numpy()
  N=len(f);K=6
  # Only observations through medir. Unseen values filled by negative for cheap simulated replay.
  # Ties resolved by lowest number of strategy.
  scores=np.zeros(K);cost=hidden=0;free=0
  for r,b in enumerate(f.bloque):
   ix=slice(b*128,b*128+128);orders=ordenes(x[ix]);t=y[ix]
   j=int(scores.argmin());m=medir(128,t.__getitem__,orders[j],k);cost+=len(m)
   assert len(m)==C[r,j];hidden+=verify(t,m,k)
   simulated=[]
   for o in orders:
    seen=medir(128,lambda i:m.get(i,0),o,k)
    free+=int(seen.keys()<=m.keys())
    simulated.append(len(seen))
   scores+=np.array(simulated)
   history.append([name,k,b,j,len(m),','.join(map(str,m))])
  # Vectorized independent Exp3 runs. The update gets only the selected entry per run.
  S=1000;rng=np.random.default_rng(27);w=np.zeros((S,K))
  tot=np.zeros(S);idx=np.arange(S);eta=np.sqrt(2*np.log(K)/(K*N))
  for c in C:
   probs=np.exp(w-w.max(1,keepdims=True));probs/=probs.sum(1,keepdims=True)
   j=np.minimum(K-1,(rng.random((S,1))>probs.cumsum(1)).sum(1))
   tot+=c[j];w[idx,j]-=eta*c[j]/128/probs[idx,j]
  rows.append([name,k,N,128*N,f.positivos.sum(),f.minimo.sum(),*C.sum(0),C.sum(0).min(),C.min(1).sum(),cost,hidden,free,tot.mean(),*np.percentile(tot,[5,95])])
 r=pd.DataFrame(rows,columns='base k bloques total positivos certificado reciente antiguo alto bajo rejilla1 rejilla2 mejor_fija mejor_bloque replay ocultos reutilizables exp3 p05 p95'.split())
 r.to_csv('resumen.csv',index=False)
 pd.DataFrame(history,columns='base k bloque politica consultas indices'.split()).to_csv('historial.csv',index=False)
 print(r.groupby('k').sum(numeric_only=True).T)
 print(r[r.k==1][['base','total','mejor_fija','replay','ocultos']])
if __name__=='__main__':elige()
