"""Consultas a partir de las que el cociente del autor alcanza a la BFS directa, con BFS medida entera. Uso: nuevo_bfs.csv"""
import csv,sys,collections,statistics as st
u=collections.defaultdict(list)
for r in csv.DictReader(open(sys.argv[1])):
    if r['kind']!='kind':u[r['kind'],int(r['dup']),int(r['Q']),int(r['modo'])].append(float(r['us']))
for k in '01':
    for d in (4,16,64,256):
        g=lambda Q,m:st.mean(u[k,d,Q,m]);p=[(g(20000,m)-g(1000,m))/19000 for m in(1,2)];y=[g(1000,m)-1000*q for m,q in zip((1,2),p)]
        print(k,d,'cruce %.0f consultas'%((y[0]-y[1])/(p[1]-p[0])),'| a 1.000: cociente %.0f us, BFS %.0f us | a 20.000: %.0f y %.0f'%(g(1000,1),g(1000,2),g(20000,1),g(20000,2)))
