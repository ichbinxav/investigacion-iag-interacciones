"""Auditoria 26. Recalculo independiente de votos_cifar10h. Uso: comprueba.py votos.npz  (no escribe nada)"""
import sys, numpy as np
z=np.load(sys.argv[1]);A,I,L,T=(z[k].astype(int) for k in 'AILT');NP,NI=2571,10000;R=np.arange(NI)
P=np.bincount(I*10+L,minlength=NI*10).reshape(NI,10);V=P.sum(1);mx=P.max(1);ver=np.zeros(NI,int);ver[I]=T
print('votos',len(I),'por imagen',V.min(),V.mean(),V.max(),'| participantes',len(np.unique(A)),'parejas persona-imagen repetidas',len(I)-len(np.unique(A*NI+I)))
print('voto suelto = ganador del panel %.4f | = etiqueta oficial %.4f'%((P.argmax(1)[I]==L).mean(),(L==T).mean()))
# secuencias por imagen en orden de identificador, hechas con listas
def seqs(rank):
    o=np.lexsort((rank[A],I));S=np.split(L[o],np.cumsum(V)[:-1]);return S
def regla(S,m,puntos=None,tope=99):
    n=np.zeros(NI,int);g=np.zeros(NI,int);tie=np.zeros(NI,bool)
    for i,s in enumerate(S):
        c=[0]*10;k=0
        for l in s[:tope]:
            c[l]+=1;k+=1;a=sorted(c)
            if a[-1]-a[-2]>=m and (puntos is None or k in puntos):break
        n[i]=k;b=max(c);g[i]=c.index(b);tie[i]=c.count(b)>1
    return n,g,tie
S=seqs(np.arange(NP));res={}
for nom,a in dict(D3=(3,),E11=(99,None,11),tandas=(4,(4,7,12,20),20),E20=(99,None,20)).items():
    n,g,t=regla(S,*a);ok=P[R,g]==mx;res[nom]=(ok,g==ver);print(nom,'votos',n.sum(),'conserva %.2f'%(100*ok.mean()),'errores oficiales',(g!=ver).sum(),'| empates al parar, resueltos por indice de clase',t.sum(),'| maximo de votos',n.max())
for a,b in (('D3','E11'),('tandas','E11'),('tandas','E20')):
    for j,q in enumerate(('panel','oficial')): x,y=res[a][j],res[b][j];print('  pareado',a,b,q,'solo acierta el primero',(x&~y).sum(),'solo el segundo',(y&~x).sum())
c=mx/V;e=(P.argmax(1)!=ver);print('errores oficiales del panel',e.sum(),'en <70 %',(e&(c<.7)).sum())
# el orden por identificador, ¿es como uno al azar? calidad de las personas
q=np.bincount(A,L==T)/200;print('acierto por persona: min %.3f p1 %.3f p5 %.3f mediana %.3f'%(q.min(),*np.quantile(q,[.01,.05,.5])),'| <80 %:',(q<.8).sum())
print('acierto por quintos del identificador',[round(x.mean(),4) for x in np.array_split(q,5)]);r=np.random.default_rng(1);ob=np.corrcoef(np.arange(NP),q)[0,1];print('correlacion id-acierto %.4f, p por permutacion %.4f'%(ob,np.mean([abs(np.corrcoef(r.permutation(NP),q)[0,1])>=abs(ob) for _ in range(2000)])))
h=(L==T).reshape(NP,200).mean(0);print('acierto por cuartos de la posicion en el archivo',[round(x.mean(),4) for x in np.split(h,4)])
