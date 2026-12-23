from statistics9 import *
s=stats()
for k,x in s.items():
 if k.endswith('local'):print(k,{key:round(v,5) if isinstance(v,float) else v for key,v in x.items() if not key.startswith('rate') and key!='envelope'})
 if 'vsbase' in x:
    print(k,x['size'],round(x['bpw'],6))
    for k2 in ['vs4','vsbase','vsref','vspick','vsall']:
        if k2 not in x:continue
        y=x[k2];print('  ',k2,*(round(y[t],4) for t in ['ppl','pct','accuracy','dpp']),np.round(y['pct_q025_950_975'],3),y['wins'])
