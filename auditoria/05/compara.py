import json,pathlib,sys
A=pathlib.Path(__file__).resolve().parent
def d(a,b,r=''):
    if isinstance(a,dict): return [x for k in sorted(set(a)|set(b)) if 'seg' not in k for x in d(a.get(k),b.get(k),r+'/'+str(k))]
    if isinstance(a,list): return [x for i,(p,q) in enumerate(zip(a,b)) for x in d(p,q,f'{r}[{i}]')]+([] if len(a)==len(b) else [(r,'largo')])
    return [] if a==b else [(r,a,b)]
for n in ('a3_q13_q14','a6_varios','a7_resumen'):
    f=A/'iag_q_reparado/salidas'/(n+'.json'); print(n, d(json.loads((A.parents[1]/'phi/iag_q/salidas'/f.name).read_text()),json.loads(f.read_text())) or 'igual' if f.exists() else 'no hay')
