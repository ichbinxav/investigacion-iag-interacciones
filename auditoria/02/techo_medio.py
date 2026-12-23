# techo.py, clase 0 (formula de 2 operaciones), maquina nueva con el lenguaje completo: promedio de las 200 primeras (original) frente a 20000.
import sys,math,time,numpy as np,json,os,signal
t=time.time(); src=open(sys.argv[1]).read().split("if sys.argv[1]=='junta'")[0].replace("[:200]","[:TOPK]"); src=src.replace("lambda x,y:(x*y)%5,np.maximum,np.minimum]","np.maximum]"); g={}; exec(compile(src,'techo','exec'),g)
F,B=g['lenguaje'](); print('lenguaje',len(B),round(time.time()-t,1),'s',flush=True)
for s in range(int(sys.argv[2]),int(sys.argv[3])):
    if time.time()-t>27: print('corto por tiempo en',s); break
    r=np.random.default_rng([4400,0,s]); L=[g['inst'](*g['oper'](0,F,r))[:,g['Q']] for _ in range(6)]; I=L[int(r.integers(6))]; ver=I[int(r.integers(len(I)//5))*5]
    for e in (0.,.1):
        f=[]
        for k in (200,20000): g['TOPK']=k; f.append(int(g['corre'](B,np.full(len(B),-math.log(len(B))),ver,e,np.random.default_rng([4401,0,s]),600)))
        print(json.dumps([s,e,*f]),flush=True)
