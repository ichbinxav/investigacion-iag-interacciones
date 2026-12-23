# ¿Estorba el tercer ahorro por la correccion por 576 ajustes? Se repite la prueba de mezcla con a=4 y se separa la causa.
import re, time, json, numpy as np
src=open('../mezcla/digitos.py').read(); pre=src.split("out=open(")[0]; exec(pre)
t0=time.time(); F=open('tercero.jsonl','w'); a=4; filas=[]
for s in range(20):
    p=np.random.default_rng(100+s).permutation(len(y)); tr,ca,ex=p[:600],p[600:1200],p[1200:]; G={}; o=orden(X0[tr],Y[tr])
    for b in (1,2,3,4):
        q=np.floor(X0/2**(4-b))/(2**b-1)
        for i,k in enumerate(KS):
            Z=np.c_[q[:,o[:k]],np.ones(len(y))]; T=Z[tr]; sc=Z@np.linalg.solve(T.T@T+.5*np.eye(k+1),T.T@Y[tr]); u=np.sort(sc,1); G[b,i]=(sc.argmax(1),u[:,-1]-u[:,-2])
    Z=np.c_[np.floor(X0)/15,np.ones(len(y))]; T=Z[tr]; ref=(Z@np.linalg.solve(T.T@T+.5*np.eye(65),T.T@Y[tr])).argmax(1)==y
    def corre(b,i,t,I):
        pr=G[b,i][0][I].copy(); n=np.full(len(I),KS[i])
        if t is not None:
            for j in range(i-1,-1,-1):
                h=G[b,j][1][I]>=t; pr[h]=G[b,j][0][I][h]; n[h]=KS[j]
        return n, ref[I]&(pr!=y[I])
    f={}
    cs=[(b,i,t)+tuple(z for z in corre(b,i,t,ca)) for b in (1,2,3,4) for i in range(12) for t in [None]+TH]
    for nom,bs,M in (('LP_144',(4,),144),('LBP_576',(1,2,3,4),576),('LBP_como_144',(1,2,3,4),144),('LP_576',(4,),576)):
        best=(1.,None)
        for b,i,t,n,e in cs:
            if b in bs and ub(int(e.sum()),600,D/M)<=R:
                c=n.mean()*(a+b+(t is not None))/(64*(a+4))
                if c<best[0]: best=(c,(b,i,t))
        if best[1] is None: f[nom]=(1.,0.); continue
        b,i,t=best[1]; n,e=corre(b,i,t,ex); f[nom]=(float(n.mean()*(a+b+(t is not None))/(64*(a+4))),float(e.mean()))
    filas.append(f); F.write(json.dumps(f)+'\n'); F.flush()
    if time.time()-t0>26: print('PARADO en',s+1); break
for k in filas[0]: print(k,'coste medio',round(np.mean([f[k][0] for f in filas]),4),'fallo medio',round(np.mean([f[k][1] for f in filas]),4),'peor que LP_144 en',sum(f[k][0]>f['LP_144'][0]+1e-9 for f in filas),'mejor en',sum(f[k][0]<f['LP_144'][0]-1e-9 for f in filas))
print('repartos',len(filas),'segundos',round(time.time()-t0,1))
