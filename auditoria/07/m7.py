"""Parte 07: semillas nuevas y rivales que faltaban. Importa las funciones de los originales sin ejecutar sus bucles."""
import sys, re, random, numpy as np, math
D='phi/memoria_economia/'
def trozo(f,hasta):
    t=open(D+f).read(); g={}; exec(compile(t[:t.index(hasta)],f,'exec'),g); return g
q=sys.argv[1]
if q=='cache':
    g=trozo('11_caches.py','for tipo in ("moneda"')
    for tipo in ('moneda','zipf','deriva'):
        R=[]
        for s in range(100,104):
            T=g['traza'](s,tipo); R.append([g['segunda'](40)(T)[2],g['lru'](440)(T)[2],g['lru'](40)(T)[2],0,g['segunda'](40,400)(T)[1],g['completa'](T)[2]])
        print(tipo,'2a vez+LRU40 / LRU440 / LRU40 / LFU440 / entradas 2a / completa',np.mean(R,0).round(0),'LRU440 gana en',sum(r[1]<r[0] for r in R),'de 4',flush=True)
if q=='gd':
    g=trozo('12_criterios_cache.py','CR=[(a,b,g)'); CR=[(a,b,c) for a in (0,1) for b in (0,1) for c in (0,.5,1,2)]
    for der in (False,True):
        R=[]
        for s in range(200,202):
            E,T=g['traza'](s,4000,der),g['traza'](s+500,16000,der); ent=[g['corre'](E,c) for c in CR]; j=min(range(16),key=ent.__getitem__); l=g['lru'](T); R.append([100*(g['corre'](T,CR[j])/l-1),100*(g['gdsf'](T)/l-1)])
        print('deriva' if der else 'estable','elegido, GreedyDual (% frente a LRU) por semilla:',np.round(R,1).tolist())
if q=='bic':
    g=trozo('07_recurrencias.py','print("== A.'); t=open(D+'07_recurrencias.py').read(); a=t.index('def pencil'); b=t.index('t0=time.time()'); exec(compile(t[a:b],'x','exec'),g)
    def elige(y,c,K=4):
        N=len(y); m=None
        for k in range(1,min(K,(N-1)//2)+1):
            z,_=g['pencil'](y,k); e=y-g['pred'](z,g['ajusta'](y,z),np.arange(N)); s=N*np.log(np.mean(e**2)+1e-26)
            if c=='bic': s+=2*k*np.log(N)
            else: s+=(2*k+1)*2*N/max(N-2*k-2,.5)          # AICc
            if c=='ebic': s+=0
            if m is None or s<m[0]: m=(s,k,z)
        return m[1],m[2]
    def freno(y,K=4):                                     # sube de k solo si la mejora supera a un umbral F prudente, k de menos a mas
        from scipy.stats import f as F
        N=len(y); r=[]
        for k in range(1,min(K,(N-1)//2)+1): z,_=g['pencil'](y,k); e=y-g['pred'](z,g['ajusta'](y,z),np.arange(N)); r.append(((e**2).sum()+1e-26,z))
        for k in range(1,len(r)):
            gl=N-2*(k+1)
            if gl<1 or all(((r[k-1][0]-r[j][0])/(2*(j-k+1)))/(r[j][0]/max(1,N-2*(j+1)))<F.ppf(1-.01/len(r),2*(j-k+1),max(1,N-2*(j+1))) for j in range(k,len(r)) if N-2*(j+1)>=1): return k,r[k-1][1]
        return len(r),r[-1][1]
    for N in (8,16,32,64):
        for ver in (1,2,3):
            G=np.random.default_rng([777,N,ver]); ok={'bic':0,'aicc':0,'F':0}; er={k:[] for k in ok}; M=150
            for _ in range(M):
                a,u=g['casoR'](G,ver); tt=np.arange(N); T=np.arange(N,N+10); lim=g['pred'](a,u,tt); y=lim+1e-2*np.sqrt(np.mean(lim**2))*G.normal(size=N); v=g['pred'](a,u,T); esc=np.sqrt(np.mean(np.r_[lim,v]**2))
                for n in ok:
                    k,z=freno(y) if n=='F' else elige(y,n); ok[n]+=k==ver; er[n].append(np.sqrt(np.mean((g['pred'](z,g['ajusta'](y,z),T)-v)**2))/esc)
            print(f'N={N} componentes reales={ver} ruido 1 %:',{n:f"{100*ok[n]/M:.0f} % acierta, error {np.median(er[n]):.4f}" for n in ok})
if q=='cert':
    g=trozo('09_certificado.py','print("documento: consultas'); suf=g['suf_np']
    for forma in ('cota informativa','cota igual para todos'):
        gp=np.random.default_rng(99); 
        def datos(G,N):
            x,y,d,B=g['datos'](G,N); 
            if forma!='cota informativa': d=d/B*2.; B=np.full(N,2.)
            return x,y,d,B
        X,Y,DD,_=datos(gp,200000); P=suf(X,Y,DD)/2e5; rec=P.max()-P.min(); R=[]
        for s in range(100):
            G=np.random.default_rng(50000+s); x,y,d,B=datos(G,400); C=suf(x,y,d); A=g['usa'](x,y); tz=[]; n,_,_,w=g['cert'](A,d,B,'adaptativo',traza=tz); i=G.permutation(400)[:100]
            L=lambda j:(P[j]-P.min())/rec*100
            # rival: 100 al azar repartidos por casillas y modelo sencillo del beneficio (plano en x,y)
            M=np.c_[np.ones(100),x[i],y[i]]; c=np.linalg.lstsq(M,d[i],rcond=None)[0]; dd=c[0]+c[1]*x+c[2]*y
            R.append([L(np.argmin(C)),L(tz[min(100,len(tz))-1]),L(np.argmin(suf(x[i],y[i],d[i]))),L(np.argmin(suf(x,y,dd))),n])
        R=np.array(R); e=R[:,1]-R[:,2]; h=R[:,3]-R[:,1]
        print(forma,'| leer 400 %.1f | adaptativo 100 %.1f | azar 100 %.1f | azar 100 + plano %.1f | consultas certificado %.0f'%tuple(R.mean(0)),'| adaptativo-azar %.1f ± %.1f | plano-adaptativo %.1f ± %.1f'%(e.mean(),1.96*e.std()/100**.5,h.mean(),1.96*h.std()/100**.5))
if q=='mapa':
    t=open(D+'03_mapas_rival.py').read(); g={}; exec(compile(t[:t.index('ps=(31,43,61); O=')],'x','exec'),g); exec(compile(t[t.index('def bidi'):t.index('g=np.random')],'x','exec'),g); r=random.Random(5)
    for p in (31,43,61): m=np.mean([g['bidi'](p,(r.randrange(1,p),r.randrange(p)))[1] for _ in range(400)]); print(f'modulo {p}: mapa {3*p*(p-1)}, bidireccional {m:.0f}; compensa desde {3*p*(p-1)/m:.1f} problemas de ESE modulo')
