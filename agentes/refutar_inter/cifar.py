# deteccion en CIFAR-10H: una persona frente a persona+arbitro, codigo propio
import numpy as np
z=np.load('/private/tmp/claude-501/s/042050857586/scratchpad/cifar10h/votos.npz');I,L,T=(z[k].astype(int) for k in'ILT')
ver=np.zeros(10000,int);ver[I]=T;out=[]
for r in range(20):
    g=np.random.default_rng(777+r);k=np.lexsort((g.random(len(I)),I));i,l=I[k],L[k];s=np.searchsorted(i,np.arange(10000));V=np.stack([l[s+j] for j in range(5)],1)
    C=np.stack([(V[:,:3]==c).sum(1) for c in range(10)],1);d=(C+.5*g.random(C.shape)).argmax(1);e=d!=ver
    a=V[:,3]!=d;b=V[:,4]!=d
    fin=np.where(a&b,V[:,4],d)
    out.append([e.mean(),a[e].mean(),(a&b)[e].mean(),(a|b)[e].mean(),(fin==ver)[e].mean(),(a&~e).sum()/(~e).sum(),(a&b&~e).sum()/(~e).sum(),(V[:,3]!=ver).mean()])
print(dict(zip(['error sistema','1 persona discrepa en errores','persona Y arbitro (lo medido)','persona O segunda','queda corregido de verdad','falsa alarma 1','falsa alarma Y','error de una persona sola'],np.mean(out,0).round(4))))
