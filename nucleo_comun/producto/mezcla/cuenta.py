import json, numpy as np
D=[json.loads(l) for l in open('digitos.jsonl')]
print('no finitos',sum(not np.isfinite(v[:2]).all() for x in D for v in x['res'].values()))
for a in (0,4,16):
    d=[x['res'] for x in D if x['a']==a]; g=lambda k:np.array([r[k][0] for r in d])
    print(a,'repartos con >=50%: LP',(g('101')<=.5).sum(),'LBP',(g('111')<=.5).sum(),'| LBP peor que LP',(g('111')>g('101')+1e-9).sum(),'mejor',(g('111')<g('101')-1e-9).sum())
    # multiplicaciones si se rehace la cuenta en cada escalón, frente a 64
