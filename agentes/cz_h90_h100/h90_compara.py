import csv,sys
from statistics import median,mean
def L(f):
    d={};c={}
    for r in csv.DictReader(open(f)):
        d.setdefault((r['block'],r['mode'],r['seed']),[]).append(float(r['us']));c[r['block'],r['seed']]=(r['certified_at'],r['passive_cert'])
    return d,c
(a,ca),(b,cb)=L(sys.argv[1]),L(sys.argv[2]);k=[x for x in cb if x[0]=='1']
print('semillas',len(k),'recuentos de consultas identicos a los publicados',sum(ca[x]==cb[x] for x in k),'medias activas/pasivas',mean(int(cb[x][0]) for x in k),mean(int(cb[x][1]) for x in k))
for bl in ('1','16','256','4096'):
    v=[mean(median(t) for q,t in b.items() if q[:2]==(bl,m)) for m in '012'];print('lote',bl,'us global/compacta/programa',[round(x,3) for x in v],'ahorro del programa frente a la mejor tabla %.1f %%'%(100*(1-v[2]/min(v[:2]))))
