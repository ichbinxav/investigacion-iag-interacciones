from bayes import *
import time; t0=time.time(); ad=B.app('votos'); D,_=B.reparto('votos',ad); D=np.array(D); n=len(D); T=[.05,.03,.02,.015,.01,.007,.005,.003,.002,.001,.0005,.0002,.0001,1e-5]
print('topes votos 5145:',{d:topes(5145,.01,.05/d) for d in (1,2,3,15,30,45)},'2573:',{d:topes(2573,.01,.05/d) for d in (1,2,3)}); print('topes 1573',{d:topes(1573,.02,.05/d) for d in (1,2,3)},'787',{d:topes(787,.02,.05/d) for d in (1,2,3)},'629',{d:topes(629,.02,.05/d) for d in (1,2)})
p=np.random.default_rng(5).permutation(n); h=n//2
for tp,a in (('confusion',0),('prot',2.),('prot',5.),('prot',15.)):
    o=[]
    for x,y in ((p[:h],p[h:]),(p[h:],p[:h])): E=Bayes(tp,a).fit(ad,D[x]).error(D[y]); o.append([[z.mean() for z in para(E,t)] for t in T])
    print(tp,a,' '.join(f'{t:g}:{c:.2f}/{100*f:.2f}%' for t,(c,f) in zip(T,np.mean(o,0))),round(time.time()-t0),flush=True)
