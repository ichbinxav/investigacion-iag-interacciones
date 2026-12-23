"""Rehace las cifras principales desde recuentos y registros guardados. Solo lee; escribe cuentas.txt aquí."""
import json, sys, numpy as np
R='../../../'; out=open('cuentas.txt','w')
def p(*a):
    s=' '.join(map(str,a)); print(s); out.write(s+'\n'); out.flush()
m=lambda a,b:f'{100*(1-a/b):.2f} % menos'
p('## 1. Recuentos (enteros)')
p('XXX 59.975 / una a una 820.864:',m(59975,820864),'| fijo 62.305:',m(59975,62305),'| mejor por bloque 53.830:',m(59975,53830))
p('XXX verificado 90.038 / 820.864:',m(90038,820864),'| doble lectura 119.950:',m(90038,119950))
p('XXXV exceso sobre minimo 15.398:',f'{100*(19773/15398-1):.2f} %','| lecturas una a una implicadas:',round(19773/(1-.5125)),'| Dorfman implicado:',round(19773/(1-.1898)))
p('PHI-124 435/3020:',m(435,3020),'| 435/500:',m(435,500)); p('LV 97,44/151,91:',m(97.44,151.91),'| 97,44/97,14:',m(97.44,97.14))
p('## 2. Bytes'); N=152064*3584
B=dict(FP16=2*N,Q6K=N*6.5625/8,Q5K=N*5.5/8,Q4K=N*4.5/8,WL27=366189136,WL28=337341872)
for k,v in B.items(): p(k,f'{v/1e6:.1f} MB',f'{8*v/N:.3f} bits/peso; WL28 {m(B["WL28"],v)}; WL27 {m(B["WL27"],v)}')
G=5575381144; p('GPTQ-Int4 aprox (2.179.989.504+3.395.391.640):',G,'| WL27 ahorra',2*N-366189136,m(G-(2*N-366189136),G))
Fb=3331827443; p('F frente a GPTQ:',m(Fb,G),'| GPTQ con las dos tablas a Q6_K:',round((3395391640+2*B['Q6K'])/1e6),'MB; F',m(Fb,3395391640+2*B['Q6K']),'| a Q4_K:',m(Fb,3395391640+2*B['Q4K']))
for nom,q in(('Q5K',B['Q5K']),('Q6K',B['Q6K'])):
    for ent,e in(('entrada FP16',2*N),('entrada Q4_K',B['Q4K'])): p(f'WL28 en modelo GPTQ, {ent}, frente a {nom}:',m(3395391640+e+B['WL28'],3395391640+e+q))
p('EXL3 bytes nuestros de mas: 3 bits',f'{100*(139776000/135284736-1):.2f} %','4 bits',f'{100*(184504320/180013056-1):.2f} %')
p('## 3. Precision certificada: efecto en bits leidos del modelo, salida = 7,7 % de los pesos, resto a 4,5')
T=lambda b:.077*b+.923*4.5
for n,b in(('Q4_K 4,5',4.5),('rival fijado 4,67',4.67),('2 bits + 64 repasos 2,68',2.68)): p('B 3,21 frente a',n,': salida',m(3.21,b),'; modelo',m(T(3.21),T(b)))
p('Cota superior 95 % de cambio de decision: 0/100 ->',f'{100*(1-.05**(1/100)):.2f} %; 0/3000 -> {100*(1-.05**(1/3000)):.3f} %')
p('## 4. Contexto: recalculo desde respuestas guardadas')
sys.path.insert(0,R+'agentes/coste_total/codigo'); sys.dont_write_bytecode=True
import comun as C
f=C.policy('full'); S={r['id']:r for r in C.load()}; p('preguntas completas',len(f))
try:
    ki,ko,kt='input','output','answer'; q0=next(iter(f.values())); p('ejemplo de tipos',type(q0[ki]).__name__,type(q0[ko]).__name__,type(q0[kt]).__name__)
    gold=lambda i:S[i]['gold']
    for n in('E','I','C','prior','bm25_docs'):
        q=C.policy(n); ids=[i for i in q if i in f and i in S]
        a=np.array([C.contains(q[i][kt],gold(i)) for i in ids]); b=np.array([C.contains(f[i][kt],gold(i)) for i in ids])
        xa=sum(C.exact(q[i][kt],gold(i)) for i in ids); xb=sum(C.exact(f[i][kt],gold(i)) for i in ids)
        ti,tf=sum(q[i][ki] for i in ids),sum(f[i][ki] for i in ids); oi,of=sum(q[i][ko] for i in ids),sum(f[i][ko] for i in ids)
        ef=2*tf+8*of; ei=2*ti+8*oi
        p(n,len(ids),'preguntas; entrada',m(ti,tf),'; salida',f'{100*(oi/of-1):+.1f} %','; coste 2/8 sin CPU',m(ei,ef),f'; contiene {a.sum()} frente a {b.sum()} (gana {(a>b).sum()}, pierde {(a<b).sum()}); exacta {xa} frente a {xb}')
