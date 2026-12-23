"""Razon de KL nuestra/EXL3 emparejada por texto; mismo peso por idioma; 20.000 replicas dentro de cada idioma, semilla 7."""
import json,pathlib,sys,numpy as np
A=pathlib.Path(__file__).resolve().parent;R=A/(sys.argv[1] if len(sys.argv)>1 else 'resultados');T=json.load(open(A/'textos.json'));g=np.random.default_rng(7);D={b:np.load(R/'sellado'/f'{b}.npy') for b in('exl3_3','exl3_4','comps3','comps4','rot4')}
o=[d[1] for d in D.values()];assert max(abs(x-o[0]).max() for x in o)<1e-4,'el original no coincide entre brazos'
LI=('en','es','zh');O={}
for p in('examen','noticias'):
 X=[np.array([i for i,t in enumerate(T) if t['parte']==p and t['idioma']==l]) for l in LI];B=[x[g.integers(0,len(x),(20000,len(x)))] for x in X];print('##',p,[len(x) for x in X])
 med=lambda v:(np.mean([v[x].mean() for x in X]),np.mean([v[r].mean(1) for r in B],0),[v[x].mean() for x in X])
 for b,d in D.items():
  k,pp=med(d[0]),med(d[2]-d[1]);O[f'{p} {b}']=dict(kl=k[0],kl_idioma=k[2],ppl=100*np.expm1(pp[0]));print('%-7s KL %.5f  perplejidad %+.2f %% [%+.2f, %+.2f]  KL por idioma %s'%(b,k[0],*(100*np.expm1([pp[0],*np.percentile(pp[1],[2.5,97.5])])),' '.join('%s %.5f'%z for z in zip(LI,k[2]))))
 for a,b in(('comps3','exl3_3'),('comps4','exl3_4'),('rot4','exl3_4'),('comps4','rot4')):
  u,v=med(D[a][0]),med(D[b][0]);r=u[0]/v[0];q=np.percentile(u[1]/v[1],[2.5,97.5]);f=med(D[a][2]-D[b][2]);O[f'{p} {a}/{b}']=dict(razon=r,ic=q.tolist(),idiomas=[x/y for x,y in zip(u[2],v[2])])
  print('%s / %s razon de KL %.3f [%.3f, %.3f]  por idioma %s | perplejidad %+.2f %% [%+.2f, %+.2f] | textos con menos KL %.0f %%'%(a,b,r,*q,' '.join('%s %.3f'%(l,x/y) for l,x,y in zip(LI,u[2],v[2])),*(100*np.expm1([f[0],*np.percentile(f[1],[2.5,97.5])])),100*np.mean(np.concatenate([D[a][0][x]<D[b][0][x] for x in X]))))
 print('EXL3: KL a 3 bits / KL a 4 bits = %.2f'%(med(D['exl3_3'][0])[0]/med(D['exl3_4'][0])[0]))
q=[O['examen comps%d/exl3_%d'%(b,b)]['ic'] for b in(3,4)];U=.87
ver='GANAMOS' if all(z[1]<U for z in q) else 'NO GANAMOS' if any(z[0]>U for z in q) else 'NO DEMOSTRADO';O['veredicto']=ver;print('VEREDICTO (umbral 0,87 a 3 y a 4 bits):',ver);json.dump(O,open(R/'analisis.json','w'),indent=1)
