"""¿Puede un error propio e irrepetible de cada reparto explicar el resto? Se acota con grupos no tocados. Solo lectura."""
import sys,io,contextlib,os,numpy as np
A=os.path.abspath('../compresion_bits/analiza.py');src=open(A).read().replace("open('resultados.txt','w')","io.StringIO()").split("p_('\\n== 3.")[0].replace('os.path.abspath(__file__)','A')
with contextlib.redirect_stdout(io.StringIO()):exec(src)
S_=S;out={}
for a,b in itertools.combinations(S,2):
    pa,pb=bd[a],bd[b];toc={k for k in G if any((pa[n]!=pb[n]).any() for n in G[k])}
    ks=[k for k in S[a] if k in S[b] and k[0] not in toc and abs(k[1])==1]
    x=np.array([S[a][k][0].mean() for k in ks]);y=np.array([S[b][k][0].mean() for k in ks]);X=np.c_[x,np.ones(len(x))];(r,c),*_=np.linalg.lstsq(X,y,rcond=None);e=y-X@[r,c];sd=float(np.sqrt((e**2).sum()/(len(x)-2)));se=sd/np.sqrt(len(x))*np.sqrt(1+x.mean()**2/x.var())
    out[a,b]=sd;print(f'{a}->{b} n {len(x)} pendiente {r:.3f} corte {c:+.5f} (ee {se:.5f}) residuo sd {sd:.5f} -> sd propia <= {sd/2**.5:.5f}; rms suelta {np.sqrt((x**2).mean()):.4f}',flush=True)
# simulacion: sueltas reales como efecto verdadero, error propio s en cada configuracion (e0 de la base compartido); se elige con la mochila exacta
def dp(op,tope,U=2048):
    ks=sorted(op);O={k:[(0,0.,0)]+op[k] for k in ks};mn={k:min(b for *_,b in O[k])//U for k in ks};cap=tope//U-sum(mn.values());cap=min(cap,sum(max(b for *_,b in O[k])//U-mn[k] for k in ks));f=np.zeros(cap+1);el=[]
    for k in ks:
        g=np.full(cap+1,np.inf);c=np.zeros(cap+1,int)
        for i,(a,d,b) in enumerate(O[k]):
            q=b//U-mn[k]
            if q>cap:continue
            h=np.full(cap+1,np.inf);h[q:]=f[:cap+1-q]+d;z=h<g-1e-15;g[z]=h[z];c[z]=i
        f=g;el.append(c)
    r=int(np.argmin(f));ch={}
    for k,c in zip(ks[::-1],el[::-1]):
        i=c[r];a,d,b=O[k][i];r-=b//U-mn[k]
        if a:ch[k]=a
    return ch
CAP=185236167-nb(PART);P=S['partida'];rng=np.random.default_rng(5)
for dd,nom in(((-1,1),'+-1'),((-2,-1,1,2,3),'varios')):
  for s in(.0003,.0006,.001,.0015,.002):
    R_=[]
    for _ in range(40):
        e0=rng.normal(0,s);T={(k,d):float(P[k,d][0].mean()) for k in G for d in dd if (k,d) in P};M_={q:v+rng.normal(0,s)-e0 for q,v in T.items()}
        ch=dp({k:[(d,M_[k,d],P[k,d][1]) for d in dd if (k,d) in M_] for k in G},CAP);R_.append(sum(T[q] for q in ch.items())+rng.normal(0,s)-e0-sum(M_[q] for q in ch.items()))
    print(nom,'sd propia',s,'resto falso medio %.4f, percentil 97,5 %.4f (observado 0,044 y 0,056)'%(np.mean(R_),np.quantile(R_,.975)),flush=True)
