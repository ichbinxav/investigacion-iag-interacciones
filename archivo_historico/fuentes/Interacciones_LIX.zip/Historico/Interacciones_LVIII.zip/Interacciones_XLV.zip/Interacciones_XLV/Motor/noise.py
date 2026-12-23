from continuous import locate
import numpy as np
arr=np.load('load.npy')
for eps in [0,5,25,100]:
 q=amb=err=found=0
 for a in arr:
    def measure(i,j):
        global q
        q+=1
        return float(a[i:j].max())+eps*(-1 if q%3 else 1)
    z=locate(len(a),measure,70535.1,eps)
    amb+=sum(z<0);err+=sum((z>=0)&(z!=(a>70535.1)));found+=sum(z==1)
 assert not err
 print(eps,arr.size,(arr>70535.1).sum(),q,amb,err,found)
