# mínimo y cascada con otros primeros niveles y norma de 1 byte
import sys,json,time; sys.dont_write_bytecode=True
P='../buscadores/'; src=open(P+'prueba.py').read(); g={'__name__':'x'}; exec(src,g)
s2=src.replace("rx=np.sqrt((Xp[:,l:]**2).sum(1))[None]","rx=np.sqrt((Xp[:,l:]**2).sum(1))[None]; pr=max(rx.max()/255,1e-12); rx=pr*np.round(rx/pr); er=pr/2+1e-9 if l<d else 0")
s2=s2.replace("+(rq-rx)**2-1e-7","+np.maximum(abs(rq-rx)-er,0)**2-1e-7").replace("+(rq+rx)**2+1e-7","+(rq+rx+er)**2+1e-7").replace("+(4 if l<d else 0); c.append","+(1 if l<d else 0); c.append")
assert s2.count('er')>src.count('er') and '(1 if l<d else 0); c.append' in s2
h={'__name__':'x'}; exec(s2,h); np=g['np']; nom=sys.argv[1]; t=time.time()
X,QA,QE,QC=g['datos'](nom); V=np.linalg.svd(np.cov(X.T))[0]; d=X.shape[1]; out={}
nq=300 if nom=='digitos' else 60
for nb,G in ((4,g),(1,h)):
    op={}
    for a in (2,4,6,8):
        niv=[a]+[l for l in (4,8,16,32,64,128) if a<l<=d]; op[a]=(G['cascada'](X,QA[:20],V,niv,1,True)[1].mean(),niv)
    for a in {8,min(op,key=lambda z:op[z][0])}:
        S,c,m=G['cascada'](X,QE[:nq],V,op[a][1],1,True,True); D=g['d2'](QE[:nq],X); T=g['topk'](D)
        f=sum(not np.allclose(np.sort(D[i,x]),np.sort(D[i,y])) for i,(x,y) in enumerate(zip(S,T)))
        out[f'norma{nb}B_desde{a}']=dict(bytes=c.mean(),minimo=m.mean(),fijo_nivel1=len(X)*(a+nb),fallos=f,n=nq); print(nom,nb,a,out[f'norma{nb}B_desde{a}'],round(time.time()-t,1),flush=True)
        json.dump(out,open(f'p1_{nom}.json','w'),indent=1,default=float)
