import sys,json,collections
R=[json.loads(l) for f in sys.argv[1:] for l in open(f)]
T=collections.defaultdict(lambda:collections.Counter())
for r in R:
    c=T[r['met']];c['n']+=1;c['mal']+=1-r['ok']
    for k in('consultas','entrada','salida','rondas','cpu'):c[k]+=r[k]
    c[r['fam']]+=r['consultas']
    for j,x in enumerate(r.get('fases',[])):c['f%d'%j]+=x
F=['una','dos','ancha','perfil','tarde']
print('metodo          n mal consultas  entrada    salida rondas cpu |',*F,'| aprender analizar probar')
for k,c in sorted(T.items(),key=lambda z:z[1]['consultas']/z[1]['n']):
    print(f"{k:15s}{c['n']:5d} {c['mal']:2d} {c['consultas']:8d} {c['entrada']:9d} {c['salida']:10d} {c['rondas']:5d} {c['cpu']:6.0f} |",*[c[f] for f in F],'|',c['f0'],c['f1'],c['f2'])
