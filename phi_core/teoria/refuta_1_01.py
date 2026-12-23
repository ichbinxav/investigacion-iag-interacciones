"""Refutador 1, trabajo 01. teoremas: comprobacion propia con OPT por fuerza bruta. rivales: bolsa con la misma ansia, semillas nuevas."""
import sys, os, importlib.util, itertools, random, numpy as np
d=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,d)
def trae(n,f):
    s=importlib.util.spec_from_file_location(n,os.path.join(d,f)); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
A=trae('a01','01_ansia.py'); P=A.P
def teoremas():
    "curvas de 5 precios, pesos enteros 1..4, 5 piezas, 40 usos, ansia al azar; OPT enumerando subconjuntos"
    r=random.Random(7); mal=[0]*4; peor=[0.]*3
    for _ in range(1500):
        c=tuple(sorted((r.randint(0,30) for _ in range(5)),reverse=True)); c=(c[0]+1,)+c[1:]; G=[sum(P.precio(c,k) for k in range(m)) for m in range(6)]
        R=P.Peaje(c); Z=A.Azar(c)
        for _ in range(40):
            i=min(4,int(r.expovariate(.7))); w=r.randint(1,4); R.paso(i,w); Z.paso(i,w); n=[R.n.get(k,0) for k in range(5)]
            O=min(G[len(S)]+sum(n)-sum(n[k] for k in S) for m in range(6) for S in itertools.combinations(range(5),m))
            mal[0]+=O!=P.opt_dual(c,list(R.n.values()))[0]; mal[1]+=R.renta>O or R.inv>O; mal[2]+=Z.renta>O or Z.inv>4*O
            if O: peor[0]=max(peor[0],R.total/O); peor[1]=max(peor[1],Z.total/O)
    print('60000 prefijos; fallos lema1, t1, t4:',mal[:3],'peor peaje, ansia azar',peor[:2])
class BolsaAnsia(P.Regla):
    "rival: bolsa comun con ansia: cada unidad sin pieza mete 1/th en la bolsa"
    th=.5; b=0.
    def decide(s,i,w):
        if i in s.L: return
        s.b+=w/s.th
        while s.b>=P.precio(s.c,len(s.L)):
            q=[k for k in s.n if k not in s.L]
            if not q: break
            s.b-=P.precio(s.c,len(s.L)); s.compra(max(q,key=lambda k:s.n[k]))
def rivales(S=15,T=240):
    P.opt_dual=A.dual_rapido; F=lambda t:type('F',(A.Fija,),dict(th=t)); B=lambda t:type('B',(BolsaAnsia,),dict(th=t))
    RR={'peaje':P.Peaje,'peaje 1/2':F(.5),'bolsa':P.Bolsa,'bolsa 1/2':B(.5),'bolsa 1/4':B(.25)}
    cs={'plana 12':(12.,),'plana 40':(40.,),'1/k':tuple(24/(1+k)+1 for k in range(60)),'60 y 2':(60.,2.)}; tot={k:[] for k in RR}
    for nc,c in cs.items():
        A_={k:[] for k in RR}
        for f in ('zipf','cola larga','pocas','deriva'):
            for s in range(S):
                r=np.random.default_rng([91,s]); q=P.flujo(f,r,T); w=r.integers(1,4,T)
                for k,K in RR.items():
                    R=K(c)
                    for i,a in zip(q,w): R.paso(int(i),int(a))
                    A_[k].append(R.total/P.opt_bruto(c,list(R.n.values())))
        for k in RR: tot[k]+=A_[k]
        print(nc,{k:f'{np.mean(v):.2f} ({max(v):.2f})' for k,v in A_.items()},flush=True)
    print('todo',{k:f'{np.mean(v):.3f} ({max(v):.2f})' for k,v in tot.items()}); x=np.array(tot['peaje 1/2'])-np.array(tot['bolsa 1/2']); print('peaje1/2 - bolsa1/2 %.3f +- %.3f'%(x.mean(),2*x.std()/len(x)**.5))
globals()[sys.argv[1]]()
