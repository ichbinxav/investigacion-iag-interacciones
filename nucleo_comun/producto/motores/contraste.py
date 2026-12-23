"""Contraste añadido DESPUES del examen: rival de periodo fijo fraccionario (agota el 2 %) y dias nuevos (semilla 3).
Exito fijado antes de lanzarlo: P2 se mantiene si el ahorro sigue siendo >=20 % y ambas quedan <=2 % fuera."""
exec(open('prueba.py').read().split('\nS={}')[0])
def fijo(r,W,p):
    u=None; sig=0.; n=mal=0
    for i,x in enumerate(r):
        if i>=sig:
            n+=1; sig+=p
            if u is None or not x<=u<=x+W: u=x+W//2
        mal+=not x<=u<=x+W
    return n,mal/len(r)
A=[dia(np.random.default_rng([1,i])) for i in range(30)]; E=[dia(np.random.default_rng([3,i])) for i in range(30)]; S={}
sel={5:(.1,30),10:(.2,6),20:(.8,6)}
for W,ad in sel.items():
    p=max(p for p in np.arange(1,8.01,.25) if np.mean([fijo(r,W,p)[1] for r,_ in A])<=.02)
    F=np.array([fijo(r,W,p) for r,_ in E]); Q=np.array([lee(r,W,'adapt',ad) for r,_ in E]); g=np.random.default_rng(0); i=g.integers(30,size=(2000,30))
    S[W]=dict(periodo_pasos=float(p),lecturas=[F[:,0].mean(),Q[:,0].mean()],fuera=[F[:,1].mean(),Q[:,1].mean()],peor_dia=[F[:,1].max(),Q[:,1].max()],dias_mas_2pc=[int((F[:,1]>.02).sum()),int((Q[:,1]>.02).sum())],cociente=[Q[:,0].sum()/F[:,0].sum(),*np.quantile(Q[i,0].sum(1)/F[i,0].sum(1),[.025,.975])])
    print(W,json.dumps(S[W]),flush=True); json.dump(S,open('contraste.json','w'),indent=1)
print(time.time()-t0)
