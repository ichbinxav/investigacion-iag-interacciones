# Comprobaciones pequeñas del árbitro. Lee resultados ajenos; no los modifica.
import json, random, itertools, sys, numpy as np
from sklearn.datasets import load_digits
P='../'
X,y=load_digits(return_X_y=True); print('valores 16 (recortados a 15 en patrones y mezcla):',(X==16).mean().round(4),'imagenes afectadas',(X==16).any(1).mean().round(3))
print('pixeles constantes',int((X.std(0)==0).sum()),'con >=99% ceros',int(((X==0).mean(0)>=.99).sum()),flush=True)
r=json.load(open(P+'patrones/resultados.json')); R=np.array([q['rival_err'] for q in r]); print('rival: tareas con >1% de error en examen',(R>.01).sum(),'max',R.max(),'| PL/rival',[round(q['PL']/q['rival'],2) for q in r],'| media PL sin clase 1 y 9',np.mean([q['PL'] for q in r if q['clase'] not in(1,9)]).round(4),np.mean([q['rival'] for q in r if q['clase'] not in(1,9)]).round(4))
print('media de productos P*L',np.mean([q['P']*q['L'] for q in r]).round(4),'media razones',np.mean([q['PL']/(q['P']*q['L']) for q in r]).round(3),flush=True)
# T3 y T5 por fuerza bruta
for B in (1,2,3,4,6):
    pe=0
    for T in range(2**B+1):
        s=0
        for x in range(2**B):
            n=0
            while n<B:
                lo=x>>(B-n)<<(B-n); hi=lo+2**(B-n)-1
                if lo>=T or hi<T: break
                n+=1
            s+=n
        pe=max(pe,s/2**B)
    print('T3 B',B,'peor media',pe); assert pe<2
g=random.Random(1); mal=0
for _ in range(300):
    n=g.randint(1,8); x=[g.randint(0,8) for _ in range(n)]; e=g.randint(0,3); k=1; s=[x[0]]
    for v in x[1:]:
        if max(s+[v])-min(s+[v])<=2*e: s.append(v)
        else: k+=1; s=[v]
    b=99
    for c in itertools.product((0,1),repeat=n-1):
        co=[0]+[i+1 for i,z in enumerate(c) if z]+[n]
        if all(max(x[i:j])-min(x[i:j])<=2*e for i,j in zip(co,co[1:])): b=min(b,len(co)-1)
    mal+=b!=k
print('T5 discrepancias',mal,'de 300',flush=True)
# recalculo: guardar SOLO el mejor (fila y distancia); si la ganadora cambio pero alguna fila cambiada queda <= que la distancia vieja, no hay que rehacer
N,D,RR=1000,64,20; X=X[np.random.default_rng(1).permutation(len(X))].astype(int)
for p in (.01,.1,.3,.4,.5):
    r_=int(p*N); rg=np.random.default_rng(9); T=X[:N].copy(); res=X[N:1500].copy(); Q=X[1597:]; q2=(Q*Q).sum(1)[:,None]
    dist=lambda U:q2+(U*U).sum(1)-2*(Q@U.T)
    d=dist(T); w=d.argmin(1); v=d.min(1); coste=0; mal=0
    for e in range(RR):
        ch=rg.choice(N,r_,False); k=rg.choice(500,r_,False); viejo=T[ch].copy(); T[ch]=res[k]; res[k]=viejo
        d=dist(T); dc=d[:,ch].min(1); wc=ch[d[:,ch].argmin(1)]; gan=np.isin(w,ch)
        rehace=gan&(dc>v); coste+=r_*len(Q)+(N-r_)*int(rehace.sum())
        nv=np.where(gan,np.where(rehace,d.min(1),dc),np.minimum(v,dc)); nw=np.where(rehace,d.argmin(1),np.where(gan|(dc<v),wc,w)); mal+=int((nv!=d.min(1)).sum()); w,v=nw,nv
    print('solo el mejor p',p,'ahorro medido',round(1-coste/(RR*N*len(Q)),3),'formula (1-p)^2',round((1-p)**2,3),'errores',mal,flush=True)
