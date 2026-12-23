import numpy as np, json, itertools, math
N,TK,H,W=8192,240,12,2            # bloques, instantes por T, horizonte y calentamiento (en T)
TR=1.048576/200; SK=.008; PT,PS=7.85-5.26,9.45-5.26   # s, s, W sobre reposo
CARGAS=['archivo','web','uniforme','copia','base_datos']; MS=[1,2,3,4,6,8,12,24]; GS=[0,1,2,4,8]
def ficheros(r):
    c=[0]
    while c[-1]<N: c.append(min(N,c[-1]+int(2**r.uniform(0,7))))
    return np.array(c)
def lecturas(carga,s):
    r=np.random.default_rng(s); ev=[[] for _ in range(H*TK)]
    if carga=='base_datos': return ev
    if carga=='copia':
        for k in range(H): ev[k*TK+int(r.integers(0,TK//10))].append((0,N))
        return ev
    c=ficheros(r); n=len(c)-1
    if carga=='web': p=1/np.arange(1,n+1); p=r.permutation(p/p.sum()*n)      # media 1 lectura por T y fichero
    else: p=np.full(n,.05 if carga=='archivo' else 1.)
    for i in range(n):
        ult=-1e9
        for t in np.sort(r.integers(0,H*TK,r.poisson(p[i]*H))):
            if t-ult>TK*.05: ev[t].append((c[i],c[i+1]))   # si no, lo sirve la memoria: no toca el disco
            ult=t
    return ev
def energia(mask,G):
    i=np.flatnonzero(mask)
    if not len(i): return 0,0.
    d=np.diff(i)-1; salto=int((d>G).sum())+1; leidos=len(i)+int(d[d<=G].sum())
    return leidos,leidos*TR*PT+salto*SK*PS
def simula(ev,m,G):
    u=np.full(N,0); paso=TK//m; L=E=0; gap=0; nec=0
    for t in range(H*TK):
        for a,b in ev[t]:
            gap=max(gap,t-u[a:b].min()); u[a:b]=t
        if t%paso==0 and t:
            edad=t-u; mask=edad>TK-paso
            if m==1: mask[:]=True
            if mask.any():
                gap=max(gap,int(edad[mask].max())); i=np.flatnonzero(mask)
                if t>=W*TK: l,e=energia(mask,G); L+=l;E+=e;nec+=len(i)
                u[mask]=t           # los huecos leídos de paso no se acreditan (conservador)
    return dict(lect=L/N/(H-W),nec=nec/N/(H-W),E=E/(H-W),gap=gap/TK)
if __name__=='__main__':
    # comprobación pequeña: voraz = óptimo exhaustivo (T=3, horizonte 9)
    malos=0
    for bits in itertools.product([0,1],repeat=9):
        T=3; nat=[i+1 for i,b in enumerate(bits) if b]
        ok=lambda S:max(np.diff([0]+sorted(set(nat)|set(S))+[10]))<=T
        opt=next(k for k in range(10) if any(ok(S) for S in itertools.combinations(range(1,10),k)))
        g=np.diff([0]+nat+[10]); malos+= opt!=sum(math.ceil(x/T)-1 for x in g)
    print('discrepancias del óptimo en 512 casos:',malos,flush=True)
    out={'optimo_discrepancias':malos,'cargas':{}}
    for c in CARGAS:
        aj=[lecturas(c,s) for s in range(3)]
        f=lambda m,G:np.mean([simula(e,m,G)['E'] for e in aj])
        g2=min(GS,key=lambda G:f(2,G)); m,G=min(((m,G) for m in MS for G in GS),key=lambda z:f(*z))
        ex=[lecturas(c,s) for s in range(100,110)]
        R={'m':m,'G':G,'G_duet':g2}
        for nom,a in dict(fijo=(1,0),duet2=(2,g2),edad=(m,G),edad24=(24,G)).items():
            q=[simula(e,*a) for e in ex]; R[nom]={k:float(np.mean([z[k] for z in q])) for k in q[0]}; R[nom]['gap']=max(z['gap'] for z in q); R[nom]['E_sem']=[z['E'] for z in q]
        for r in('fijo','duet2'):
            x=1-np.array(R['edad']['E_sem'])/np.array(R[r]['E_sem']); R['ahorro_vs_'+r]=[float(x.mean()),float(x.min()),float(x.max())]
        out['cargas'][c]=R; json.dump(out,open('resultados.json','w'),indent=1)
        print(c,m,G,g2,{k:[round(R[k][z],3) for z in('nec','lect','E','gap')] for k in('fijo','duet2','edad','edad24')},R['ahorro_vs_fijo'],R['ahorro_vs_duet2'],flush=True)
