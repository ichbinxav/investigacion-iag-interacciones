import json,numpy as np
B='/Users/xavimartinezcontero/Library/Application Support/Claude/scratch-workspaces/ad246413-3b45-4d2e-a0b7-d16754450972/affbb7eb-a80a-41d0-b800-56ee458664fb/scratch-2026-12-22-bc9e4d/'
C=B+'compensacion_05B/';L=lambda p:json.load(open(C+p))
s3,s4,n2,n3,w3,n4,w4=[L(p) for p in('textos_nuevos/wiki/comps3.json','textos_nuevos/wiki/comps4.json','resultados/compn2.json','resultados/compn3.json','textos_nuevos/wiki/compn3.json','resultados/compn4.json','textos_nuevos/wiki/compn4.json')]
print('misma carga entre ejecuciones: compn3',n3['sha_carga']==w3['sha_carga'],'compn4',n4['sha_carga']==w4['sha_carga'])
ks=list(s3['err']);e=lambda j:np.array([j['err'][k][1] for k in ks]);cap=np.array([int(k.split('.')[0]) for k in ks]);ty=[k.split('.')[-1] for k in ks]
for nom,r in(('s3/s4',e(s3)/e(s4)),('n2/n3',e(n2)/e(n3))):
  print(nom,'por tercios de profundidad',[('%.2f [%.2f %.2f]'%(np.median(r[(cap>=a)&(cap<a+8)]),r[(cap>=a)&(cap<a+8)].min(),r[(cap>=a)&(cap<a+8)].max())) for a in(0,8,16)],'extremos',[(ks[i],round(float(r[i]),2)) for i in list(np.argsort(r)[:2])+list(np.argsort(r)[-3:])])
u=np.array([dict(q_proj=7,k_proj=1,v_proj=1,o_proj=7).get(t,38) for t in ty]);assert u.sum()*114688==357826560
# dano por grupo segun las sondas viejas, repartido dentro del grupo de tres maneras
Q=json.load(open(B+'rondas_05B/controles.json'))['medidas'];J=json.load(open(B+'rondas_05B/mps/plan.json'));z=np.load(B+'rondas_05B/mps/escalas.npz')
def bm(n):t=J['plan'][n];return sum(x[1]*x[2] for x in t)/sum(x[1] for x in t)
gr=['L%02d.%s'%(c,'mlp' if t in('gate_proj','up_proj','down_proj') else 'attn') for c,t in zip(cap,ty)]
bg={k:np.average([bm(n) for n in J['grupos'][k]],weights=[sum(x[1] for x in J['plan'][n])*len(z[n]) for n in J['grupos'][k]]) for k in set(gr)}
Dg={k:max(-Q[k+' +1'][0],0)*4/3*3.75**(bg[k]-3) for k in bg}
def moch(lv,U):
  N=sorted(lv);f=np.full(U+1,np.inf);f[0]=0;el=[]
  for i in range(len(u)):
    h=np.full((len(N),U+1),np.inf)
    for j in range(len(N)):q=u[i]*j;h[j,q:]=f[:U+1-q]+lv[N[j]][i]
    el.append(h.argmin(0));f=h.min(0)
  r=int(np.argmin(f));b=np.zeros(len(u),int)
  for i in range(len(u)-1,-1,-1):j=el[i][r];b[i]=N[j];r-=u[i]*j
  return b
def niveles(s,base):return {2:s*4.8,3:s,4:s/4.07} if base==3 else {2:s*4.07*4.8,3:s*4.07,4:s,5:s/3.75}
rel=e(s3)
for nom,w in(('por parametros',u.astype(float)),('por igual',np.ones(len(u))),('por error relativo',rel)):
  s=np.array([Dg[g]*w[i]/w[[x==g for x in gr]].sum() for i,g in enumerate(gr)]);s=s/s.sum()
  for base,tot in((3,.0708),(4,.0174)):
    lv=niveles(s*tot,base);U=int(u.sum()*(base-2));p=lambda b:100*np.expm1(sum(lv[b[i]][i] for i in range(len(u)))-tot);b=moch(lv,U);be=moch(niveles(rel,base),U)
    bo=lambda sd:np.mean([p(moch(niveles(s*tot*np.exp(sd*np.random.default_rng(k).normal(size=len(s))),base),U)) for k in range(12)])
    print('dentro del grupo',nom,'base',base,'| regla con sensibilidad (oraculo del modelo) %+.2f%%'%p(b),'| solo error relativo %+.2f%%'%p(be),'| ruido log 0.3: %+.2f 0.7: %+.2f 1.0: %+.2f'%(bo(.3),bo(.7),bo(1.)),'| anchuras',{int(k):round(float(u[b==k].sum()/u.sum()),3) for k in lv},'solo error',{int(k):round(float(u[be==k].sum()/u.sum()),3) for k in lv})
