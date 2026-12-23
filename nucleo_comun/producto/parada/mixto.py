import json, random, re, time
src=open('prueba.py').read().split("out={}")[0]; exec(src)
def mixto(S,K,c,beta,lam=1.0):
    n=len(c); cad=[-1]*n; est=[0]*n; ult=[-1]*n; val=[0]*n; res=list(c); Q=F=Y=L=0; prev=1
    for t,x in enumerate(S):
        pend=[]
        while True:
            U=[i for i in range(n) if cad[i]<t]
            p=K-sum(1 for i in range(n) if cad[i]>=t and est[i]); q=n-K+1-sum(1 for i in range(n) if cad[i]>=t and not est[i])
            if p<=0 or q<=0: v=p<=0; break
            sg=1 if prev else -1
            nota=lambda i:(INF if ult[i]<0 else sg*val[i]*lam**(t-ult[i]))/c[i]
            i=max(U,key=nota)
            if res[i]>0 and beta and F<=beta*Y+n: F+=c[i]       # lectura libre
            else:
                y=min(res[j] for j in U)
                if y>0:
                    for j in U: res[j]-=y
                    pend.append((y,p,q)); Y+=y*len(U)
                i=max([j for j in U if res[j]==0],key=nota)
            est[i]=int(x[i]>=1); cad[i]=t+margen(x[i]); ult[i]=t; val[i]=x[i]; res[i]=c[i]; Q+=c[i]
        prev=v; L+=sum(y*(p if v else q) for y,p,q in pend)
    return Q,L
fallos=0;N=0
for k in range(300,420):
    r=random.Random(k); n=r.choice([2,3]); K=r.randint(1,n); c=[r.choice([1,2,3]) for _ in range(n)]; S=senal(r,n,7,3,.6); o=optimo(S,K,c); M=max(K,n-K+1)
    for b in (0,1,3):
        Q,L=mixto(S,K,c,b); N+=1; fallos+= not(L<=o<=Q<=(1+b)*M*L+n+max(c))
print('pequenos',N,'fallos',fallos,flush=True); out=dict(pruebas=N,fallos=fallos)
for pe in (0.,.9):
  te=[senal(random.Random(s),8,1500,20,pe) for s in range(200,210)]
  for K in (1,4):
    f={'libre':sum(corre(S,K,[1]*8,1,'libre')[0] for S in te),'propia':sum(corre(S,K,[1]*8,1,'propia')[0] for S in te)}
    for b in (0,1,3):
        R=[mixto(S,K,[1]*8,b) for S in te]; f[f'beta{b}']=(sum(a[0] for a in R),sum(a[1] for a in R))
    out[f'persist{pe}_K{K}']=f; print(pe,K,f,flush=True); json.dump(out,open('mixto.json','w'),indent=1)
