import sys,time,numpy as np,warnings; warnings.filterwarnings('ignore'); S='/private/tmp/claude-501/s/042050857586/scratchpad/'; sys.path[:0]=['.',S+'compensacion/lib',S+'codec']
import comp,weights,gptqf,comp64 as K; st=weights.ST(weights.BASE); C=S+'compensacion/capt/'
for i,m,meta in((12,'self_attn.q_proj',.001974),(6,'mlp.up_proj',.007307),(0,'self_attn.o_proj',.001435)):
    W=np.ascontiguousarray(st.get(f'model.layers.{i}.{m}.weight'),'f')[:192]; Hc,Hr=np.load(f'{C}{i}_{m}_cal.npy'),np.load(f'{C}{i}_{m}_res.npy'); e=lambda Z:comp.error(W,Z,Hr); t=time.time(); t=0; V={(q,o):e(gptqf.cuantiza(W,4,Hc,pesos=q,orden=o)[0]) for q in('diag','plano','corte') for o in(True,False)}
    print(i,m,'GPTQ',{k:round(v,6) for k,v in V.items()})
