import csv,sys,math,numpy as np
rows=[r for f in sys.argv[1:] for r in csv.DictReader(open(f))]
def wil(k,n,z=1.96):
    p=k/n;c=(p+z*z/2/n)/(1+z*z/n);h=z*math.sqrt(p*(1-p)/n+z*z/4/n/n)/(1+z*z/n);return f'{100*(c-h):.1f}-{100*(c+h):.1f}'
print('tipo;modo;n;falsas%;IC95;aviso%;lecturas;error medio de la falsa %;control mediana;control p95;sin alarma en 200000')
ord_=list(dict.fromkeys((r['tipo'],r['modo']) for r in rows))
for t,m in ord_:
    z=[r for r in rows if r['tipo']==t and r['modo']==m];F=[r for r in z if r['estado']=='falsa'];n=len(z)
    s=f"{t};{m};{n};{100*len(F)/n:.1f};{wil(len(F),n)};{100*sum(r['estado']=='aviso' for r in z)/n:.1f};{np.mean([int(r['lecturas']) for r in z]):.2f}"
    if F:
        p=np.array([int(r['primera_alarma']) for r in F],float);p[p<0]=np.inf
        s+=f";{100*np.mean([float(r['error']) for r in F]):.2f};{np.quantile(p,.5,method='higher'):.0f};{np.quantile(p,.95,method='higher'):.0f};{int(np.isinf(p).sum())}"
    print(s)
