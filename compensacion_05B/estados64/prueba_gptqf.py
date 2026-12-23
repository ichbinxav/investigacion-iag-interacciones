import sys,time,numpy as np,warnings; warnings.filterwarnings('ignore'); S='/private/tmp/claude-501/s/042050857586/scratchpad/'; sys.path[:0]=['.',S+'compensacion/lib',S+'codec']
import comp,weights,gptqf,comp64 as K; st=weights.ST(weights.BASE); C=S+'compensacion/capt/'
for i,m,meta in((12,'self_attn.q_proj',.001974),(6,'mlp.up_proj',.007307),(0,'self_attn.o_proj',.001435)):
    W=np.ascontiguousarray(st.get(f'model.layers.{i}.{m}.weight'),'f')[:192]; Hc,Hr=np.load(f'{C}{i}_{m}_cal.npy'),np.load(f'{C}{i}_{m}_res.npy'); e=lambda Z:comp.error(W,Z,Hr); t=time.time(); Y,O,_=gptqf.cuantiza(W,4,Hc); t=time.time()-t
    print(f'{i}.{m} GPTQ propio {e(comp.cuantiza(W,4,H=Hc,modo="escalar",mse=True)[0]):.6f} | reforzado {e(Y):.6f} (el del revisor {meta}) | 64 estados 3 bits {e(K.cuantiza(W,3,Hc)[0]):.6f} | {O.nbytes/W.size*8:.4f} bits | {t:.1f} s')
