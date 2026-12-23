"""Simulated oracle for a group OR test. Individual and aggregate accesses are kept separate."""
import numpy as np,pandas as pd
def kmin(y):
 ix=np.flatnonzero(y)
 return int(ix[-1]+1-len(ix)) if len(ix) else 0
def run(y,K,policy,rng):
 n=len(y);obs={};pred=np.zeros(n,dtype='i1');groups=0;volume=0
 def read(i):
  if i not in obs:obs[i]=int(y[i]);pred[i]=obs[i]
  return obs[i]
 def check(i,j):
  nonlocal groups,volume
  if i>=j:return
  if i+1==j:read(i);return
  groups+=1;volume+=j-i
  if y[i:j].any():
   mid=(i+j)//2
   check(i,mid);check(mid,j)
 z=0;a=0
 if policy!='arbol':
  while a<n and z<=K:
   z+=1-read(a);a+=1
 if policy in ('OR','arbol','OR_movil'):check(a,n)
 if policy.startswith('azar'):
  m=int(np.ceil((n-a)*int(policy[4:])/100))
  picked=rng.choice(np.arange(a,n),m,replace=False)
  if any(read(i) for i in picked):
   for j in range(a,n):read(j)
 r=kmin(y);est=kmin(pred)
 if policy in ('OR','arbol','OR_movil'):assert np.array_equal(pred,y)
 return [len(obs),groups,volume,int(y.sum()-pred.sum()),r,est,int(r>K),int(est>K)]
def main():
 data=np.load('lotes.npz');rows=[]
 for name in ['potencia','manchas','suciedad','secom']:
  a=data[name+'_y'][:,::-1];c=[kmin(y) for y in a[:19]]
  for policy in ['fijo','azar1','azar95','OR','OR_movil','arbol']:
   last=c.copy();rng=np.random.default_rng(25)
   for i,y in enumerate(a[19:]):
    k=max(last[-19:])
    ret=run(y,k,policy,rng)
    if policy=='OR_movil':last.append(ret[5])
    rows.append([name,i,policy,len(y),int(y.sum()),k]+ret)
 f=pd.DataFrame(rows,columns='base lote modo N P k individuales conjuntas volumen omitidos real estimado viola detecta'.split())
 f.to_csv('auditoria.csv',index=False)
 g=f.groupby(['base','modo'])['N P individuales conjuntas volumen omitidos viola detecta'.split()].sum().reset_index()
 g.to_csv('resumen_auditoria.csv',index=False)
 print(g.to_string(index=False))
if __name__=='__main__':main()
