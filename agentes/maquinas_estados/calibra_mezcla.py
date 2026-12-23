"""Segunda rejilla: numero de etiquetas variable entre programas."""
import sys,pathlib,random,math
A=pathlib.Path(__file__).parent;sys.path[:0]=[str(A),str(A/'original')]
from calibra_red import L,S,X,D2,W
from comun import *
import mundos
from calibra import G,PUB,learn,optimize
OP=dict(una=[(N,f) for N in([2,3],[2,3,4],[3]) for f in(L+S,L+S*2,L+S+X,S)],
 dos=[(N,f) for N in([2,3],[2,3,4],[3]) for f in(L+S+D2,S*2+D2,L+S+X+D2,S*2+X+D2)],
 perfil=[(N,f) for N in([3,4],[2,3,4],[3,4,5],[2,4]) for f in(L,L*3+X,L*5+S)],
 tarde=[(N,f) for N in([2,3],[2,3,4],[3]) for f in(L,L*5+S,L*3+S)],
 ancha=[(N,f) for N in([2,3],[3],[2,3,4]) for f in(W,W+['xx','x'],['x?x','?x?x?','?xx?','xx'],['x?x','?x?','?x?x','x?x?','xx?x'])])
for fam in sys.argv[1].split(','):
    R=[]
    for N,F in OP[fam]:
        s=[0]*4;r=random.Random(5);k=30
        for j,m in enumerate([3]*6+[4]*7+[5]*6+[6]*6+[7]*5):
            n=N[j%len(N)]
            for _ in range(20000):
                p=mundos.crudo(r,fam,m,dict(n=n,formas=F))
                if p and len(minimiza(p))==m:break
            else:break
            q=lambda w,p=p:salida(p,w)
            c,_=optimize(G,n,q,walk=True);a,_=learn(G,n,q,budget=20000)
            for i,x in enumerate((c['queries'],a['queries'],c['outputs'],c['inputs'])):s[i]+=x
        else:
            v=(s[0]/k,s[1]/k,s[2]/s[0]);R.append((round(sum(abs(math.log(a/b)) for a,b in zip(v,PUB[fam])),3),N,F,[round(x,1) for x in v],round(s[3]/s[0],2)))
    R.sort(key=lambda z:z[0]);print(fam,PUB[fam])
    for z in R[:4]:print('  ',z,flush=True)
