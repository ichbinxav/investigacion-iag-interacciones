import json,os,collections
for f in ['examen_original.json','examen.json','brazos.json','final.json','controles.json','ventanas.json','mps/plan.json','reparto_r1.json']:
    d=json.load(open(f)); print('==',f,type(d).__name__,len(d), str(d)[:200])
    if isinstance(d,dict):
        for a,b in list(d.items())[:12]: print('  ',a,type(b).__name__, len(b) if hasattr(b,'__len__') else b, str(b)[:200])
for f in ['mediciones.jsonl','mediciones_examen.jsonl']:
    c=collections.Counter(); 
    for i,l in enumerate(open(f)):
        x=json.loads(l); c[x['particion'],len(x['nll'])]+=1
        if i<2 or f.endswith('examen.jsonl'): print({k:(v if k!='nll' else v[:2]) for k,v in x.items()})
    print(f,c)
