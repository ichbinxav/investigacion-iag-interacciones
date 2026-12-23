"""Comprobaciones sueltas. Uso: detalles.py CARPETA_H74 RAIZ/agentes nuevo_bfs.csv"""
import sys;sys.path[:0]=[sys.argv[1],'/'.join(__file__.split('/')[:-1])]
import csv,gzip,collections,statistics as st,random,io
A=sys.argv[2]
# 1 reloj frente a diferencias del tramo final en H66-B
for n in (7,8,9):
    d=collections.defaultdict(lambda:collections.defaultdict(list))
    for r in csv.DictReader(io.TextIOWrapper(gzip.open(f'{A}/cz_h65_h66/datos/t{n}.csv.gz'))):d[int(r['mode'])][int(r['seed'])].append(float(r['tail']))
    riv=-5040 if n==7 else -40320;m=lambda k:[st.median(v) for v in d[k].values()]
    a,b=m(72),m(riv);print('tramo final n',n,'modo 72 %.3f us, rival %.3f us, diferencia %.3f us = %.1f pasos de reloj de 0,0417 us; valores distintos del modo 72: %d; repeticiones %d'%(st.mean(a),st.mean(b),st.mean(b)-st.mean(a),(st.mean(b)-st.mean(a))/.0417,len(set(a)),len(next(iter(d[72].values())))))
# 2 extrapolacion de la BFS dentro de una misma tanda
c=collections.defaultdict(list)
for r in csv.DictReader(open(sys.argv[3])):
    if r['kind']!='kind' and r['modo'] in('0','2'):c[r['modo'],r['kind'],r['dup'],r['Q']].append(float(r['us']))
for k in '01':
    for d in ('4','16','64','256'):
        q=lambda m,Q:st.mean(c[m,k,d,Q]);print('BFS',k,d,'medida con 200.000 / 200 veces la de 1.000 = %.2f | con 20.000: %.2f'%(q('2','200000')/200/q('2','1000'),q('2','20000')/20/q('2','1000')))
# 3 consultas a partir de las que el cociente del autor alcanza a la BFS (recta entre 1.000 y 20.000)
u=collections.defaultdict(list)
for f in 'r0','r1':
    for r in csv.DictReader(open(f'{A}/cz_h74/{f}.csv')):
        if r['kind']!='kind':u[r['kind'],int(r['dup']),int(r['Q']),int(r['modo'])].append(float(r['us']))
o=[]
for k in '01':
    for d in (4,16,64,256):
        g=lambda Q,m:st.mean(u[k,d,Q,m]);x=[(g(20000,m)-g(1000,m))/19000 for m in(1,2)];y=[g(1000,m)-1000*p for m,p in zip((1,2),x)];o.append((y[0]-y[1])/(x[1]-x[0]))
print('amortizacion',[round(v) for v in o])
