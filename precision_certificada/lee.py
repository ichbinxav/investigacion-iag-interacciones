import json,os
for l in open(os.path.dirname(os.path.abspath(__file__))+'/medidas.jsonl'):
    r=json.loads(l); print('\nK',r['K'],'n',r['n'],'violaciones',r['violaciones'],'margen mediano',round(r['margen_mediano'],2))
    for k,v in r.items():
        if isinstance(v,dict): print('  ',k,v)
