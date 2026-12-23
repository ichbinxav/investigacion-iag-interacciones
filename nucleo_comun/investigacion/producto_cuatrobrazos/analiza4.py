# Lee el piloto de cuatro brazos (0,5B) y calcula muestra; comprueba los enunciados con casos pequenos
from comun4 import *; import itertools, random
from fractions import Fraction as F
import os
if os.path.exists('gptq_full.jsonl'):
    G={r['id']:r['gold'] for r in common.load()}
    M={'00':lee('full'),'01':lee('E'),'10':common.read_lines('gptq_full.jsonl'),'11':common.read_lines('gptq_E.jsonl')}
    ids=sorted(set.intersection(*[set(v) for v in M.values()])); n=len(ids)
    Y={k:np.array([common.contains(v[i]['answer'],G[i]) for i in ids]) for k,v in M.items()}
    print('piloto n',n,{k:int(v.sum()) for k,v in Y.items()},'mismos tokens de entrada',all(M['00'][i]['input']==M['10'][i]['input'] and M['01'][i]['input']==M['11'][i]['input'] for i in ids))
    for a,b in (('10','00'),('11','01'),('01','00'),('11','10'),('11','00')):
        d=Y[a]-Y[b]; print(a,'-',b,'gana',int((d>0).sum()),'pierde',int((d<0).sum()),'discordancia %.3f'%abs(d).mean(),'respuesta literal igual %.2f'%np.mean([M[a][i]['answer']==M[b][i]['answer'] for i in ids]))
    I=Y['11']-Y['10']-Y['01']+Y['00']; print('interaccion %.3f'%I.mean(),'dt %.3f'%I.std(ddof=1),'E[I2] %.3f'%(I**2).mean(),'cota %.3f'%(2*(abs(Y['11']-Y['01']).mean()+abs(Y['10']-Y['00']).mean())))
    print('s por pregunta', {m:round(np.mean([v['seg'] for v in M[m].values()]),3) for m in ('10','11')},'entrada media',{m:round(np.mean([M[m][i]['input'] for i in ids])) for m in ('10','11')},'salida',{m:round(np.mean([M[m][i]['output'] for i in ids]),1) for m in M})
print('n no inferioridad (unilateral 5%, potencia 80%, dif. real 0)')
for d in (.05,.1,.15,.2,.25,.3): print(' disc',d,{m:math.ceil(6.1826*d/(m/100)**2) for m in (2,3,4,5)},' interaccion con dF=dR=disc, independientes:',{m:math.ceil(7.8489*2*d/(m/100)**2) for m in (3,5,10)})
# E[I^2] <= 2(dF+dR): exhaustivo en los 16 perfiles; basta punto a punto
P=[p for p in itertools.product((0,1),repeat=4)]; print('cota punto a punto falla en',sum((d-c-b+a)**2>2*((d-b)**2+(c-a)**2) for a,b,c,d in P),'de 16; igualdad con I!=0 en',[p for p in P if (lambda a,b,c,d:d-c-b+a!=0 and (d-c-b+a)**2==2*((d-b)**2+(c-a)**2))(*p)])
# simulacion de la regla completa: error de aprobar en la frontera, y potencia
rng=np.random.default_rng(20261223); z=1.6449
def regla(n,dano,disc,gan,rep=4000):
    # dano: perdida por comprimir con contexto corto; gan: ganancia por seleccionar
    def par(delta,dd): u=rng.random((rep,n)); return np.where(u<(dd+delta)/2,1,np.where(u<dd,-1,0))
    x=par(-dano,disc); y=par(gan,.30)                       # 11-01 y 01-00
    ok=lambda v:v.mean(1)-z*v.std(1,ddof=1)/n**.5>-.03
    return round(float(ok(x).mean()),3),round(float(ok(x+y).mean()),3),round(float((ok(x)&ok(x+y)).mean()),3)
print('(pasa 11-01, pasa 11-00, pasan las dos) con n=1500, discordancia .20')
for dano,gan in ((0,.10),(0,0),(.03,.10),(.06,.10),(.10,.10)): print(' dano',dano,'ganancia de contexto',gan,regla(1500,dano,.20,gan))
