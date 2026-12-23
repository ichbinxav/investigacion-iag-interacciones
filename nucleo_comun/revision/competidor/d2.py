from modelos2 import *
import time
Q=lee('des'); par=sys.argv[1]; t0=time.time(); OBJ=(.005,.0075,.01,.0125,.015,.02)
M={'a':[('selector lagr log',lambda:ParadaL('selector','log')),('selector lagr hgb',lambda:ParadaL('selector','hgb')),('selector lagr et',lambda:ParadaL('selector','et')),('docs lagr hgb',lambda:ParadaL('documentos','hgb')),('docs lagr et',lambda:ParadaL('documentos','et')),
('docs unidad con plan hgb+et',lambda:Unidad('documentos','hgb+et')),('docs unidad con plan 3',lambda:Unidad('documentos','hgb+et+log'))],
'b':[('frases hgb',lambda:Unidad('selector','hgb'))], 'c':[('frases hgb+et+log',lambda:Unidad('selector','hgb+et+log'))],'d':[('frases hgb+et',lambda:Unidad('selector','hgb+et'))]}[par]
R=2
for n,m in M:
    out=[]
    for rep in range(R):
        g=np.random.default_rng(10+rep).permutation(len(Q))%2; C=[];F=[]
        for k in range(2):
            o=m().fit([q for q,z in zip(Q,g) if z!=k]); c,f=o.curva([q for q,z in zip(Q,g) if z==k],o.T); C.append(c);F.append(f)
        C=np.hstack(C);F=np.hstack(F); out.append([frontera(C,F,x) for x in OBJ])
    print(f'{n:28s}',' '.join(f'{x*100:.2f}%:{v:.0f}' for x,v in zip(OBJ,np.mean(out,0))),f'{time.time()-t0:.0f}s',flush=True)
