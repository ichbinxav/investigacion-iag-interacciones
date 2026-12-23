import csv,sys,numpy as np
rows=[r for f in sys.argv[1:] for r in csv.DictReader(open(f))]
seeds=sorted({r['seed'] for r in rows});n=len(seeds);rg=np.random.default_rng(3);ix=rg.integers(0,n,(4000,n))
D={}
for r in rows:D.setdefault((r['metodo'],int(r['t'])),{})[r['seed']]=r
def v(k,c):return np.array([float(D[k][s][c]) for s in seeds])
fam=np.array([int(D['active',16][s]['familia']) for s in seeds])
def ic(d):q=d[ix].mean(1);return f'{d.mean():+.3f} [{np.quantile(q,.025):+.3f},{np.quantile(q,.975):+.3f}]'
print('mundos',n)
print('t=16: metodo; funciones exactas de',6*n,'; por familia valvulas/rotores/balanzas; bits; recuentos totales; ahorro recuentos vs 64; dif exactas por mundo vs activo; dif recuentos vs activo')
for k in sorted(D):
    if k[1]==16:
        e=v(k,'exactas');c=v(k,'recuentos')
        print(k[0],int(e.sum()),[int(e[fam==f].sum()) for f in (0,1,2)],int(v(k,'bits').sum()),int(c.sum()),f'{100*(1-c.mean()/64):.2f}%',ic(e-v(('active',16),'exactas')),ic(c-v(('active',16),'recuentos')))
print('recuentos medios (prefijo+certificado) segun prefijo; individual=64')
print('sin prefijo',v(('sin_prefijo',0),'recuentos').mean(),'cold',v(('sin_prefijo_cold',0),'recuentos').mean())
for m in('active','primary','random','geometry'):print(m,{t:round(v((m,t),'recuentos').mean(),2) for t in(4,8,12,16,24,32)})
