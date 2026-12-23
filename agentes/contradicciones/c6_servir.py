# Tiempos de WL27: mediana conjunta de los pasos 5 a 16 de las tres rondas (el programa descarta los 4 primeros)
import json,sys,statistics as s,collections
c=collections.defaultdict(list)
for l in open(sys.argv[1]+'/wl27_prueba/servir.jsonl'):
    r=json.loads(l)
    for b in('B1','B16'): c[r['modo'],b]+=r[b]['crudo'][4:]
for k,v in c.items(): print(k,len(v),round(s.median(v),1),'ms')
