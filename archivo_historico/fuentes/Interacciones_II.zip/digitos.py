"""Cuantización de principio a fin en ocho redes de dígitos. Permite ejecutar sin datos Qwen."""
import os
for k in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS']:os.environ[k]='1'
import numpy as np,struct,csv,warnings,json
from pathlib import Path
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPClassifier
from sklearn.exceptions import ConvergenceWarning
from scipy.special import logsumexp
from itertools import combinations
out=Path(__file__).parent/'resultados';out.mkdir(exist_ok=True)
X,y=load_digits(return_X_y=True)
X=(X.astype('f')-8)/8
train,te=train_test_split(np.arange(len(y)),test_size=360,stratify=y,random_state=21)
tr,cal=train_test_split(train,test_size=216,stratify=y[train],random_state=22)
assert set(tr).isdisjoint(te) and set(cal).isdisjoint(te)
np.savez(out/'indices_digitos.npz',entrenar=tr,calibrar=cal,prueba=te)
LEVELS=[None,None,np.array([-1.51,-.453,.453,1.51],'f'),None,(np.arange(16,dtype='f')-7.5)*.335]
tags=['azar','peso','individual','conjunta','regularizada','cuatro']
def codes(u,b):
 v=LEVELS[b]
 return np.searchsorted((v[1:]+v[:-1])*.5,u).astype('u1')
def bitpack(a,b):
 return np.packbits(((a.ravel()[:,None]>>np.arange(b))&1).astype('u1'),bitorder='little').tobytes()
def bitunpack(buf,n,b):
 return (np.unpackbits(np.frombuffer(buf,dtype='u1'),bitorder='little')[:n*b].reshape(n,b)@(1<<np.arange(b))).astype('u1')
def layer(w,bias,x,rng):
 # El mismo vector de escalas y los mismos bloques candidatos para todas las reglas.
 R,D=w.shape;g=D//16;k=g//2
 scale=np.sqrt((w*w).mean(1)).astype('<f2')
 z=np.divide(w,scale[:,None].astype('f'),out=np.zeros_like(w),where=scale[:,None]!=0)
 a,b=(codes(z,d).reshape(R,g,16) for d in (2,4))
 A=LEVELS[2][a]*scale[:,None,None]
 B=LEVELS[4][b]*scale[:,None,None]
 def effects(Q):
  err=Q-w.reshape(R,g,16)
  return np.einsum('rgi,tgi->rgt',err,x.reshape(-1,g,16),optimize=False)
 e,h=effects(A),effects(B)
 masks=np.array([[int(q in s) for q in range(g)] for s in combinations(range(g),k)],'f')
 random=rng.integers(len(masks),size=R)
 weight=(((B-w.reshape(R,g,16))**2-(A-w.reshape(R,g,16))**2).sum(2))@masks.T
 local=(h*h-e*e).sum(2)@masks.T+(e*e).sum((1,2))[:,None]
 residual=e.sum(1)[:,None,:]+masks[None,:,:]@(h-e)
 whole=(residual**2).sum(-1)
 shrink=.2*whole+.8*local
 idx=[random,weight.argmin(1),local.argmin(1),whole.argmin(1),shrink.argmin(1)]
 assert np.all(whole.min(1)<=whole[np.arange(R),idx[2]]+1e-5)
 result=[]
 for i in range(len(tags)):
  head=scale.tobytes()+bias.astype('<f2').tobytes()
  if i==5:
   mask=np.ones((R,g),bool);buf=head+bitpack(b,4)
  else:
   mask=masks[idx[i]].astype(bool)
   buf=head+np.packbits(mask,axis=1,bitorder='little').tobytes()+bitpack(a[~mask],2)+bitpack(b[mask],4)
  q=np.where(mask[:,:,None],B,A).reshape(R,D)
  result.append((buf,q))
 return result
def unpack(buf):
 key,q=struct.unpack('<4sB',buf[:5]);assert key==b'INT2' and q in [3,4]
 pos=8;net=[]
 for D,R in [(64,128),(128,128),(128,10)]:
  g=D//16
  s=np.frombuffer(buf,'<f2',R,offset=pos).astype('f');pos+=2*R
  bias=np.frombuffer(buf,'<f2',R,offset=pos).astype('f');pos+=2*R
  if q==3:
   masks=np.unpackbits(np.frombuffer(buf,'u1',R,offset=pos)[:,None],axis=1,bitorder='little')[:,:g]>0;pos+=R
  else:masks=np.ones((R,g),bool)
  w=np.empty((R,g,16),'f')
  for bits,sel in [(2,~masks),(4,masks)]:
   n=sel.sum()*16
   if n:
    w[sel]=LEVELS[bits][bitunpack(buf[pos:pos+n*bits//8],n,bits)].reshape(-1,16);pos+=n*bits//8
  net.append((w.reshape(R,D)*s[:,None],bias))
 assert len(buf)==pos
 return net
def forward(X,net):
 r=X;states=[]
 for i,(w,b) in enumerate(net):
  states.append(r)
  r=r@w.T+b
  if i<2:r=np.maximum(r,0.)
 return r,states
def evalnet(z,target):
 loss=logsumexp(z,axis=1)-z[np.arange(len(target)),target]
 return (z.argmax(1)==target).mean(),loss.mean()
def main():
 allrows=[];preds=[]
 warnings.simplefilter('ignore',ConvergenceWarning)
 for seed in range(8):
  model=MLPClassifier(hidden_layer_sizes=(128,128),activation='relu',solver='adam',batch_size=96,learning_rate_init=.002,random_state=140+seed,max_iter=55,tol=0,n_iter_no_change=100)
  model.fit(X[tr],y[tr])
  net=[(w.T.copy(),b.copy()) for w,b in zip(model.coefs_,model.intercepts_)]
  assert sum(w.size+b.size for w,b in net)==26122
  ref,states=forward(X,net)
  assert np.all(model.predict(X[te])==ref[te].argmax(1))
  predseed=[]
  for m in [32,216]:
   rows=[];trial=[ref[te]]
   rng=np.random.default_rng(20261221+seed)
   choices=[layer(w,b,x[cal[:m]],rng) for (w,b),x in zip(net,states)]
   for i,tag in enumerate(tags):
    buf=struct.pack('<4sB3x',b'INT2',4 if i==5 else 3)+b''.join(l[i][0] for l in choices)
    recovered=unpack(buf)
    assert all(np.array_equal(w,l[i][1]) for (w,_),l in zip(recovered,choices))
    logit,_=forward(X[te],recovered)
    zs=logit-ref[te]
    rows.append([seed,m,tag,len(buf),8*len(buf)/26122,*evalnet(logit,y[te]),(zs**2).mean()])
    if seed==0 and m==216:
     (out/('digitos_'+tag+'.bin')).write_bytes(buf)
    trial.append(logit)
   rows.append([seed,m,'referencia',26122*4,32,*evalnet(ref[te],y[te]),0])
   allrows+=rows;predseed.append(trial)
  preds.append(predseed)
  print(seed,[round(r[-3]*100,2) for r in rows],flush=True)
 with open(out/'digitos.csv','w',encoding='utf-8',newline='') as f:
  writer=csv.writer(f);writer.writerow(['semilla','calibracion','regla','bytes','bits_por_parametro','exactitud','entropia_cruzada','ecm_logits']);writer.writerows(allrows)
 np.savez_compressed(out/'pred_digitos.npz',pred=np.asarray(preds),target=y[te],tags=['referencia']+tags)
if __name__=='__main__':main()
