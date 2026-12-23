import json,numpy as np,os
g=np.random.default_rng(8800012)
for k in (4,5,6):
    f=[x for q in (2,3) if os.path.exists(f't12_{k}_{q}.json') for x in json.load(open(f't12_{k}_{q}.json'))['filas']]
    if not f:continue
    t=np.array([x['prev']+sum(x['trans'][:6]) for x in f],float);c=np.array([sum(x['conj'][:6]) for x in f],float);fr=np.array([sum(x['frio'][:6]) for x in f],float)
    ix=g.integers(0,len(f),(10000,len(f)));d=c-t;b=d[ix].mean(1)
    print('grupo supuesto <=',k,'mundos',len(f),'frio %.2f'%fr.mean(),'transferencia+aprendizaje %.2f'%t.mean(),'conjunto %.2f'%c.mean(),'dif %.2f [%.2f; %.2f]'%(d.mean(),*np.quantile(b,[.025,.975])),'gana/empata/pierde',(d<0).sum(),(d==0).sum(),(d>0).sum())
