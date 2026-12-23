import sys,json,time,os; Q,O,gen,d,h=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]),int(sys.argv[5]); sys.path[:0]=[O]+[Q+'/'+x for x in ('examen','agente','rivales','piezas','comun')]
t0=time.time(); import numpy as np, mundo, excepciones; from conjunto import Conjunto; from correr import entorno; from alarma_rara import con_raras
G=mundo.vida if gen=='cat' else excepciones.vida; sal=f'{Q}/integra_{gen}.jsonl'; ya={tuple(json.loads(l)[:2]) for l in open(sal)} if os.path.exists(sal) else set(); al=lambda I:[a for a in I if I[a]['estado']=='ajena']
for v in range(d,h):
    if time.time()-t0>26: break
    if any(y[0]>v for y in ya): continue
    for k,it in enumerate(G(v)):
        if (v,k) in ya or (gen!='cat' and it['mundo'].eps>0): continue
        if time.time()-t0>26: break
        ag=con_raras(Conjunto)(semilla=v); ag.nuevo_mundo({}); env,_=entorno(it['mundo'],np.random.default_rng([4243,v,k]),300); ag.explora(env)
        open(sal,'a').write(json.dumps([v,k,it['mundo'].eps,it['acciones_ajenas'],al(Conjunto.informe(ag)),al(ag.informe())])+'\n')
R=[json.loads(l) for l in open(sal)]; print(gen,len(R),'antes',sum(bool(x[4]) for x in R),'despues',sum(bool(x[5]) for x in R),'acciones mal senaladas',sum(len(set(x[5])-set(x[3])) for x in R),'ruido 0:',sum(x[2]==0 for x in R),sum(bool(x[4]) for x in R if x[2]==0),sum(bool(x[5]) for x in R if x[2]==0))
