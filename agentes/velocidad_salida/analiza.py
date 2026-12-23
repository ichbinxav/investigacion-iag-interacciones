"""Medianas, dispersion y razones emparejadas por ronda. Intervalo: remuestreo de series y de rondas dentro de cada serie."""
import os,json,numpy as np
c=os.path.dirname(os.path.abspath(__file__)); D=[json.loads(l) for a in('tiempos','tiempos_v2','tiempos_metal') if os.path.exists(c+'/'+a+'.jsonl') for l in open(c+'/'+a+'.jsonl')]; g=np.random.default_rng(20261223); O={'tiempos':[],'razones':[],'memoria':[]}
for disp,modo in(('cpu','f32'),('cpu','i8'),('gpu','gpu'),('gpu','gpu2'),('gpu','metal_segura'),('gpu','metal_rapida'),('gpu','metal_segura_seguidas'),('gpu','metal_rapida_seguidas')):
    for n in(1,16):
        E=[d for d in D if (d['disp'],d['modo'],d['n'])==(disp,modo,n)]
        if not E: continue
        F=sorted({d['fmt'] for d in E}); T={f:{} for f in F}; se=sorted({d['serie'] for d in E})
        for d in E: T[d['fmt']][d['serie'],d['ronda']]=d
        for f in F:
            v=np.array([d['ms'] for d in T[f].values()]); q=lambda k:round(float(np.median([d[k] for d in T[f].values()])),1); r=dict(disp=disp,modo=modo,n=n,fmt=f,llamadas=len(v),mediana_ms=round(float(np.median(v)),2),p10=round(float(np.percentile(v,10)),2),p90=round(float(np.percentile(v,90)),2),minimo=round(float(v.min()),2),mediana_por_serie=[round(float(np.median([d['ms'] for (s,_),d in T[f].items() if s==k])),2) for k in se],cpu_ms=q('cpu_ms'),Minstr=q('Minstr'),Mciclos=q('Mciclos'),carga=[min(d['carga'] for d in E),max(d['carga'] for d in E)]); O['tiempos'].append(r); print(json.dumps(r))
        for a,b in(('mix','q5'),('mix','q6'),('q6','q5'),('mix_rama','q5'),('mix_rama','mix')):
            if a not in T or b not in T: continue
            X={s:np.array([T[a][s,r]['ms']/T[b][s,r]['ms'] for (k,r) in T[a] if k==s]) for s in se}; me=float(np.median(np.concatenate(list(X.values())))); B=[np.median(np.concatenate([g.choice(X[s],len(X[s])) for s in g.choice(se,len(se))])) for _ in range(4000)]; lo,hi=np.percentile(B,[2.5,97.5]); ps=[round(float(np.median(X[s])),3) for s in se]
            r=dict(disp=disp,modo=modo,n=n,razon=a+'/'+b,mediana=round(me,3),ic95=[round(float(lo),3),round(float(hi),3)],por_serie=ps,dispersion=round(max(ps)-min(ps),3),razon_minimos=round(min(d['ms'] for d in T[a].values())/min(d['ms'] for d in T[b].values()),3),razon_ciclos=round(float(np.median([T[a][k]['Mciclos']/max(T[b][k]['Mciclos'],.1) for k in T[a]])),3) if disp=='cpu' else None); O['razones'].append(r); print('  ',json.dumps(r))
M=[json.loads(l) for l in open(c+'/memoria.jsonl')] if os.path.exists(c+'/memoria.jsonl') else []
for disp in('cpu','gpu'):
    for f in('mix','q5','q6'):
        E=[d for d in M if (d['disp'],d['fmt'])==(disp,f)]
        if E: r=dict(disp=disp,fmt=f,procesos=len(E),**{k:[min(d[k] for d in E),float(np.median([d[k] for d in E])),max(d[k] for d in E)] for k in E[0] if k.endswith('_MB') and E[0][k] is not None}); O['memoria'].append(r); print(json.dumps(r))
json.dump(O,open(c+'/resumen.json','w'),indent=1)
