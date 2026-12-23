import json,numpy as np,math
W="/Users/xavimartinezcontero/Library/Application Support/Claude/scratch-workspaces/ad246413-3b45-4d2e-a0b7-d16754450972/affbb7eb-a80a-41d0-b800-56ee458664fb/scratch-2026-12-22-bc9e4d/rondas_05B/"
E=json.load(open(W+'examen.json'));o=json.load(open(W+'examen_original.json'))
print('original identico',o==E['nll']['original'])
L=[json.loads(l) for l in open(W+'mediciones_examen.jsonl')]
print('nll iguales al jsonl',{x['etiqueta']:x['nll']==E['nll'][x['etiqueta']] for x in L})
n={k:np.array(v) for k,v in E['nll'].items()}
for k,v in n.items():print(k,round(math.exp(v.mean()),4))
p=lambda z:round(100*(math.exp(z)-1),2)
def boot(d,bl,seed,B=20000):
    m=len(d)//bl;d=d[:m*bl].reshape(m,bl).mean(1);r=np.random.default_rng(seed);q=np.concatenate([d[r.integers(0,m,(1000,m))].mean(1) for _ in range(B//1000)]);return p(d.mean()),*[p(z) for z in np.quantile(q,[.025,.975])],
for a,b in [('rondas','sencillo'),('rondas','una_pasada_medida'),('rondas','una_ronda_nueva'),('rondas','una_pasada_extrapolada'),('una_pasada_medida','sencillo'),('una_ronda_nueva','sencillo'),('sencillo','partida'),('rondas','partida')]:
    d=n[a]-n[b];print(a,b,'mejor',int((d<0).sum()),{(bl,s):boot(d,bl,s) for bl,s in ((1,7),(1,2026),(8,2026),(16,2026),(32,2026),(64,2026))},'t',round(d.mean()/(d.std(ddof=1)/len(d)**.5),1),'acf1',round(np.corrcoef(d[:-1],d[1:])[0,1],3),'8 tramos de 64',[p(x) for x in d.reshape(8,64).mean(1)])
