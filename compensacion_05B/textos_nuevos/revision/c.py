import json,numpy as np
A="/Users/xavimartinezcontero/Library/Application Support/Claude/scratch-workspaces/ad246413-3b45-4d2e-a0b7-d16754450972/affbb7eb-a80a-41d0-b800-56ee458664fb/scratch-2026-12-22-bc9e4d/compensacion_05B/textos_nuevos/"
T=json.load(open(A+'textos.json'));I=np.array([x['idioma'] for x in T]);P=np.array([x['parte'] for x in T])
L=lambda b:np.load(A+b.replace('/','/sellado/')+'.npy');o=L('wiki/orig')
def dano(b):
    d=L(b)-o;return np.mean([d[(P=='examen')&(I==l)].mean() for l in('en','es','zh')]),d[(P=='examen')&(I=='en')].mean()
R={}
for c in('wiki','tres'):
    oe=np.array(json.load(open(A+'wiki/orig.json'))['nll_ensayo'])
    for b in('gptq4','gptqf4','compn4','comps4','compn3','comps3')+(('compn2','comps2') if c=='wiki' else ()):
        j=json.load(open(A+f'{c}/{b}.json'));e=np.array([v[1] for v in j['err'].values()]);u=np.array([v[0] for v in j['err'].values()]);R[c,b]=(e,u,dano(f'{c}/{b}'),np.array(j['nll_ensayo']).mean())
        ks=list(j['err'])
for c in('wiki','tres'):
    print('==',c,'err ponderado EN CALIBRACION (dentro de muestra): media geom frente a gptqf4; sin ponderar; dano log examen / en')
    for (cc,b),(e,u,d,en) in R.items():
        if cc==c:g=R[c,'gptqf4'];print(f'{b:7s} pond {np.exp(np.log(e/g[0]).mean()):.3f} suma {e.sum()/g[0].sum():.3f} | sin pond {np.exp(np.log(u/g[1]).mean()):.3f} | dano {d[0]:.4f} ({d[0]/g[2][0]:.3f}) en {d[1]:.4f} ({d[1]/g[2][1]:.3f})',' ensayo nll %.4f'%en)
# por tipo
for c in('wiki','tres'):
  for t in('q_proj','k_proj','v_proj','o_proj','gate_proj','up_proj','down_proj'):
    s=[i for i,k in enumerate(ks) if k.endswith(t)];print(c,t,'comps4/gptqf4 %.3f compn4/gptqf4 %.3f comps3/gptqf4 %.3f'%tuple(np.exp(np.log(R[c,b][0][s]/R[c,'gptqf4'][0][s]).mean()) for b in('comps4','compn4','comps3')))
  r=R[c,'gptqf4'][0]/R[c,'gptq4'][0];print(c,'gptqf/gptq media geom %.3f; matrices donde iguala exactamente al propio (o casi)'%np.exp(np.log(r).mean()),[(ks[i],round(float(r[i]),3)) for i in np.argsort(-r)[:6]])
  r=R[c,'comps4'][0]/R[c,'gptqf4'][0];print('  peores para comps4',[(ks[i],round(float(r[i]),3)) for i in np.argsort(-r)[:5]])
  for k in('2.mlp.down_proj','3.mlp.down_proj'):
    i=ks.index(k);print('  ',k,{b:float('%.3g'%R[c,b][0][i]) for b in('gptq4','gptqf4','compn4','comps4','comps3')})
# elasticidad dano~error^a entre brazos misma calibracion
for c in('wiki','tres'):
  bs=['gptqf4','compn4','comps4','compn3','comps3','gptq4'];x=np.array([np.log(R[c,b][0]).mean() for b in bs]);y=np.log([R[c,b][2][0] for b in bs]);p=np.polyfit(x,y,1);print(c,'log dano = %.2f log err + %.2f; residuos'%tuple(p),dict(zip(bs,np.round(y-np.polyval(p,x),2))))
