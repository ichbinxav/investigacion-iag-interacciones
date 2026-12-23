"""H140: elegir trayectoria, orden y metodo publicado en las MISMAS 200 redes (50000-50199). Uso: h140_mismas_redes.py RAIZ carpeta_con_salidas_de_t2"""
import sys,json,gzip,csv
import numpy as np
act={int(d['seed']):128+int(d['lecturas'])+int(d['impuestos']) for d in csv.DictReader(gzip.open(sys.argv[1]+'/agentes/cz_h130_h140/rivales_nuevas.csv.gz','rt')) if d['metodo']=='A1_activo'}
F=[r for s in (50000,50050,50100,50150) for r in json.load(open(f'{sys.argv[2]}/r{s}.json'))]
A=np.array([act[50000+i] for i in range(200)],float);g=np.random.default_rng(15);ix=g.integers(0,200,(5000,200))
print('redes',len(F),'metodo publicado %.1f (ahorro %.2f %%)'%(A.mean(),100*(1-A.mean()/1152)))
for m in ('elige por bits/lectura','perezoso en orden','plan2'):
    c=np.array([r[m] for r in F],float);d=(c-A)[ix].mean(1)
    print(m,'%.1f (ahorro %.2f %% frente a leerlo todo) menos publicado [%.1f; %.1f]'%(c.mean(),100*(1-c.mean()/1152),*np.quantile(d,[.025,.975])),'%.1f %% menos'%(100*(1-c.mean()/A.mean())))
