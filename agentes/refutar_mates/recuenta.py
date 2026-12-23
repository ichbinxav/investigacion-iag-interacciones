import json,glob,collections as C,numpy as np
D=C.defaultdict(dict)
for a in glob.glob('../maquinas_estados/resultados/final_1*.jsonl'):
    for l in open(a):
        r=json.loads(l);assert r['ok']==1;D[r['met']][r['fam'],r['sem'],r['i']]=r
c=D['compacto'];K=sorted(c);print('maquinas',{m:(len(d),sum(r['consultas'] for r in d.values())) for m,d in D.items()})
g=np.random.default_rng(3);F=sorted({k[0] for k in K});ix=[np.array([j for j,k in enumerate(K) if k[0]==f]) for f in F]
B=np.concatenate([i[g.integers(0,len(i),(10000,len(i)))] for i in ix],1)
v=lambda m,q='consultas':np.array([D[m][k][q] for k in K],float)
for a,b in(('compacto','TTT:Wp+:azar'),('compacto-azar','TTT:Wp+:azar'),('compacto','TTT:Wp:lex'),('compacto','L*:HSI:azar'),('compacto','TTT:W:azar'),('compacto-azar','L*:HSI:azar'),('compacto-azar','TTT:HSI:azar')):
    x,y=v(a),v(b);t=x[B].sum(1)/y[B].sum(1);print(a,b,round(x.sum()/y.sum(),4),np.percentile(t,[2.5,97.5]).round(4),(x<y).sum(),(x==y).sum(),(x>y).sum(),'media geom',round(np.exp(np.log(x/y).mean()),3))
print('tamaño',{m:(sum(c[k]['m']==m for k in K),round(sum(c[k]['consultas'] for k in K if c[k]['m']==m)/sum(D['TTT:Wp+:azar'][k]['consultas'] for k in K if c[k]['m']==m),3)) for m in range(3,8)})
E=[json.loads(l) for a in glob.glob('../leyes_nuevas/examen/e_*.jsonl') for l in open(a)]
from sys import path
print('leyes',len(E),C.Counter(d['s']//10 for d in E),len({(d['s'],d['tipo'],d['n'],d['eps']) for d in E}))
f=lambda *t:[d for d in E if d['tipo'] in t]
nul=f('cat','sinley','ruido_sesgado');oc=f('oc_despl','oc_period','oc_leyes');tr=f('trampa_suma4','trampa_retardo')
for m in E[0]['est']:
    print(m,'FA',sum(d['est'][m]!='catalogo' for d in nul),'oculta',sum(d['est'][m]=='oculta' for d in oc),'acc',round(100*np.mean([d['acc'][m] for d in oc]),2),'trampas alarma',sum(d['est'][m]!='catalogo' for d in tr),'oculta falsa en trampas',sum(d['est'][m]=='oculta' for d in tr),'empujada acc',round(100*np.mean([d['acc'][m] for d in f('oc_empujada')]),1),'sesgado acc',round(100*np.mean([d['acc'][m] for d in f('ruido_sesgado')]),2))
v=np.array([d['acc']['certificado']-d['acc']['mdl_completo'] for d in oc]);print('dif iguales',(v==0).sum(),'cert mejor',(v>0).sum(),'peor',(v<0).sum(),v.mean()*100)
for m in('arbol','arbol_pasado','tabla_completa'):print('trampa_suma4 por n',m,{n:sum(d['est'][m]!='catalogo' for d in f('trampa_suma4') if d['n']==n) for n in(150,400,1000)})
