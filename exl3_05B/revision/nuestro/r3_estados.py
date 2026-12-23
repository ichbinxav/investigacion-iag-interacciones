"""Modelo ORIGINAL sobre 25 filas de calibracion (1 de cada 10) y las 64 ventanas de ensayo: maximos, float16, primera ficha, filas al azar; Hessianas de 896 de varias capas a temporal."""
import sys,time,pathlib;T0=time.time();A=pathlib.Path(__file__).resolve().parent;sys.path[:0]=[str(A)]
import numpy as np,torch,propio as P
TMP='/private/tmp/claude-501/s/042050857586/scratchpad/rev_nuestro_tmp/';C=[int(c) for c in sys.argv[1].split(',')]
I=np.load(A.parents[1]/'ids_cal.npy').astype('i8');az=slice(211,250);sel=np.arange(5,250,10);cal=I[sel];ens=np.load(A.parents[1]/'ids_ensayo.npy').astype('i8')[:,:256];E=P.T('model.embed_tokens.weight')
X={'cal':E[torch.from_numpy(cal)],'ens':E[torch.from_numpy(ens)]};X['calh']=X['cal'].clone();del E;print('filas al azar en la muestra',int((sel>=211).sum()))
for i in range(max(C)+1):
 w=P.capa(i);l=[]
 for n in X:
  x=X[n];S={k:0. for k in('q','o','m','d')};H={k:torch.zeros(896,896) for k in('q','o','m')};D0=0.;D1=0.;mxd=0.;dd=torch.zeros(4864);d0=torch.zeros(4864);T1={k:[] for k in('q','o','m')};px=[float(x[:,0].abs().max()),float(x[:,1:].abs().max())]
  for j in range(0,len(x),5):
   y=x[j:j+5]
   if n=='calh':y=y.half().float()
   q=P.norma(y,w['input_layernorm.weight']);o=P.ent_o(q,w);y=y+o@w['self_attn.o_proj.weight'].T
   if n=='calh':pass
   m=P.norma(y,w['post_attention_layernorm.weight']);d=P.ent_down(m,w);y=y+d@w['mlp.down_proj.weight'].T
   if n=='calh':y=y.half().float()
   x[j:j+5]=y
   if n!='calh':
    mxd=max(mxd,float(d.abs().max()));dd+=d.square().sum((0,1));d0+=d[:,0].square().sum(0)
    if i in C:
     for k,v in(('q',q),('o',o),('m',m)):v0=v.reshape(-1,896);H[k].addmm_(v0.T,v0);T1[k].append(v[:,0])
  if n!='calh':
   l.append('%s max|x| 1a ficha %.0f resto %.0f, entrada down max %.0f, energia down de la 1a ficha %.1f%%, diag media/mediana %.1f'%(n,*px,mxd,100*d0.sum()/dd.sum(),dd.mean()/dd.median()))
   if i in C:
    for k in H:np.save(f'{TMP}H{i}_{k}_{n}.npy',(H[k]/(x.shape[0]*x.shape[1])).numpy());np.save(f'{TMP}P{i}_{k}_{n}.npy',torch.cat(T1[k]).numpy())
 print(i,round(time.time()-T0),'|',' | '.join(l),'| float16 frente a float32: %.1e'%float((X['calh'][:,1:]-X['cal'][:,1:]).norm()/X['cal'][:,1:].norm()),flush=True)
