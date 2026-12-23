import json
for x in ['digitos','decreciente','isotropo']:
    a=json.load(open(f'res_{x}.json'))[x]
    try: b=json.load(open(f'riv_{x}.json'))
    except Exception: b={}; print('(faltan rivales2)')
    c=a['cascada_int8_examen'];m=min([v['bytes'] for v in b.values()]+[a[k]['bytes'] for k in('1bit_reord','int8_reord','pca_int8_reord')])
    l=a['listas']; r=min(l['fijo']['examen']['frac'],l['centro']['examen']['frac'])
    print(x,'mejor',m,*('%s=%.3f'%z for z in [('cas/plano',c['bytes']/a['plano']),('cas/int8',c['bytes']/a['int8_reord']['bytes']),('cas/mejor',c['bytes']/m),('cas/min',c['bytes']/c['minimo']),('min/mejor',c['minimo']/m),('f32 cas/min',a['cascada_f32_examen']['bytes']/a['cascada_f32_examen']['minimo']),('cota/rival listas',l['cota']['examen']['frac']/r)]))
