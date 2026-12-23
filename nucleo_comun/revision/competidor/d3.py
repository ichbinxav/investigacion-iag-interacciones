from ls import *; import time
nom=sys.argv[1]; ad=B.app(nom); D,_=B.reparto(nom,ad); t0=time.time(); L=caminos(ad,D,10 if nom=='votos' else 99); print(time.time()-t0)
LAM=dict(votos=[60,120,200,400],documentos=[3e3,6e3,12e3,2e4,4e4],selector=[3e3,6e3,12e3,2e4,4e4])[nom]
g=np.random.default_rng(10).permutation(len(L))%2; mod={}
for lam in LAM:
    C=[];F=[]
    for k in range(2):
        A=[l for l,z in zip(L,g) if z!=k]; m=LS(lam).fit(A,mod.get(k)); mod[k]=m.p; c,f=m.aplica([l for l,z in zip(L,g) if z==k]); C.append(c);F.append(f)
    C=np.concatenate(C);F=np.concatenate(F); print(nom,lam,f'{C.mean():.2f} {100*F.mean():.2f}% {time.time()-t0:.0f}s',flush=True)
