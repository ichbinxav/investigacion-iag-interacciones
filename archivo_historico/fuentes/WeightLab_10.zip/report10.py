import numpy as np,json
load=lambda k:json.load(open(k+'.json'))
a=load('test10');d=load('dev10')
w=load('q_trust_result')['test']['trust_selected']
r=load('q_result')['test']['ref']
l=np.concatenate([v['loss'] for v in a['parts']]);diff=l-w['loss']
print('Validación PPL por número de cambios por bloque',[(k,v['ppl']) for k,v in d.items()])
print('Intercambios',28*a['choice'],'bytes',a['parts'][0]['bytes'],'bits',a['parts'][0]['bpw'])
print('PPL prueba WL10, WL9, ref',a['ppl'],w['ppl'],r['ppl'])
print('Cambio porcentual frente WL9 y ref',100*(a['ppl']/w['ppl']-1),100*(a['ppl']/r['ppl']-1))
print('Ventanas con mejora sobre WL9',sum(diff<0),'de',len(diff))
print('IC descriptivo 95% cambio porcentual vs WL9 (bootstrap por ventana)',100*np.expm1(np.quantile(np.random.default_rng(42).choice(diff,(50000,len(diff))).mean(1),[.025,.975])))
