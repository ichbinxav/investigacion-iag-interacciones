"""El corte del selector hibrido promete 'como mucho alfa preguntas sin toda la evidencia'. Se calibro con los documentos
de solucion ya dados (learn.py linea 72), no con el flujo real. Antes: regla historica que corresponde a alfa.
Despues: la misma familia de cortes, elegida con el flujo real en media cohorte (control conforme del riesgo) y medida en la otra media."""
import sys,json,gzip
import numpy as np
O=sys.argv[1];L=O+'/LXIX/';z=np.load(L+'ensemble_scores.npz');names=[tuple(x) for x in json.load(open(L+'ensemble_names.json'))]
R=[-1,0,1,3,5,10,20,30,50,75,100];ix=[names.index(('hybrid',r)) for r in R];C=z['cost'][:,ix];M=1-z['hit'][:,ix];F=z['full']
w=np.array([json.loads(l)['domain']=='wiki' for l in gzip.open(O+'/IX_Lanzar/questions.jsonl.gz','rt')])
rng=np.random.default_rng(22)
for nom,mask in (('2Wiki',w),('Hotpot',~w)):
 I=np.flatnonzero(mask);n=len(I)//2
 for a in (.01,.015,.02,.03,.05,.08):
  viejo=max(k for k,r in enumerate(R) if (r+1)/1001<=a);A=[];B=[];sv=[]
  for _ in range(1000):
   p=rng.permutation(I);cal,te=p[:n],p[n:]
   ok=[k for k in range(len(R)) if (M[cal,k].sum()+1)/(n+1)<=a]
   # sin corte que cumpla -> contexto completo (0 fallos, 0 ahorro)
   A.append(M[te,viejo].mean());B.append(M[te,max(ok)].mean() if ok else 0);sv.append((1-C[te,viejo].sum()/F[te].sum(),1-C[te,max(ok)].sum()/F[te].sum() if ok else 0))
  sv=np.mean(sv,0);print(f'{nom} promete {a:.3f} | antes: falla {np.mean(A):.4f} ({np.mean(A)/a:.2f} veces) ahorro {sv[0]:.3f} | recalibrado: falla {np.mean(B):.4f} ({np.mean(B)/a:.2f}) ahorro {sv[1]:.3f}')
