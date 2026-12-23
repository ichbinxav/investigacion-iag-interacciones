"""Verificación de los resultados guardados, sin bibliotecas externas."""
import csv,math,json,statistics,itertools
from pathlib import Path
out=Path(__file__).resolve().parent/'resultados'
def read_csv(name):
    with open(out/name,encoding='utf-8') as f:return list(csv.DictReader(f))
s=json.loads((out/'resumen.json').read_text(encoding="utf-8"))
r=read_csv('predicciones_ma.csv')
assert len(r)==198
for name,v in s['predicciones'].items():
    diff=[float(a[name])-float(a['IAB']) for a in r]
    assert abs(math.sqrt(statistics.mean(z*z for z in diff))-v['rmse'])<1e-10
    assert abs(statistics.mean(map(abs,diff))-v['mae'])<1e-10
pairs={(a['A'],a['B']):a for a in r}
for (a,b),fig in pairs.items():
    c=[e for e in pairs if not {a,b}.intersection(e)]
    assert len(c)==int(fig['n_ajuste'])
    x,y,z=[float(fig[t]) for t in ['IA','IB','IAB']]
    assert abs((z*z-x*x-y*y)/(2*x*y)-float(fig['cos']))<1e-11
complete=read_csv('conjuntos_ma.csv')
for line in complete:
    k=int(line['k'])
    G=line['ingredientes'].split(' | ')
    assert len(G)==k
    q=k+2*sum(float(pairs[i,j]['cos']) for i,j in itertools.combinations(G,2))
    assert abs(q-float(line['unos_G_unos']))<1e-11
    assert (q<0)==(int(line['incompatible'])==1)
for k,n,count in [(3,115,0),(4,56,55),(5,21,21),(6,4,4)]:
    group=[a for a in complete if int(a['k'])==k]
    assert len(group)==n and sum(int(a['incompatible']) for a in group)==count
for name in ['conjuntos_c1.csv','conjuntos_c2.csv']:
    assert sum(int(a['k'])==4 and int(a['incompatible']) for a in read_csv(name))==70
assert sum(a['VEC']=='nan' for a in read_csv('transferencia.csv'))==3
assert len(read_csv('remuestreo.csv'))==2000
assert len(read_csv('redes.csv'))==512
for a in read_csv('conservacion.csv'):
    assert abs(float(a['predicho'])-float(a['por_enumeracion']))<1e-12
print('Verificación correcta de las tablas, las predicciones y la enumeración.')

