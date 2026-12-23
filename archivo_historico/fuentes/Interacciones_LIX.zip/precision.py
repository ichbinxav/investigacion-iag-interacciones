from joint import *
from time import perf_counter
P=list(np.load('weights.npz').values())
X,y=load_digits(return_X_y=True);X=X[1400:].reshape(-1,8,8)/16
E,L,Q,K,V,F,G,H=P
u=X@E+L
a=softmax((u@Q)@(u@K).transpose(0,2,1)/np.sqrt(32),-1)
def cast(x,kind):
 if kind=='bf16-emulated':
    b=x.astype(np.float32).view('uint32')
    return ((b+32767+((b>>16)&1))&np.uint32(0xffff0000)).view('float32')
 return x.astype(kind)
with open('precision.csv','w') as f:
 out=csv.writer(f);out.writerow(['task','precision','seed','mode','matmul_ms','check_ms','max_residual','exact_equal','input_bytes','output_bytes'])
 for task,A,B in [('Q',u,Q),('K',u,K),('V',u,V),('QK',u@Q,(u@K).transpose(0,2,1)),('AV',a,u@V)]:
  for kind in ['float32','float16','bf16-emulated']:
    U,W=cast(A,kind),cast(B,kind)
    for seed in range(5):
        r=np.random.default_rng(seed)
        start=perf_counter();Z=U@W;t=perf_counter()-start
        R=r.choice([-1,1],(W.shape[-1],1)).astype(U.dtype)
        for mode in ('clean','fault'):
            C=Z.copy()
            if mode=='fault':C[0,0,0]+=1
            start=perf_counter();res=C@R-U@(W@R);peak=float(np.abs(res).max());dt=perf_counter()-start
            out.writerow([task,kind,seed,mode,1000*t,1000*dt,peak,int(peak==0),U.nbytes+W.nbytes,C.nbytes])
