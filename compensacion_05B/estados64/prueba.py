import sys,time,numpy as np; S='/private/tmp/claude-501/s/042050857586/scratchpad/'; sys.path[:0]=['.',S+'vectores/lib',S+'codec']
import vq,os
d=np.load(S+'vectores/datos/tablas.npz')
if not os.path.exists('tablas64.npz'):
    t=time.time(); x=np.random.default_rng(11).normal(0,1,128*6000).astype('f'); T4,h=vq.aprende(4,6,1,vq.tabla_tcq(4,6),x,it=20); print('tabla de 4 bits: error',h[0]/x.size,h[-1]/x.size,round(time.time()-t),'s'); np.savez('tablas64.npz',b2_v6=d['b2_v6_r1'],b3_v6=d['b3_v6_r1'],b4_v6=T4)
import comp64 as K,comp,weights; st=weights.ST(weights.BASE); C=S+'compensacion/capt/'
for i,m in((12,'self_attn.q_proj'),(6,'mlp.up_proj'),(0,'self_attn.o_proj')):
    W=np.ascontiguousarray(st.get(f'model.layers.{i}.{m}.weight'),'f')[:192]; Hc,Hr=np.load(f'{C}{i}_{m}_cal.npy'),np.load(f'{C}{i}_{m}_res.npy')
    for b in(2,3,4):
        t=time.time(); Y0,O0,_=comp.cuantiza(W,b,H=Hc); t0=time.time()-t; Y2,O2,_=K.cuantiza(W,b,Hc,v=2,T=vq.tabla_tcq(b,2)); t=time.time(); Y,O,_=K.cuantiza(W,b,Hc); t1=time.time()-t; N,_,_=K.cuantiza(W,b)
        ind=vq.decodifica(O.reshape(-1,O.shape[2]),b,6,1,K.TB[f'b{b}_v6'],0).reshape(Y.shape); e=lambda Z:comp.error(W,Z,Hr)
        print(f'{i}.{m} {b} bits | 4 estados+comp {e(Y0):.5f} | 64+comp {e(Y):.5f} ({100*(e(Y)/e(Y0)-1):+.1f}%) | 64 sin comp {e(N):.5f} | bytes iguales {O.nbytes==O0.nbytes} | con v=2 reproduce el motor anterior {100*(O2==O0).all(2).mean():.1f}% | decodificador aparte {abs(ind-Y).max()/abs(Y).max():.1e} | s {t0:.1f} {t1:.1f}',flush=True)
