"""Compara mundos repetidos de join_final con lo publicado, sin tiempos. Uso: compara_join.py publicado repetido..."""
import json,sys
def f(r):return {g:{k:v for k,v in x.items() if k!='query_ns'} for g,x in r['results'].items()},r['entries']
P={(r['kind'],r['seed'],r['mode']):f(r) for r in json.load(open(sys.argv[1]))['rows']}
ok=n=0;s=set()
for a in sys.argv[2:]:
    for r in json.load(open(a))['rows']:
        k=(r['kind'],r['seed'],r['mode']);assert k in P,k
        n+=1;ok+=P[k]==f(r);s.add(k[:2])
print('filas iguales',ok,'de',n,'; mundos',len(s),'de 60')
