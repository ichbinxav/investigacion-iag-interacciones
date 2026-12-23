from comun import *
ad=B.app('votos'); D,E=B.reparto('votos',ad); r=.01
def tray(i):
    v=ad.v[i]; c=np.zeros(10,int); g=set(ad.gana[i].tolist()); out=[]
    for k in v:
        c[k]+=1; o=np.sort(c)[::-1]; out.append((o[0]-o[1], int(c.argmax()) in g))
    return out
T=[tray(i) for i in D]; n=len(D); print(n,'tope',topes(n,r),'cal45%',topes(int(.45*n),r), 'delta/3',topes(int(.45*n),r,.05/3))
for m in range(1,6):
    c=f=0
    for t in T:
        k=next((j for j,(a,_) in enumerate(t) if a>=m),len(t)-1); c+=k+1; f+=not t[k][1]
    print('m',m,'coste',c/n,'fallos',f,f/n)
# oráculos en desarrollo
z=np.array([0 if 0 in ad.gana[i] else next(j+1 for j,(a,b) in enumerate(t) if b) for i,t in zip(D,T)]); print('oráculo primer acierto (desde 0 votos)',z.mean())
z1=np.maximum(z,1); print('oráculo >=1 voto',z1.mean(),'con 1% de fallos',np.sort(z1)[:-int(.01*n)].sum()/n+int(.01*n)/n, 'primer voto malo',np.mean([not t[0][1] for t in T]))
est=np.array([max([j+2 for j,(a,b) in enumerate(t) if not b],default=1) for t in T]); print('estable',est.mean(), 'empates',np.mean([len(ad.gana[i])>1 for i in D]))
