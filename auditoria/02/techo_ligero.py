# Prueba ligera de techo.py: formulas de 2 operaciones y lenguaje de hasta 2 operaciones (sin las de 3, por memoria).
# TOPK=200 es el original (promedia las 200 hipotesis mejor puestas); 10**9 las usa todas. Uso: techo_ligero.py techo.py desde hasta
import sys,math,time,numpy as np
src=open(sys.argv[1]).read().split("if sys.argv[1]=='junta'")[0].replace("[:200]","[:TOPK]")
# el lenguaje original genera tambien las de 3 operaciones: se corta antes
src=src.replace("    for f in OPS:\n        for b in q[0]: mete","    return F,np.concatenate(out)\n    for f in OPS:\n        for b in q[0]: mete")
g={}; exec(compile(src,'techo','exec'),g); t=time.time(); F,_=g['lenguaje'](); B=np.concatenate([x[:,g['Q']] for x in F]); print('lenguaje',len(B),round(time.time()-t,1),'s')
R=[]
for s in range(int(sys.argv[2]),int(sys.argv[3])):
    r=np.random.default_rng([4400,0,s]); L=[g['inst'](*g['oper'](0,F,r))[:,g['Q']] for _ in range(6)]; I=L[int(r.integers(6))]; ver=I[int(r.integers(len(I)//5))*5]
    for e in (0.,.1):
        f=[]
        for k in (200,10**9): g['TOPK']=k; f.append(g['corre'](B,np.full(len(B),-math.log(len(B))),ver,e,np.random.default_rng([4401,0,s]),600))
        R.append((s,e,*f))
R=np.array(R)
for e in (0.,.1): q=R[R[:,1]==e]; print('ruido',e,'media con 200:',q[:,2].mean().round(1),' con todas:',q[:,3].mean().round(1),' geometricas',np.exp(np.log(q[:,2:]).mean(0)).round(1),' max',q[:,2:].max(0),'cambian',(q[:,2]!=q[:,3]).sum(),'de',len(q))
