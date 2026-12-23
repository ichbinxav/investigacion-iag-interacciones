import numpy as np,json,sys
R=sys.argv[1]+'/compensacion_05B/'
B=['orig','codec2','comp2','codec3','comp3','rtn3','gptq3','codec4','comp4','rtn4','gptq4','gptq_of','awq_of','codecq2','codecq3','codecq4','compn2','compn3','compn4']
L={b:np.load(R+f'resultados/sellado/{b}.npy') for b in B};A=json.load(open(R+'analisis.json'));f=lambda z:100*np.expm1(z)
print('dif max PPL',max(abs(np.exp(L[b].mean())-A['tabla'][b]['ppl']) for b in B))
mx=0
for k,v in A['contrastes'].items():a,b=k.split(' frente a ');mx=max(mx,abs(f((L[a]-L[b]).mean())-v['cambio']))
print('dif max contrastes',mx)
def cbb(d,l,rep=4000,s=1):  # bootstrap circular por bloques, cubre todas las ventanas
 r=np.random.default_rng(s);n=len(d);c=np.concatenate([[0],np.cumsum(np.concatenate([d,d]))]);k=int(np.ceil(n/l));i=r.integers(0,n,(rep,k));return f(np.quantile((c[i+l]-c[i]).sum(1)/(k*l),[.025,.975]))
for a,b in(('comp2','codec2'),('comp3','codec3'),('comp4','codec4'),('compn2','codecq2'),('compn3','codecq3'),('compn4','codecq4'),('compn4','comp4'),('codecq4','codec4'),('compn3','gptq4'),('compn3','gptq_of'),('compn4','compn3')):
 d=L[a]-L[b];x=d-d.mean();ac=[float((x[k:]*x[:-k]).sum()/(x*x).sum()) for k in(1,2,8)]
 print(a,b,'%.2f'%f(d.mean()),'mediana %.2f'%f(np.median(d)),'recort10 %.2f'%f(np.sort(d)[85:-85].mean()),*['L%d [%.2f %.2f]'%(l,*cbb(d,l)) for l in(1,8,32,64)],'autocorr',np.round(ac,3))
o=L['orig']
for b in'234':
 x=(L['codec'+b]-o).mean();print(b,'dano quitado',*[ '%s %.1f'%(m,100*(1-(L[m+b]-o).mean()/x)) for m in('comp','compn','codecq')],'frente al mejor sin comp: %.1f'%(100*(1-(L['compn'+b]-o).mean()/(L['codecq'+b]-o).mean())))
for k in('compn3','gptq4'):print(k,'%.4f'%L[k].mean())
ic=np.load(R+'ids_cal.npy');ie=np.load(R+'ids_examen.npy');it=np.load(R+'textos_nuevos/ids_nuevos.npy');ct=np.load(R+'textos_nuevos/ids_cal.npy');print('formas',ic.shape,ie.shape,it.shape,ct.shape,'cal nueva==vieja',ic.shape==ct.shape and (ic==ct).all())
def g(a,n):
 s=set()
 for r in a.reshape(len(a),-1):s.update(tuple(r[i:i+n].tolist()) for i in range(len(r)-n+1))
 return s
for n in(13,32):
 c=g(ic[:128],n);h=np.array([np.mean([tuple(r[i:i+n].tolist()) in c for i in range(len(r)-n+1)]) for r in ie]);print('n-gramas',n,'ventanas con alguno %d, >10%%: %d, media %.5f'%((h>0).sum(),(h>.1).sum(),h.mean()))
 if n==13:
  w=np.flatnonzero(h==0)
  for a,b in(('comp2','codec2'),('comp3','codec3'),('comp4','codec4')):print('  sin solape',a,'%.2f'%f((L[a]-L[b])[w].mean()),len(w))
 c=g(ct[:128],n);h=np.array([np.mean([tuple(r[i:i+n].tolist()) in c for i in range(len(r)-n+1)]) for r in it]);print('  textos nuevos/cal tres',n,(h>0).sum(),(h>.1).sum())
