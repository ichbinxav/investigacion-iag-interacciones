import sys,time,resource,numpy as np,warnings; warnings.filterwarnings('ignore'); S='/private/tmp/claude-501/s/042050857586/scratchpad/'; sys.path[:0]=['.',S+'compensacion/lib',S+'codec']
import torch,comp,modelo as M,gptqf,comp64 as K; torch.set_num_threads(3); p=M.Pesos(); ids=np.load(S+'compensacion/ids_cal.npy').astype('i8'); cab=M.Cabeza(p)
def grams(sel,obj):
    x=[cab.entra(ids[j:j+4,:-1]) for j in sel]; H=None
    for i in range(obj+1):
        w=p.capa(i)
        if i==obj:
            H=torch.zeros(4864,4864); [M.gram(M.e_down(M.e_mlp(M.s_o(y,M.e_o(M.e_qkv(y,w),w),w),w),w),H) for y in x]
        else: x=[M.paso(y,w) for y in x]
    return H.numpy()/(len(sel)*4*512)
i=int(sys.argv[1]); t=time.time(); Hc,Hr=grams(range(0,64,4),i),grams(range(160,176,4),i); W=p.mat(f'model.layers.{i}.mlp.down_proj')[:384]; d=np.diag(Hc); print('capa',i,'max/mediana energia %.1e'%(d.max()/np.median(d)),'captura',round(time.time()-t),'s',flush=True); e=lambda Y:comp.error(W,Y,Hr)
print('  GPTQ propio %.6f'%e(comp.cuantiza(W,4,H=Hc,modo='escalar',mse=True)[0]),*('| %s%s %.6f'%(q,'' if o else ' sin orden',e(gptqf.cuantiza(W,4,Hc,pesos=q,orden=o)[0])) for q in('diag','plano','corte') for o in(True,False)),'| 64 est. 4 bits %.6f 3 bits %.6f'%(e(K.cuantiza(W,4,Hc)[0]),e(K.cuantiza(W,3,Hc)[0])),'| MB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss>>20,flush=True)
