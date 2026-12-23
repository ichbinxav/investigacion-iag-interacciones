"""Aciertos del rival k=2 solo donde manda EXACTAMENTE un texto ya respondido por otra politica."""
from pathlib import Path
src=(Path(__file__).with_name('rival_dos_saltos.py')).read_text().split('import itertools')[0].replace('rows=c.choose(c.load(),3205)','rows=c.choose(c.load(),350)')
exec(compile(src,__file__,'exec'))
def acierto(v,g):
    a,b=c.norm(v),c.norm(g)
    if b in ('yes','no'): return int(a.split()[:1]==[b])
    return int(bool(b) and f' {b} ' in f' {a} ')
A={m:c.read_lines(f'{RAIZ}/resultados/{m}.jsonl') for m in c.METHODS}
A.update({m:c.read_lines(f'{c.CAMP}/{m}.jsonl') for m in('full','E','B')})
r=[]
for s,p in zip(rows,P):
    z=set(plan(s,elige(s,p,1,2,2)))
    for m in c.METHODS:
        if z==set(map(tuple,s['plans'][m])):
            f=lambda k:acierto(A[k][s['id']]['answer'],s['gold']);r.append((f(m),f('prior'),f('bm25_docs'),f('full'),A[m][s['id']]['input']-tokens(s,list(z))));break
r=np.array(r);print('preguntas conocidas',len(r),'aciertos: dos saltos, prior, bm25_docs, full',r[:,:4].sum(0),'| gana/pierde a bm25_docs',((r[:,0]>r[:,2]).sum(),(r[:,0]<r[:,2]).sum()),'a prior',((r[:,0]>r[:,1]).sum(),(r[:,0]<r[:,1]).sum()),'| diferencia de tokens',abs(r[:,4]).max())
# preguntas repetidas en sentido estricto y salida
f=A['full'];ids=[s['id'] for s in rows]
rng=np.random.default_rng(23)
for m in('prior','I','C','E'):
    d=np.array([A[m][i]['output']-f[i]['output'] for i in ids]);b=[d[rng.integers(0,350,350)].mean() for _ in range(4000)];print('salida',m,d.mean().round(2),np.percentile(b,[2.5,97.5]).round(2))
