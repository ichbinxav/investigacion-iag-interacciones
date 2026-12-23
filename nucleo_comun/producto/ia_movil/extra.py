"""Exploratorio, después del examen. (1) la palabra que supera tau; (2) capa entera en 4 bits por bloques de 32; (3) caso pequeño del Teorema 1."""
import sys,json,itertools,numpy as np
O=sys.argv[1]; z=np.load(O+'/d.npz'); G=np.load(O+'/pares0.0.npy'); m=z['meta']; out={}
k=G[:,0].astype(int); ex=np.where(m[k,1]>=4)[0]; tau=G[m[k,1]<4,2].max(); i=ex[np.argmax(G[ex,2])]
W=z['Wi']; S=z['S']; H=z['Hi']; hs=z['hs']; j=ex[::25]; X=(H[k[j]]*hs[k[j]][:,None]).astype('f4'); best=np.full(len(j),-1e30); g=np.zeros(len(j),int); g8=g.copy(); b8=best.copy()
for a in range(0,len(W),8192):
    w=W[a:a+8192].astype('f4')*S[a:a+8192][:,None]; b=w.reshape(len(w),28,32); s=np.abs(b).max(2,keepdims=True)/7+1e-12
    for q,(bb,gg) in ((np.round(b/s)*s,(best,g)),(b,(b8,g8))):
        y=q.reshape(len(w),896)@X.T; r=y.argmax(0); v=y[r,np.arange(len(j))]; u=v>bb; bb[u]=v[u]; gg[u]=(r+a)[u]
out['4bits_bloque32']=dict(palabras=len(j),iguales=float((g==G[j,1]).mean()),control_8bits=float((g8==G[j,1]).mean()),bytes_rel=(448+28*2)/900)
out['palabra_que_falla']=dict(tau_necesario=float(G[i,2]),tau=float(tau),respuesta=int(m[k[i],0]),puesto_en_resumen=int(G[i,3]))
rng=np.random.default_rng(0); mal=0; peor=0      # fuerza bruta: conjunto mínimo de filas que certifica frente a la regla
for _ in range(3000):
    n=6; ap=rng.normal(size=n); r=rng.uniform(.05,1.5,n); s=ap+r*rng.uniform(-1,1,n); w=s.argmax(); Us=ap+r; Lo=ap-r
    def vale(T): lw=s[w] if w in T else Lo[w]; return all((s[q] if q in T else Us[q])<=lw for q in range(n) if q!=w)
    mn=min(len(T) for c in range(n+1) for T in itertools.combinations(range(n),c) if vale(T)); cota=sum(Us[q]>s[w] for q in range(n) if q!=w)
    b=-9e9; ab=0
    for q in np.argsort(-Us):
        if b>=Us[q]: break
        b=max(b,s[q]); ab+=1
    mal+=not(cota<=mn<=ab<=cota+1 and b==s[w]); peor=max(peor,ab-mn)
out['teorema1']=dict(casos=3000,violaciones=mal,exceso_max=int(peor)); print(json.dumps(out,indent=1)); json.dump(out,open('extra.json','w'),indent=1)
