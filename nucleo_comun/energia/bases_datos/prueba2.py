import numpy as np, json, time, sys
N=1<<21
def datos(sem):
    r=np.random.default_rng(sem); t=np.sort(r.random(N)); k=r.beta(1.5,3,N)
    v=r.lognormal(0,1.0,N)*(1+k)*(1+.5*np.sin(20*t)); return t,k,v
def consultas(sem,n):
    r=np.random.default_rng(1000+sem); q=[]
    for _ in range(n):
        a=np.exp(r.uniform(np.log(.01),np.log(.6))); b=np.exp(r.uniform(np.log(.05),0))   # anchuras de los filtros
        t0=r.uniform(0,1-a); k0=r.uniform(0,1-b); q.append((t0,t0+a,k0,k0+b,float(np.exp(r.normal(0,.2)))))
    return q
class Tabla:
    def __init__(s,d,m,orden):
        c0=time.process_time(); t,k,v=d; B=N//m
        if orden=='tiempo': i=None
        elif orden=='azar': i=np.random.default_rng(5).permutation(N)
        else:   # 'dos': franjas de tiempo, y dentro de cada una por clave
            f=max(1,2**int(round(np.log2(B)/2+int(orden[3:])))); f=min(f,B); g=N//f
            i=np.concatenate([j*g+np.argsort(k[j*g:(j+1)*g]) for j in range(f)])
        if i is not None: t,k,v=t[i],k[i],v[i]
        s.t,s.k,s.v=(x.reshape(B,m).copy() for x in (t,k,v)); s.B=B
        c1=time.process_time()
        s.t0,s.t1,s.k0,s.k1,s.s=s.t.min(1),s.t.max(1),s.k.min(1),s.k.max(1),s.v.sum(1)
        s.orden=c1-c0; s.meta=time.process_time()-c1
    def lee(s,j,q):
        t,k=s.t[j],s.k[j]; return (s.v[j]*((t>=q[0])&(t<=q[1])&(k>=q[2])&(k<=q[3]))).sum(1)
    def plan(s,q):
        toca=(s.t1>=q[0])&(s.t0<=q[1])&(s.k1>=q[2])&(s.k0<=q[3])
        dentro=(s.t0>=q[0])&(s.t1<=q[1])&(s.k0>=q[2])&(s.k1<=q[3])
        return toca,dentro
def completa(T,q): return T.lee(slice(None),q).sum(),T.B
def salta(T,q):
    j=np.flatnonzero(T.plan(q)[0]); return T.lee(j,q).sum(),len(j)
def exacta(T,q):
    a,d=T.plan(q); j=np.flatnonzero(a&~d); return T.s[d].sum()+T.lee(j,q).sum(),len(j)
def certifica(T,q,eps=None,umbral=None,greedy=True):
    a,d=T.plan(q); L=T.s[d].sum(); j=np.flatnonzero(a&~d); w=T.s[j]
    if greedy: o=np.argsort(-w); j,w=j[o],w[o]
    R=np.r_[np.cumsum(w[::-1])[::-1],0.]; n=0; lote=1; m=len(j)
    while True:
        U=L+R[n]
        if eps is not None:
            if n==m or U-L<=eps*(U+L): return (2*L*U/(L+U) if L+U>0 else 0.),n
            # minimo seguro de bloques que faltan aunque L crezca lo maximo posible: resto <= 2 eps U/(1+eps)
            p=int(np.argmax(R<=2*eps*U/(1+eps))); p=max(p,n+1)
        else:
            if n==m or L>umbral or U<=umbral: return float(L>umbral),n
            p=n+lote; lote*=2
        p=min(p,m); L+=T.lee(j[n:p],q).sum(); n=p
def optimo_umbral(T,q,u):   # minimo de bloques sabiendo de antemano su contenido
    a,d=T.plan(q); j=np.flatnonzero(a&~d); c=T.lee(j,q); S=T.s[d].sum()+c.sum()
    x=c if S>u else T.s[j]-c; m=S-u if S>u else u-S
    R=np.cumsum(np.sort(x)); return len(j)-int(np.searchsorted(R,m,'right' if S<=u else 'left'))
def mide(f,rep=3):
    m=1e9
    for _ in range(rep):
        c=time.process_time(); r=f(); m=min(m,time.process_time()-c)
    return r,m
M={'salta':lambda T,q,S:salta(T,q),'exacta':lambda T,q,S:exacta(T,q),
 'err1':lambda T,q,S:certifica(T,q,eps=.01),'err5':lambda T,q,S:certifica(T,q,eps=.05),
 'err1_nat':lambda T,q,S:certifica(T,q,eps=.01,greedy=False),'err5_nat':lambda T,q,S:certifica(T,q,eps=.05,greedy=False),
 'umbral':lambda T,q,S:certifica(T,q,umbral=S*q[4]),'umbral_nat':lambda T,q,S:certifica(T,q,umbral=S*q[4],greedy=False)}
