"""Comprobacion aparte de analiza_x.py: agrupa por separado, IC analitico (delta) y bootstrap con otra semilla; ventaja a igual tamano. Posterior al veredicto, descriptiva."""
import json,numpy as np
T=json.load(open('textos.json'));N=357826560;L=['en','es','zh']
by=dict(exl3_3=135284736,exl3_4=180013056,comps3=139776000,comps4=184504320,rot4=184504320)
D={b:np.load(f'resultados/sellado/{b}.npy') for b in by}
print({b:json.load(open(f'resultados/{b}.json'))['bytes_internos']==v for b,v in by.items()})
for p in('examen','noticias'):
 I={l:np.array([i for i in range(len(T)) if T[i]['parte']==p and T[i]['idioma']==l]) for l in L}
 m=lambda v:sum(v[I[l]].mean() for l in L)/3
 g=np.random.default_rng(20261223);W={l:g.multinomial(len(I[l]),np.ones(len(I[l]))/len(I[l]),100000)/len(I[l]) for l in L}
 bt=lambda v:sum(W[l]@v[I[l]] for l in L)/3
 K={b:D[b][0] for b in D};M={b:m(K[b]) for b in K};B={b:bt(K[b]) for b in K}
 for a,b in(('comps3','exl3_3'),('comps4','exl3_4'),('rot4','exl3_4')):
  r=M[a]/M[b];e=(K[a]-r*K[b])/M[b];se=np.sqrt(sum(e[I[l]].var(ddof=1)/len(I[l]) for l in L))/3
  q=np.percentile(B[a]/B[b],[2.5,97.5])
  # factor de error por bit del propio EXL3 en estos textos
  db=8*(by[a]-by[b])/N;bb=8*(by['exl3_4']-by['exl3_3'])/N
  f=lambda k3,k4:(k3/k4)**(-db/bb)
  R=r/f(M['exl3_3'],M['exl3_4']);RB=(B[a]/B[b])/f(B['exl3_3'],B['exl3_4'])
  mb=by[a]-by[b]+np.log(M[a]/M[b])/np.log(M['exl3_3']/M['exl3_4'])*(by['exl3_4']-by['exl3_3'])
  print(p,a,b,'razon %.4f delta[%.4f,%.4f] boot[%.4f,%.4f] | a igual tamano %.3f [%.3f,%.3f] | MB de mas a igual KL %.2f (%.1f%%)'%(r,r-1.96*se,r+1.96*se,*q,R,*np.percentile(RB,[2.5,97.5]),mb/1e6,100*mb/by[a]))
e={b:json.load(open(f'resultados/{b}.json'))['err'] for b in by}
print('error relativo por matriz (capas 0,12,23): nuestro/EXL3')
for b in(3,4):
 c=e[f'comps{b}'];x=e[f'exl3_{b}'];r=[c[k][0]/x[k] for k in x];print(b,len(r),'media geom %.3f min %.3f max %.3f'%(np.exp(np.mean(np.log(r))),min(r),max(r)),{k:round(c[k][0]/x[k],2) for k in x})
