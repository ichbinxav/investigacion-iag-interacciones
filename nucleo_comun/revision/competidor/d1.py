from modelos import *
Q=lee('des'); g=np.random.default_rng(3).permutation(len(Q))%2; par=int(sys.argv[1])
M=[('selector parada log',lambda:Parada('selector','log')),('selector parada hgb',lambda:Parada('selector','hgb')),('selector parada et',lambda:Parada('selector','et')),
('docs parada log',lambda:Parada('documentos','log')),('docs parada hgb',lambda:Parada('documentos','hgb')),('docs parada et',lambda:Parada('documentos','et')),
('docs unidad sin plan log',lambda:Unidad('documentos','log',SINPLAN)),('docs unidad sin plan hgb',lambda:Unidad('documentos','hgb',SINPLAN)),('docs unidad con plan hgb',lambda:Unidad('documentos','hgb')),('docs unidad con plan log',lambda:Unidad('documentos','log')),('docs unidad con plan et',lambda:Unidad('documentos','et')),
('frases log',lambda:Unidad('selector','log')),('frases hgb',lambda:Unidad('selector','hgb')),('frases hgb sin enlaces',lambda:Unidad('selector','hgb',NOLINK)),('frases et',lambda:Unidad('selector','et'))]
for n,m in (M[:11] if par==0 else M[11:]):
    C=[];F=[]
    for k in range(2): 
        o=m().fit([q for q,z in zip(Q,g) if z!=k]); c,f=o.curva([q for q,z in zip(Q,g) if z==k],o.T); C.append(c);F.append(f)
    C=np.hstack(C);F=np.hstack(F); print(f'{n:28s}',' '.join(f'{x*100:.1f}%:{frontera(C,F,x):.0f}' for x in (.005,.008,.01,.012,.015,.02)),flush=True)
