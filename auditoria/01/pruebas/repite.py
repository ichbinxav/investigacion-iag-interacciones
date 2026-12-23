import sys,json,time; Q=sys.argv[1]; A=sys.argv[2]; sys.path[:0]=[Q+'/'+d for d in ('examen','agente','rivales','piezas','comun')]
t0=time.time(); import examen_ajeno as G; from conjunto import Conjunto; from correr import examina
print('importado',round(time.time()-t0,1))
R={d['vida']:d['mundos'] for l in open(A+'/resultados/con__00.jsonl') for d in [json.loads(l)]}
ag=Conjunto(semilla=0); W=G.vida(0)
for k,it in enumerate(W):
    if time.time()-t0>22: break
    f=json.loads(json.dumps(dict(k=k,**examina(ag,it,(0,k),300)))); g=R[0][k]; print(k,'identico:',all(f[c]==g[c] for c in g if not c.startswith('cpu')),'cpu',round(f['cpu'],1),'guardado',round(g['cpu'],1),flush=True)