except Exception as e: p('SIN RECALCULAR:',repr(e))
p('## 5. Votos: reglas fijas sobre las 10.000 imagenes (descriptivo, datos ya vistos)')
z=np.load('../../datos/votos.npz'); V=np.split(z['voto'].astype(int),np.cumsum(z['n'])[:-1]); L=int(z['n'].min()); p('votos totales',int(z['n'].sum()),'min por imagen',L)
H=np.stack([np.eye(10,dtype=int)[v[:40]].cumsum(0) for v in V]); fin=np.stack([np.bincount(v,minlength=10) for v in V]); g=fin==fin.max(1,keepdims=True)
fal=~np.take_along_axis(g[:,None,:].repeat(40,1),H.argmax(2)[...,None],2)[...,0]      # empate: clase de menor indice, como el adaptador
o=np.sort(H,2); d=o[...,-1]-o[...,-2]
fk={k:int(fal[:,k-1].sum()) for k in(3,5,7,9,11,13,15,20)}; p('k fijos: fallos',fk)
for mm in(2,3,4):
    para=np.where((d>=mm).any(1),(d>=mm).argmax(1),39); c=(para+1).mean(); x=int(fal[np.arange(len(V)),para].sum()); p(f'ventaja {mm}: {c:.3f} votos, {x} fallos (tope 40 votos);',' '.join(f'{m(c,k)} que {k} fijos ({fk[k]} f.)' for k in(5,7,11,20)))
r,ref=3.38043254376931,51.407621009268794
p('Con auditoria 5 %: regla',f'{r+.05*(ref-r):.2f}','votos;',m(r+.05*(ref-r),ref),'que el panel;',m(r+.05*(ref-r),7),'que 7 fijos sin auditar;',m(r+.05*(ref-r),7+.05*(ref-7)),'que 7 fijos auditados igual')
p('## 6. Repartos al azar del nucleo (comparten casos con el examen: descriptivo)')
for n,lim in(('votos',.01),('selector',.02),('documentos',.02)):
    Q=[json.loads(l) for l in open(f'../../rep_{n}.jsonl') if l.strip()]; q=np.array([(1-x['ahorro'])/min(v[0] for v in x['rivales'].values()) for x in Q])
    tn=[x['tasa'] for x in Q]; tr=[min(x['rivales'].values(),key=lambda v:v[0])[1] for x in Q]
    p(n,len(q),'repartos; razon nucleo/mejor rival mediana',f'{np.median(q):.3f} [{q.min():.3f}; {q.max():.3f}]','; nucleo mas caro en',int((q>1.0001).sum()),'; empata',int((abs(q-1)<=1e-4).sum()),'; mas barato',int((q<.9999).sum()),f'; ahorro nucleo mediana {100*np.median([x["ahorro"] for x in Q]):.1f} %; fallos medianos nucleo {100*np.median(tn):.2f} % rival {100*np.median(tr):.2f} %; superan limite nucleo {sum(t>lim for t in tn)} rival {sum(t>lim for t in tr)}')
p('## 7. Votos: el nucleo frente a sortear entre dos ventajas vecinas (mismo riesgo; descriptivo)')
E_=np.arange(len(V)); pt=[]
for mm in(5,4,3,2,1):
    para=np.where((d>=mm).any(1),(d>=mm).argmax(1),39); pt.append((fal[E_,para].mean(),(para+1).mean()))
xr,yc=map(np.array,zip(*pt)); p('riesgo %',np.round(100*xr,3),'votos',np.round(yc,3))
Q=[json.loads(l) for l in open('../../rep_votos.jsonl') if l.strip()]
cn=np.array([(1-x['ahorro'])*51.42 for x in Q]); rn=np.array([x['tasa'] for x in Q]); cv=np.array([x['rivales']['ventaja de m votos'][0]*51.42 for x in Q]); rv=np.array([x['rivales']['ventaja de m votos'][1] for x in Q])
cu=np.interp(rn,xr,yc); p(len(Q),f'repartos: nucleo {cn.mean():.3f} votos y {100*rn.mean():.3f} % fallos; rival ventaja {cv.mean():.3f} y {100*rv.mean():.3f} %; sorteo al mismo riesgo medio {np.interp(rn.mean(),xr,yc):.3f} votos; razon media nucleo/sorteo {np.mean(cn/cu):.3f}; mas barato que el sorteo en {(cn<cu).sum()}')