if __name__=='__main__':
    sal={}; g=lambda: json.dump(sal,open('resultado2.json','w'),indent=1)
    d=datos(1); Q=consultas(1,30); aj={}
    for m in (64,128,256,512,1024):
        for o in ('dos0','dos1','dos2','dos3'):
            T=Tabla(d,m,o); V=[exacta(T,q)[0] for q in Q]
            for n in M: aj[f'{n}|{m}|{o}']=sum(mide(lambda:M[n](T,q,S),2)[1] for q,S in zip(Q,V))
    eleg={n:min((k for k in aj if k.split('|')[0]==n),key=aj.get) for n in M}
    sal['ajuste_s']=aj; sal['elegido']=eleg; g(); print(eleg,time.process_time(),flush=True)
    F=[]; costes=[]
    for sem in (21,22,23):
        d=datos(sem); Q=consultas(sem,60); Ts={}
        for e in set(eleg.values()):
            _,m,o=e.split('|')
            if (m,o) not in Ts: Ts[m,o]=Tabla(d,int(m),o); costes.append([m,o,Ts[m,o].orden,Ts[m,o].meta])
        for z,q in enumerate(Q):
            Tt=Ts[tuple(eleg['exacta'].split('|')[1:])]; S=exacta(Tt,q)[0]; f={'sem':sem,'x':q[4],'S':S}
            for n in M:
                T=Ts[tuple(eleg[n].split('|')[1:])]; (r,b),c=mide(lambda:M[n](T,q,S))
                ok= abs(r-S)<=1e-9*S+1e-9 if n in('salta','exacta') else (abs(r-S)<=(.01 if '1' in n else .05)*S*(1+1e-9)+1e-9 if 'err' in n else r==float(q[4]<1))
                f[n]=[c,b*T.t.shape[1]/N,bool(ok)]
            T=Ts[tuple(eleg['umbral'].split('|')[1:])]; f['umbral_opt']=optimo_umbral(T,q,S*q[4])*T.t.shape[1]/N
            if z<5: f['completa']=mide(lambda:completa(Tt,q),1)[1]
            F.append(f)
        sal['casos']=F; sal['costes']=costes; g(); print(sem,time.process_time(),flush=True)
    # caso adverso: filas sin ordenar
    T=Tabla(datos(21),1024,'azar'); sal['azar']={n:float(np.mean([M[n](T,q,exacta(T,q)[0])[1]/T.B for q in consultas(21,15)])) for n in ('salta','exacta','err1','err5','umbral')}
    r=np.random.default_rng(0); I=r.integers(0,len(F),(4000,len(F))); res={}
    def comp(a,b,i):
        x=np.array([f[a][i] for f in F]); y=np.array([f[b][i] for f in F]); z=x[I].sum(1)/y[I].sum(1)
        return [round(float(v),4) for v in (x.sum()/y.sum(),*np.quantile(z,[.025,.975]))]
    for a,b in (('exacta','salta'),('err1','exacta'),('err5','exacta'),('umbral','exacta'),('err1','err1_nat'),('err5','err5_nat'),('umbral','umbral_nat')):
        res[f'{a}/{b}']={'cpu':comp(a,b,0),'lecturas':comp(a,b,1),'casos_peor_cpu':sum(f[a][0]>f[b][0] for f in F)}
    res['fallos']={n:sum(not f[n][2] for f in F) for n in M}
    res['ms_medios']={n:1e3*float(np.mean([f[n][0] for f in F])) for n in M}; res['ms_medios']['completa']=1e3*float(np.mean([f['completa'] for f in F if 'completa' in f]))
    res['fraccion_leida']={n:float(np.mean([f[n][1] for f in F])) for n in M}; res['fraccion_leida']['umbral_opt']=float(np.mean([f['umbral_opt'] for f in F]))
    for lo,hi in ((0,.05),(.05,.15),(.15,.3),(.3,9)):
        G=[f for f in F if lo<=abs(np.log(f['x']))<hi]; res[f'umbral dist {lo}-{hi}']=[len(G),sum(f['umbral'][0] for f in G)/sum(f['exacta'][0] for f in G),sum(f['umbral'][1] for f in G)/sum(f['exacta'][1] for f in G)]
    sal['resumen']=res; g(); print(json.dumps(res,indent=1),sal['azar'],costes,time.process_time())
