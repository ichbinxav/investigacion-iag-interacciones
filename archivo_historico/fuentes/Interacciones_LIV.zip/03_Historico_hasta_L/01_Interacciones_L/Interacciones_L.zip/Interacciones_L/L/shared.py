from optical_lib import *
import pandas as pd
def get(key,ch):return np.stack([data[key][i][:,ch] for i in range(1,11)])
times=np.array([float(z.read(n).splitlines()[0].split(b',')[3]) for n in z.namelist() if n.endswith('.csv')])
print('times',np.unique(times,return_counts=True))
S=np.stack([np.stack([get(k,c).mean(0) for k in train]) for c in [0,1]])
S[:,:,0]=0
P=(S**2/np.sum(S**2,axis=2,keepdims=True)).mean((0,1))
order=np.argsort(-P)
with open('shared.csv','w') as f:
 w=csv.writer(f);w.writerow(['ch','bg','fl','method','m','d','loss','us'])
 for m in [40,48,56,256,32,36,38,42,44,46,41,43,45]:
    ii,gap=optimize(P,m)
    print(m,gap,dist(ii),dist(order[:m]),flush=True)
    np.savetxt(f'joint{m}.txt',ii,fmt='%i')
    for k,j in [('power',order[:m]),('cert',ii),('cake',cake[:m])]:
        for ch in [0,1]:
            for key in test:
                x=get(key,ch);t=clock();_,tv=measure(x,j);dt=clock()-t
                w.writerow([ch,*key,k,m,dist(j),loss(tv),dt*1e6])
            f.flush()
 for ch in [0,1]:
    u=np.mean([scale(np.flipud((H.T@s).reshape(16,16,order='F'))) for s in S[ch]],axis=0)
    print('static',ch,loss(u))
