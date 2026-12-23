"""dec.py (bits + permutacion) frente a ref_exl3.c (nucleo oficial transcrito), y contra los pesos originales. Mira tambien si EXL3 cambia sesgos o normas."""
import sys,pathlib,time,numpy as np
A=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(A));import exl3 as X
exec((A/'dec.py').read_text().split('for bp in(')[0]);rng=np.random.default_rng(1)
for b in(1,2,3,4,5,6,8):                      # bits al azar: aqui un error de orden o de vuelta no puede esconderse
 T=rng.integers(0,65536,(8,16,16*b)).astype('<u2');I=X.interior(T.view('<i2')).astype('f')
 d=dec(T,np.ones(128,'f'),np.ones(256,'f')).T  # dec aplica Hadamard por ambos lados; se deshace (H simetrica y ortonormal)
 d=X.HD@d;d=(d.reshape(128,-1,128)@X.HD).reshape(128,256);print('azar',b,'bits: dif max %.1e, escala %.2f'%(abs(d-I).max(),I.std()))
for b in(3,4):
 r=X.Remoto(b);otros=[k for k in r.h if k!='__metadata__' and k.split('.')[-1] not in('trellis','suh','svh','mcg','mul1')];print(b,'bpw, tensores sin comprimir:',sorted({k.split('.',3)[-1] if 'layers' in k else k for k in otros}))
 for n in('model.layers.0.self_attn.q_proj','model.layers.12.mlp.down_proj','model.layers.23.self_attn.o_proj'):
  g=r.matriz(n);t=time.time();Y=X.descodifica(g);t=time.time()-t;W=P.mat(n)
  with np.errstate(all='ignore'):Z=dec(g['trellis'].view('<u2'),g['suh'].astype('f'),g['svh'].astype('f'))
  print(b,n,Y.shape,'dif max entre los dos %.1e (peso max %.2f); error frente al original %.5f; %.2f s'%(abs(Y-Z).max(),abs(W).max(),np.square(W-Y).sum()/np.square(W).sum(),t),flush=True)
 m=0
 for k in otros:
  if 'layers' in k and k.split('.')[2] in('0','12','23'):
   v=r.crudo(k);e=r.h[k]['dtype'];v=v.astype('f') if e!='BF16' else (v.astype('<u4')<<16).view('<f4');o=np.array(P.st.get(k),'f');m=max(m,float(abs(v-o).max()/abs(o).max()))
 print(b,'sesgos y normas: diferencia relativa maxima con el original %.1e; leido %.1f MB'%(m,r.leido/1e6),flush=True)
