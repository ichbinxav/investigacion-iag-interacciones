"""Rejilla de calibracion: numero de etiquetas y mezcla de formas por familia (solo metodos del proyecto)."""
import sys,pathlib,random,time,math,json
A=pathlib.Path(__file__).parent;sys.path[:0]=[str(A),str(A/'original')]
from comun import *
import mundos
from calibra import G,PUB,learn,optimize
L=['x?','?x'];S=['?x?'];X=['x']
D2=['x?x','xx?','?xx','xx','?x?x','x?x?']
W=['?x?','?x?x','x?x?','?x?x?','x?x?x','?xx?']
OP=dict(
 una=[(n,L*a+S*b+X*c) for n in(2,3,4) for a,b,c in((1,1,0),(1,1,1),(1,2,1),(1,2,2),(1,3,2),(1,4,3),(2,1,2),(1,2,3))],
 dos=[(n,L*a+S*b+X*c+D2) for n in(2,3,4) for a,b,c in((1,1,1),(1,2,2),(0,2,2),(1,3,3),(0,1,3),(1,1,3))],
 ancha=[(n,w) for n in(2,3,4) for w in(W,W+['?x?x?'],W+['x?','?x','?x?x?x?'],['?x?','?x?x?'],W+['?x?x?x?'],W+['xx','x'],['x?x','?x?x?','?x?x?x?','xx'])],
 perfil=[(n,w) for n in(2,3,4,5) for w in(L,L+X,L*3+X,L*3+S)],
 tarde=[(n,w) for n in(2,3,4) for w in(L,L*2+S,L+X,L*3+S+X,L+S+X)])
for fam in (sys.argv[1].split(",") if __name__=="__main__" else []):
    R=[]
    for n,F in OP[fam]:
        if len(set(F))**n<3:continue
        t=time.time();s=[0]*4;k=24
        try:
            r=random.Random(5)
            for j,m in enumerate([3]*5+[4]*5+[5]*5+[6]*5+[7]*4):
                for _ in range(20000):
                    p=mundos.crudo(r,fam,m,dict(n=n,formas=F))
                    if p and len(minimiza(p))==m:break
                else:raise ValueError('sin mundos')
                q=lambda w,p=p:salida(p,w)
                c,_=optimize(G,n,q,walk=True);a,_=learn(G,n,q,budget=20000)
                for i,x in enumerate((c['queries'],a['queries'],c['outputs'],c['inputs'])):s[i]+=x
        except ValueError as e:continue
        v=(s[0]/k,s[1]/k,s[2]/s[0]);e=sum(abs(math.log(a/b)) for a,b in zip(v,PUB[fam]))
        R.append((round(e,3),n,F,[round(x,1) for x in v],round(s[3]/s[0],2)))
        if time.time()-t>25:print('lento',n,F,flush=True)
    R.sort(key=lambda z:z[0])
    print(fam,PUB[fam])
    for z in R[:6]:print('  ',z,flush=True)
