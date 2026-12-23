"""Refuta 22: (a) T3 lejos del limite; (b) simetrias falsas del censo en mundos ordenados SIN esa simetria. uso: a | b"""
import sys, os, math, importlib.util, numpy as np
AQ=os.path.dirname(os.path.abspath(__file__)); s=importlib.util.spec_from_file_location('s22',os.path.join(AQ,'22_simetria.py')); S=importlib.util.module_from_spec(s); s.loader.exec_module(S)
if sys.argv[1]=='a':
    # cota superior sin Q frente a error exacto con niveles de m estados
    for m,N in ((2,10),(2,100),(4,100)):
        print('m',m,'estados',N,[(e,round(max(0,math.log((1-1/m)/e))/math.log((1-1/N)/e),2)) for e in (.4,.25,.1,.05,.01)])
else:
    K,d=6,3; C=S.np.array(list(S.it.product(range(K),repeat=d)))
    M={'maximo':C.max(1),'minimo':C.min(1),'umbral u0>=3':3*(C[:,0]>=3)+C[:,1],'u0 si u1<3, si no u2':np.where(C[:,1]<3,C[:,0],C[:,2]),'producto':C[:,0]*C[:,1],
       'valor absoluto':abs(C[:,0]-3)+C[:,1],'recorte':np.minimum(C[:,0]+C[:,1],5)+C[:,2],'cociente':(C[:,0]+C[:,1])//3,'cuadrado':C[:,0]**2+C[:,1]}
    for k,f in list(M.items())[int(sys.argv[2]):int(sys.argv[3])]:
        for n in (50,100):
            R=[];nf=[];mal=[]
            for sd in range(6):
                r=np.random.default_rng([6,sd,n]); i=r.integers(0,216,n); X,Y=C[i],f[i].tolist(); m=[S.Tabla(X,Y,K,d),S.Vecino(X,Y,K,d),S.Sim(X,Y,K,d)]
                R.append([np.mean([g(x)==y for x,y in zip(C,f)]) for g in m]); F=dict(zip(map(tuple,C),f)); a=0
                for t,b in m[2].G.items():
                    e=[F[tuple(np.add(x,t))]-F[tuple(x)]==b for x in C if tuple(np.add(x,t)) in F]; a+=np.mean(e)<1
                mal.append(a); nf.append(len(m[2].G))
            print(f'{k:22s} n={n} tabla/vecino/censo',np.round(np.mean(R,0),3),f'aceptadas {np.mean(nf):.1f} falsas {np.mean(mal):.1f}; corridas con falsa {np.mean(np.array(mal)>0):.1f}',flush=True)
