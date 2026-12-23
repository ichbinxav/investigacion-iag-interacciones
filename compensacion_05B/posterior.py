"""Contrastes NO previstos en el protocolo (a posteriori)."""
import numpy as np,json
R='/private/tmp/claude-501/s/042050857586/scratchpad/compensacion/';L=lambda b:np.load(R+f'resultados/sellado/{b}.npy');n=854;ix=np.random.default_rng(7).integers(0,n,(20000,n));o=L('orig');f=lambda z:100*(np.exp(z)-1);S={}
for a,b in(('compn3','gptq4'),('comp3','gptq4'),('compn3','compn4'),('comp3','codec4'),('compn3','codec4')):
 d=L(a)-L(b);q=np.quantile(d[ix].mean(1),[.025,.975]);S[a+' vs '+b]=[f(d.mean()),*map(f,q)];print(a,'vs',b,'%+.2f%% [%.2f, %.2f]'%tuple(S[a+' vs '+b]))
for B in'234':
 for m in('comp','compn','codecq'):
  x=L('codec'+B)-o;y=L(m+B)-o;r=1-y[ix].mean(1)/x[ix].mean(1);print('dano (ln PPL) eliminado por',m+B,'%.1f%% [%.1f, %.1f]'%(100*(1-y.mean()/x.mean()),*(100*np.quantile(r,[.025,.975]))))
print('interaccion 3b/4b (ln): comp en rejilla vs en escalar',[(round(float((L('comp'+B)-L('codec'+B)).mean()),4),round(float((L('gptq'+B)-L('rtn'+B)).mean()),4)) for B in'34'])
json.dump(S,open(R+'posterior.json','w'))
