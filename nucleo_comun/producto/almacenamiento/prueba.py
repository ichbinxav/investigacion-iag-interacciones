import numpy as np, json, time, math
B=28  # ranuras de tiempo por periodo T de referencia
def sim(n,k,lam,modo,P,sem,S=60000,per=24,tipo="indep"):
    g=np.random.default_rng([sem,n,k,P,"ABC".index(modo)]); r=n-k+1
    W=None
    if tipo=="hetero": W=np.flatnonzero(g.random(S*n)<.05)      # 5 % de fragmentos fallan 10 veces mas
    bad=np.zeros(S*n,bool); cnt=np.zeros(S,np.int16); off=np.arange(S)%P
    pos=[int(j*P/n) for j in range(n)]; lect=0; perd=0; cal=2*P
    porpos={}
    for j,p in enumerate(pos): porpos.setdefault(p,[]).append(j)
    grupos=[np.flatnonzero(off==o) for o in range(P)]
    M=bad.reshape(S,n); p=lam/B; tot=cal+per*B
    for t in range(tot):
        idx=g.integers(0,S*n,g.poisson(p*S*n))
        if W is not None: idx=np.concatenate([idx,W[g.integers(0,W.size,g.poisson(9*p*W.size))]])
        if tipo=="golpe":                                       # ademas, golpes que dañan cada fragmento con prob. 0,4
            s=g.integers(0,S,g.poisson(.002/B*S)); q=g.random((s.size,n))<.4
            idx=np.concatenate([idx,(s[:,None]*n+np.arange(n))[q]])
        idx=np.unique(idx); idx=idx[~bad[idx]]; bad[idx]=True
        np.add.at(cnt,idx//n,1)
        L=np.unique(idx//n); L=L[cnt[L]>=r]
        M[L]=False; cnt[L]=0; m=t>=cal; perd+=m*L.size          # perdida: se cuenta y se repone
        if modo=="A":
            q=grupos[t%P]; lect+=m*q.size*n; M[q]=False; cnt[q]=0
        else:
            for j in porpos.get(t%P,()):
                lect+=m*S; q=np.flatnonzero(M[:,j])
                if modo=="C": lect+=m*q.size*(n-1); M[q]=False; cnt[q]=0
                else: lect+=m*q.size*k; M[q,j]=False; cnt[q]-=1
    return perd,lect/(S*per*n)
def razon(a,b):
    x=b/a; e=1.96*math.sqrt(1/max(a,1)+1/max(b,1)); return [round(v,3) for v in (x,x*math.exp(-e),x*math.exp(e))]
if __name__=="__main__":
    t0=time.time(); f=open("resultados.jsonl","w")
    for nom,n,k,lam,tipo in [("4+1",5,4,.03,"indep"),("3 copias",3,1,.09,"indep"),("4+2",6,4,.05,"indep"),("10+4",14,10,.06,"indep"),("10+4 hetero",14,10,.045,"hetero"),("10+4 golpes",14,10,.045,"golpe")]:
        a=sim(n,k,lam,"A",B,1,tipo=tipo); aj={}; mejor=B
        for P in (30,32,34,36,38,40):
            aj[P]=sim(n,k,lam,"C",P,1,tipo=tipo)
            if aj[P][0]<=a[0]: mejor=P
            else: break
        R={x:[0,0.] for x in "ABCD"}
        for s in range(101,105):
            for x,m,P in (("A","A",B),("B","B",B),("C","C",B),("D","C",mejor)):
                u=sim(n,k,lam,m,P,s,tipo=tipo); R[x][0]+=u[0]; R[x][1]+=u[1]/4
        o=dict(caso=nom,ajusteA=a,ajuste=aj,periodo_D=mejor/B,examen=R,perd_vs_A={x:razon(R["A"][0],R[x][0]) for x in "BCD"},lect_vs_A={x:round(R[x][1]/R["A"][1],4) for x in "BCD"},s=round(time.time()-t0,1))
        o["exito_D"]=bool(o["perd_vs_A"]["D"][2]<=1.10 and o["lect_vs_A"]["D"]<=.9)
        f.write(json.dumps(o)+"\n"); f.flush(); print(o,flush=True)
        if time.time()-t0>28: print("corte por tiempo"); break
