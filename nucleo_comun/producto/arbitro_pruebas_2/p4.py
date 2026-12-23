import numpy as np,json,time; from scipy.stats import beta; from sklearn.datasets import load_digits,load_sample_images
t0=time.time(); N=128;C=.2;RU=.02;DER=.04; s=open('../video/prueba.py').read(); exec(s[s.index('dig=load_digits'):s.index('MENU=')])
Ks=(8,16,32)
def bl(w,k): return w.reshape(N//k,k,N//k,k).mean((1,3))
def corre(sem,n,tipo,ids):
    r=np.random.default_rng(sem); S={(k,g):np.zeros(n) for k in Ks for g in (0,1)}
    for i in range(n):
        bg,v=escena(r,tipo,ids); z=[v+r.normal(0,RU,v.shape) for _ in (0,1)]
        for k in Ks:
            b=bl(bg,k); y=[bl(w,k) for w in z]
            for g in (0,1): S[k,g][i]=np.minimum(*[abs(a-b*(np.median(a/b) if g else 1)) for a in y]).max()
    return S
V=corre(900,700,'vacio',AJ); um={q:float(v.max()*1.1) for q,v in V.items()}; out={'umbral':{str(q):u for q,u in um.items()}}
for h,t in enumerate(('min8','bandas','digito','vacio')):
    S=corre(950+h,700,t,EX); out[t]={f'suma{k}_{"luz" if g else "sin"}':dict(conv=(N//k)**2/20,pct=round(100*float((S[k,g]>um[k,g]).mean() if t=='vacio' else (S[k,g]<=um[k,g]).mean()),2)) for k,g in S}
    print(t,out[t],round(time.time()-t0,1),flush=True); json.dump(out,open('p4.json','w'),indent=1)
