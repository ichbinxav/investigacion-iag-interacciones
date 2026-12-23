import sys,time,resource,numpy as np,warnings; warnings.filterwarnings('ignore'); S='/private/tmp/claude-501/s/042050857586/scratchpad/'; sys.path[:0]=['.',S+'compensacion/lib',S+'codec']
import torch,comp,modelo as M,gptqf,comp64 as K; torch.set_num_threads(3); p=M.Pesos(); ids=np.load(S+'compensacion/ids_cal.npy').astype('i8'); cab=M.Cabeza(p)
def grams(sel,obj):
    x=[cab.entra(ids[j:j+4,:-1]) for j in sel]; H=None
    for i in range(obj+1):
        w=p.capa(i)
        if i==obj:
            H=torch.zeros(4864,4864,dtype=torch.float64); [M.gram(M.e_down(M.e_mlp(M.s_o(y[k:k+1],M.e_o(M.e_qkv(y[k:k+1],w),w),w),w),w).double(),H,1024) for y in x for k in range(4)]
        else: x=[M.paso(y,w) for y in x]
    return H.numpy()/(len(sel)*4*512)
i=int(sys.argv[1]); t=time.time(); Hc,Hr=grams(range(0,64,4),i),grams(range(160,176,4),i); W=p.mat(f'model.layers.{i}.mlp.down_proj')[:384]; d=np.diag(Hc); print('capa',i,'max/mediana energia %.1e'%(d.max()/np.median(d)),'captura',round(time.time()-t),'s',flush=True); e=lambda Y:comp.error(W,Y,Hr)
src=open('../textos_nuevos/brazo_f.py').read();a=src.index('def otro(O)');ns={'np':np,'comp':comp};exec(src[a:src.index('cod=[];err={}')],ns)
Y0=comp.cuantiza(W,4,H=Hc,modo='escalar',mse=True)[0];Y,O,_=gptqf.mejor(W,4,Hc);print('  GPTQ propio %.6f | elegido %.6f'%(e(Y0),e(Y)),gptqf.CUENTA,'| lee',abs(gptqf.lee(O,4)-Y).max(),'otro',abs(ns['otro'](O)-Y).max()/abs(Y).max(),'| 64 est. 4 bits %.6f 3 bits %.6f'%(e(K.cuantiza(W,4,Hc)[0]),e(K.cuantiza(W,3,Hc)[0])),'| MB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss>>20,flush=True)