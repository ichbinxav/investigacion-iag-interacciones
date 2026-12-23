"""Auditoria 26. Parar por ventaja de votos frente a parar por probabilidad con confusiones aprendidas sin etiquetas.
Uso: parada.py votos.npz desarrollo|examen   Desarrollo = 3.000 imagenes; examen = las otras 7.000. No escribe nada."""
import sys, numpy as np
z=np.load(sys.argv[1]);A,I,L,T=(z[k].astype(int) for k in 'AILT');NP,NI=2571,10000
P=np.bincount(I*10+L,minlength=NI*10).reshape(NI,10);V=P.sum(1);mx=P.max(1);ver=np.zeros(NI,int);ver[I]=T
pr=np.random.default_rng(26).permutation(NI);DEV,EX=np.sort(pr[:3000]),np.sort(pr[3000:]);TOPE=20
ini=np.r_[0,np.cumsum(V)[:-1]]
def orden(s): # TOPE primeros votos de cada imagen, por orden de personas
    pos=np.random.default_rng(s).permutation(NP) if s>=0 else np.arange(NP);o=np.lexsort((pos[A],I));return L[o][ini[:,None]+np.arange(TOPE)]
def em(M,H,it=60):
    """Mezcla clase x dificultad sobre las cuentas; sin etiquetas. Devuelve log pi[c,h,l] y log peso."""
    C=np.stack([(M==l).sum(1) for l in range(10)],1).astype(float);d=np.linspace(.99,.6,H) if H>1 else [.95]
    pi=np.stack([np.eye(10)*(a-(1-a)/9)+(1-a)/9 for a in d],1);w=np.full((10,H),.1/H)
    for _ in range(it):
        q=np.einsum('il,chl->ich',C,np.log(pi))+np.log(w);q=np.exp(q-q.max((1,2),keepdims=True));q/=q.sum((1,2),keepdims=True)
        pi=np.einsum('ich,il->chl',q,C)+.05;pi/=pi.sum(2,keepdims=True);w=q.sum(0);w=w.sum(0)/w.sum()*np.full((10,1),.1)
    return np.log(pi),np.log(w)
def traza_prob(M,par):
    lp,lw=par;q=np.repeat(lw[None],len(M),0);pm=[];g=[]
    for t in range(M.shape[1]):
        q=q+lp[:,:,M[:,t]].transpose(2,0,1);e=q.max((1,2),keepdims=True);c=np.exp(q-e).sum(2);c/=c.sum(1,keepdims=True);g.append(c.argmax(1));pm.append(-np.log10(np.maximum(1-c.max(1),1e-12)))
    return np.array(pm),np.array(g)
def traza_vent(M):
    C=np.zeros((len(M),10),int);v=[];g=[]
    for t in range(M.shape[1]):
        C[np.arange(len(M)),M[:,t]]+=1;s=np.sort(C,1);v.append(s[:,-1]-s[:,-2]);g.append(C.argmax(1))
    return np.array(v),np.array(g)
def para(x,g,u,puntos):
    pt=np.array(puntos)-1;b=x[pt]>=u;k=pt[np.where(b.any(0),b.argmax(0),len(pt)-1)];return k+1,g[k,np.arange(x.shape[1])]
PT={'uno a uno':range(2,TOPE+1),'tandas 4,7,12,20':(4,7,12,20),'tandas 3,5,8,12,20':(3,5,8,12,20)}
def mide(img,sem,H,U):
    r={}
    for s in sem:
        M=orden(s)[img];tv=traza_vent(M);tp={h:traza_prob(M,em(M[:,:4],h)) for h in H}
        for nom,pt in PT.items():
            for m in (2,3,4,5): r.setdefault((nom,'ventaja',m),[]).append(para(*tv,m,pt))
            for h in H:
                for u in U: r.setdefault((nom,f'prob H{h}',u),[]).append(para(*tp[h],u,pt))
        for k in range(3,21): r.setdefault(('fijo','fijo',k),[]).append((np.full(len(img),k),tv[1][k-1]))
    return {k:(np.array([a for a,_ in v]),np.array([P[img,g]!=mx[img] for _,g in v]),np.array([g!=ver[img] for _,g in v])) for k,v in r.items()}
if __name__=='__main__' and sys.argv[2]=='desarrollo':
    r=mide(DEV,range(100,110),(1,2,3),(1,1.5,2,2.5,3,3.5,4,5))
    for k,(n,p,o) in r.items(): print(*k,'| votos/img %.2f'%n.mean(),'discrepa del panel %.2f %%'%(100*p.mean()),'error oficial %.2f %%'%(100*o.mean()))
