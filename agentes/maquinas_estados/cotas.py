import json,sys,collections
T=collections.defaultdict(collections.Counter)
for f in sys.argv[1:]:
    for l in open(f):
        r=json.loads(l);c=T[r['N']];c[r['met']]+=r['consultas'];c['n_'+r['met']]+=1;c['mal']+=1-r['ok']
for N,c in sorted(T.items()):print('cota',N,'automatas',c['n_compacto'],'errores',c['mal'],{m:(c[m],round(c['compacto']/c[m],3)) for m in('compacto','TTT:Wp+:azar','TTT:HSI:azar','L*:HSI:azar')},'completos' if len({c['n_'+m] for m in('compacto','TTT:Wp+:azar','TTT:HSI:azar','L*:HSI:azar')})==1 else 'INCOMPLETO')
