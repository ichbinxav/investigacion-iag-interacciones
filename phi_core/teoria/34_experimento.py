"""34: dos lenguajes distintos sobre piezas {0..15}->{0..15}. A (aritmetica) da la leccion, B (bits) la aprende."""
import numpy as np, sys, time
t0=time.time(); X=np.arange(16,dtype=np.uint8); TA,TB=int(sys.argv[1]),int(sys.argv[2]); rng=np.random.default_rng(34)
P=16**np.arange(16,dtype=np.uint64)
def clave(T): return (T.astype(np.uint64)*P).sum(1,dtype=np.uint64)
def lenguaje(bins,uns,tope,exc=True):
    "todas las funciones de coste <= tope con su coste minimo. x=3, constante=7, binaria=3+a+b, unaria=3+a, excepcion=11+a"
    niv={}; vis=np.zeros(0,np.uint64)
    for L in range(3,tope+1):
        C=[]
        if L==3: C.append(X[None])
        if L==7: C.append(np.repeat(np.arange(16,dtype=np.uint8)[:,None],16,1))
        if L-3 in niv: C+=[u(niv[L-3])&15 for u in uns]
        if exc and L-11 in niv:
            T=niv[L-11]
            for x in range(16):
                for y in range(16): Q=T.copy(); Q[:,x]=y; C.append(Q)
        for a in niv:
            b=L-3-a
            if b in niv:
                for i in range(0,len(niv[a]),256):
                    U=niv[a][i:i+256,None,:]; V=niv[b][None]
                    C+=[(o(U,V)&15).reshape(-1,16) for o in bins]
        if not C: continue
        C=np.concatenate(C); k,i=np.unique(clave(C),return_index=True); m=~np.isin(k,vis)
        if m.any(): niv[L]=C[i[m]]; vis=np.concatenate([vis,k[m]])
    T=np.concatenate(list(niv.values())); K=np.concatenate([np.full(len(v),l) for l,v in niv.items()]); return T,K
ar=[lambda a,b:a+b,lambda a,b:a-b,lambda a,b:a*b]; A,KA=lenguaje(ar,[],TA)
lisa=dict(zip(*[v.tolist() for v in (lambda T,K:(clave(T),K))(*lenguaje(ar,[],TA,False))]))   # coste sin usar excepciones
B,KB=lenguaje([lambda a,b:a^b,lambda a,b:a&b,lambda a,b:a|b],[lambda a:a<<1,lambda a:a>>1],TB)
print('A',len(A),'B',len(B),'funciones',round(time.time()-t0,1),'s',flush=True)
kA=clave(A); kB=clave(B); dB=dict(zip(kB.tolist(),KB.tolist())); dA=dict(zip(kA.tolist(),KA.tolist()))
bit=(1<<np.arange(16)); cuenta=np.array([bin(i).count('1') for i in range(65536)])
def minimo(D):
    "conjunto minimo EXACTO que corta todas las mascaras D (puntos donde el rival difiere)"
    z=np.zeros(65536,bool); z[D]=True
    for i in range(16):
        q=z.reshape(-1,2,1<<i); q[:,1]|=q[:,0]            # z[M]: algun rival difiere solo dentro de M
    ok=~z[65535-np.arange(65536)]; c=np.where(ok,cuenta,99); m=c.min(); return int(rng.choice(np.flatnonzero(c==m))),int(m)
grupo=sys.argv[4]; vale=lambda k,v: v<=TA-12 and ((lisa.get(k)==v)==(grupo=='lisas'))
com=[(k,v,dB[k]) for k,v in dA.items() if k in dB and vale(k,v)]
print('grupo',grupo,'piezas comunes',len(com)); com=[com[i] for i in rng.permutation(len(com))[:int(sys.argv[3])]]
MM=list(range(0,13)); tam={m:[] for m in MM}; ex={m:[] for m in MM}; az={m:[] for m in MM}; viol=0; nec=[]; dial=[]; sello={b:[] for b in (0,8,16,24,32)}; falso={b:0 for b in sello}
mas=rng.integers(0,2,(32,64),dtype=np.uint8)
def bits(T): return np.unpackbits(T[:,:,None],axis=2)[:,:,4:].reshape(len(T),64)
hB=(bits(B).astype(np.uint8)@mas.T)&1
for k,a,b in com:
    f=A[np.flatnonzero(kA==k)[0]]
    DA=((A!=f)@bit); DB=((B!=f)@bit); r=(DB>0)&(KB<=b); RB=DB[r]
    # margen que de verdad pide B: el rival mas caro para A de los que B prefiere (o empata)
    kr=np.array([dA.get(q,99) for q in kB[r].tolist()]); pide=int(kr.max()-a) if len(kr) else -1; nec.append(pide)
    for m in MM:
        S,c=minimo(DA[(DA>0)&(KA<=a+m)]); e=bool(((RB&S)!=0).all()); tam[m].append(c); ex[m].append(e)
        if m>=pide and not e: viol+=1
        s=int(bit[rng.permutation(16)[:c]].sum()); az[m].append(bool(((RB&s)!=0).all()))
        if m==0: S0=S
    # dialogo: B ensena su hipotesis (la mas corta que cuadra), A contesta con un punto donde falla
    S=S0; n=0; o=np.argsort(KB[r],kind='stable'); Ro=RB[o]
    while True:
        v=np.flatnonzero((Ro&S)==0)
        if not len(v): break
        d=int(Ro[v[0]]); S|=int(rng.choice([1<<i for i in range(16) if d>>i&1])); n+=1
    dial.append((bin(S).count('1'),n))
    hf=(bits(f[None])@mas.T)&1; viv=(RB&S0)==0; hr=hB[r][viv]
    for q in sello: sello[q].append(not (hr[:,:q]==hf[:,:q]).all(1).any())
print('violaciones del teorema 1:',viol,'de',len(com)*len(MM)); nec=np.array(nec)
print('margen que pide B: mediana',np.median(nec),' <=0:',np.mean(nec<=0).round(3),' >=11 (o fuera de A):',np.mean(nec>=11).round(3))
print('margen | ejemplos | B aprende | azar igual tamano')
for m in MM: print(f'{m:3d} {np.mean(tam[m]):6.2f} {np.mean(ex[m]):6.3f} {np.mean(az[m]):6.3f}')
d=np.array(dial); print('dialogo: ejemplos totales',d[:,0].mean().round(2),'max',d[:,0].max(),'replicas',d[:,1].mean().round(2),'(exito 1 por construccion)')
print('leccion margen 0 + sello de q bits: ',{q:round(float(np.mean(v)),3) for q,v in sello.items()})
# piezas que B no tiene (hasta su tope): cuantas veces cree haber aprendido
sin=[k for k,v in dA.items() if k not in dB and vale(k,v)]; sin=[sin[i] for i in rng.permutation(len(sin))[:int(sys.argv[3])]]; F={q:0 for q in sello}
for k in sin:
    f=A[np.flatnonzero(kA==k)[0]]; a=dA[k]; DA=((A!=f)@bit); S,_=minimo(DA[(DA>0)&(KA<=a)]); viv=(((B!=f)@bit)&S)==0; hf=(bits(f[None])@mas.T)&1
    for q in F: F[q]+=bool((hB[viv][:,:q]==hf[:,:q]).all(1).any())
print('piezas que B no puede escribir:',len(sin),' B acepta una falsa con sello q:',{q:round(v/max(1,len(sin)),3) for q,v in F.items()}); print(round(time.time()-t0,1),'s')
