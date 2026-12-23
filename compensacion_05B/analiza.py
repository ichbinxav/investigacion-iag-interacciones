"""Abre los resultados sellados del examen UNA vez y calcula perplejidad e intervalos emparejados."""
import json,pathlib,sys,numpy as np
R=pathlib.Path('/private/tmp/claude-501/s/042050857586/scratchpad/compensacion');O=R/'resultados'
B=['orig','codec2','comp2','codec3','comp3','rtn3','gptq3','codec4','comp4','rtn4','gptq4','gptq_of','awq_of','codecq2','codecq3','codecq4','compn2','compn3','compn4']
if '--parcial' not in sys.argv:assert all((O/'sellado'/f'{b}.npy').exists() for b in B),'faltan brazos'
of=dict(gptq_of=186885120,awq_of=185902080,orig=715653120);RESTO=272269312+143104
L={b:np.load(O/'sellado'/f'{b}.npy') for b in B if (O/'sellado'/f'{b}.npy').exists()};J={b:json.load(open(O/f'{b}.json')) for b in L}
rng=np.random.default_rng(7);n=len(L['orig']);ix=rng.integers(0,n,(20000,n));nb=n//8;ib=np.random.default_rng(7).integers(0,nb,(20000,nb))
def ic(a,b):
 d=L[a]-L[b];f=lambda z:100*(np.exp(z)-1);q=np.quantile(d[ix].mean(1),[.025,.975]);bl=d[:nb*8].reshape(nb,8).mean(1);qb=np.quantile(bl[ib].mean(1),[.025,.975])
 return dict(cambio=f(d.mean()),ic=[f(v) for v in q],ic_bloques8=[f(v) for v in qb],mejora_en=int((d<0).sum()),n=n)
T={}
for b in L:
 by=of.get(b,J[b]['bytes_internos']);T[b]=dict(bytes_internos=by,bytes_total=by+RESTO,bits_por_peso_interno=by*8/357826560,ppl=float(np.exp(L[b].mean())),ppl_ensayo_cal=float(np.exp(np.mean(J[b]['nll_ensayo']))),**({} if b=='orig' else {'vs_orig':ic(b,'orig')}));v=T[b].get('vs_orig')
 print('%-8s %11d %11d %.4f bpp  PPL %.3f'%(b,by,by+RESTO,T[b]['bits_por_peso_interno'],T[b]['ppl']),'' if v is None else '%+.2f%% [%.2f, %.2f] bloques [%.2f, %.2f]'%(v['cambio'],*v['ic'],*v['ic_bloques8']),'| ensayo',round(T[b]['ppl_ensayo_cal'],3))
K={}
for a,b in(('comp2','codec2'),('comp3','codec3'),('comp4','codec4'),('gptq3','rtn3'),('gptq4','rtn4'),('codec3','rtn3'),('codec4','rtn4'),('comp3','gptq3'),('comp4','gptq4'),('codec3','gptq3'),('codec4','gptq4'),('comp4','gptq_of'),('comp4','awq_of'),('codec4','gptq_of'),('codec4','awq_of'),('gptq4','gptq_of'),('comp3','gptq_of'),('comp3','awq_of'),('codecq2','codec2'),('codecq3','codec3'),('codecq4','codec4'),('compn2','comp2'),('compn3','comp3'),('compn4','comp4'),('compn2','codec2'),('compn3','codec3'),('compn4','codec4'),('compn3','gptq3'),('compn4','gptq4'),('compn4','gptq_of'),('compn4','awq_of'),('compn3','gptq_of'),('compn3','awq_of')):
 if a in L and b in L:
  k=K[a+' frente a '+b]=ic(a,b);print('%-20s %+.2f%% [%.2f, %.2f] bloques [%.2f, %.2f] mejora %d/%d'%(a+' vs '+b,k['cambio'],*k['ic'],*k['ic_bloques8'],k['mejora_en'],n))
json.dump(dict(tabla=T,contrastes=K,ventanas=n),open(R/'analisis.json','w'),indent=1)
