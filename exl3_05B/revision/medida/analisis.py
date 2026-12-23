"""Reanalisis propio desde los .npy sellados."""
import json,numpy as np,pathlib
A=pathlib.Path(__file__).resolve().parents[2];T=json.load(open(A/'textos.json'));N=357826560;ar=('exl3_3','exl3_4','comps3','comps4','rot4');D={b:np.load(A/f'resultados/sellado/{b}.npy') for b in ar}
print({b:(D[b].shape,str(D[b].dtype),bool(np.isfinite(D[b]).all()),float(D[b][0].min())) for b in ar});print('original entre brazos, dif max',max(abs(D[b][1]-D['exl3_3'][1]).max() for b in ar))
by={b:json.load(open(A/f'resultados/{b}.json'))['bytes_internos'] for b in ar};print(by,{b:round(by[b]*8/N,4) for b in ar},'bits de mas',[(by[f'comps{k}']-by[f'exl3_{k}'])*8/N for k in(3,4)])
print('ids de pagina repetidos',len([t for t in T if 'pageid' in t])-len({(t['idioma'],t['pageid']) for t in T if 'pageid' in t}))
g=np.random.default_rng(991)
for p in('examen','noticias'):
 I=[np.array([i for i,t in enumerate(T) if t['parte']==p and t['idioma']==l]) for l in('en','es','zh')]
 for a,b in(('comps3','exl3_3'),('comps4','exl3_4')):
  u,v=D[a][0],D[b][0];m=lambda f,J:np.mean([f(J_) for J_ in J]);raz=lambda J:np.mean([u[j].mean() for j in J])/np.mean([v[j].mean() for j in J]);r=raz(I)
  B=np.array([raz([g.choice(j,len(j)) for j in I]) for _ in range(20000)]);al=np.concatenate(I)
  jk=[]
  for q in range(3):
   n=len(I[q]);t=np.array([raz([np.delete(j,k) if s==q else j for s,j in enumerate(I)]) for k in range(n)]);jk.append((n-1)/n*((t-t.mean())**2).sum())
  se=sum(jk)**.5;lr=np.log(u/v);ln=np.mean([lr[j].mean() for j in I]);sl=np.sqrt(sum(lr[j].var(ddof=1)/len(j) for j in I))/3
  print(p,a,'razon %.4f boot[%.4f,%.4f] jackknife[%.4f,%.4f] | sin ponderar %.4f | geom por texto %.4f [%.4f,%.4f] | mediana %.4f | sin emparejar IC'%(r,*np.percentile(B,[2.5,97.5]),r-1.96*se,r+1.96*se,u[al].mean()/v[al].mean(),*np.exp([ln,ln-1.96*sl,ln+1.96*sl]),np.exp(np.median(lr[al]))),'[%.4f,%.4f]'%tuple(np.percentile([np.mean([u[g.choice(j,len(j))].mean() for j in I])/np.mean([v[g.choice(j,len(j))].mean() for j in I]) for _ in range(5000)],[2.5,97.5])),'| P(boot<0.87)=%g'%np.mean(B<.87),'| (r-0.87)/se %.1f'%((r-.87)/se),'| idiomas',[round(float(u[j].mean()/v[j].mean()),3) for j in I],'| r recortando 10 textos mas favorables a EXL3: %.4f'%raz([np.setdiff1d(j,al[np.argsort(-(u-r*v)[al])[:10]]) for j in I]))
 K=lambda b:np.mean([D[b][0][j].mean() for j in I]);f=(K('exl3_3')/K('exl3_4'))**(N/8/(by['exl3_4']-by['exl3_3']));fn=(K('comps3')/K('comps4'))
 print(p,'factor por bit EXL3 %.3f nuestro %.3f'%(f,fn),'| umbral que sale de esos factores',[(round(f**(-(by[f'comps{k}']-by[f'exl3_{k}'])*8/N),4)) for k in(3,4)],'| factor 3.8 -> %.4f'%(3.8**-((by['comps3']-by['exl3_3'])*8/N)))
