from votos_dp import *
import time
ad=B.app('votos'); D,E=B.reparto('votos',ad); rng=np.random.default_rng(1); D=np.array(D); print(len(S))
LAM=np.array([20,40,60,80,100,120,150,180,220,260,320,400,600,1000,2000])
ac={}
for rep in range(2):
    p=rng.permutation(len(D)); h=len(D)//2
    for a,b in ((p[:h],p[h:]),(p[h:],p[:h])):
        X,F=camino(ad,D[b])
        for tipo,al in (('confusion',0),('prototipos',2.),('prototipos',10.)):
            t0=time.time(); pr,pe,_=modelo(ad,D[a],tipo,al)
            for mn in (0,1):
                ac.setdefault((tipo,al,mn),[]).append([[*map(np.mean,aplica(dp(pr,pe,l,mn),X,F))] for l in LAM])
print(time.time()-t0)
for k,v in ac.items():
    v=np.mean(v,0); print(k); print('  ',' '.join(f'{int(l)}:{c:.2f}/{100*f:.2f}%' for l,(c,f) in zip(LAM,v)))
