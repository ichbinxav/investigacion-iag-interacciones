"""Auditoria 23. Recalcula politicas_contexto desde las respuestas guardadas. No genera nada ni escribe nada.
Uso: python -I -B comprobar.py"""
import sys,json,math,hashlib,os
from pathlib import Path
import numpy as np
RAIZ=Path(__file__).resolve().parents[2]/'politicas_contexto'
sys.path.insert(0,str(RAIZ)); import common as c
D=str(RAIZ/'resultados')
rows=c.load(); by={s['id']:s for s in rows}; orden=[s['id'] for s in c.choose(rows,3205)]; ids=orden[:350]
A={m:c.read_lines(f'{D}/{m}.jsonl') for m in c.METHODS}
for m in ('full','E','B'): A[m]=c.read_lines(f'{c.CAMP}/{m}.jsonl')
def acierto(v,g):
    "Palabras completas; en si/no, la primera palabra."
    a,b=c.norm(v),c.norm(g)
    if b in ('yes','no'): return int(a.split()[:1]==[b])
    return int(bool(b) and f' {b} ' in f' {a} ')
def mc(x,y):
    l=int((x>y).sum());w=int((y>x).sum());n=l+w
    p=min(1,2*sum(math.comb(n,i) for i in range(min(l,w)+1))/2**n) if n else 1
    return f'gana {w} pierde {l} p={p:.2g}',p
def ic(d,B=5000):
    r=np.random.default_rng(23);s=[d[r.integers(0,len(d),len(d))].mean() for _ in range(B)]
    return '%+.1f [%+.1f a %+.1f]'%tuple(100*x for x in(d.mean(),*np.percentile(s,[2.5,97.5])))
print('1. HUELLAS DE LOS PROMPTS (plantilla Qwen escrita a mano)')
bad=tot=0
for m in c.METHODS:
    for i,v in A[m].items():
        p='<|im_start|>system\nYou are Qwen, created by Alibaba Cloud. You are a helpful assistant.<|im_end|>\n<|im_start|>user\n'+c.text(by[i],c.render(by[i],m))+'<|im_end|>\n<|im_start|>assistant\n'
        tot+=1; bad+=hashlib.sha256(p.encode()).hexdigest()!=v['prompt_sha256']
print('  no cuadran',bad,'de',tot)
print('2. RESUMEN PUBLICADO frente a recalculo')
dif=0
for l in open(D+'/resumen.jsonl'):
    r=json.loads(l);a=A[r['method']]
    dif+=r['cont']!=sum(c.contains(a[i]['answer'],by[i]['gold']) for i in ids)
    dif+=r['em']!=sum(c.metrics(a[i]['answer'],by[i]['gold'])[0] for i in ids)
    dif+=r['input_total']!=sum(a[i]['input'] for i in ids)
print('  celdas distintas',dif,'de 66')
Q={m:np.array([acierto(A[m][i]['answer'],by[i]['gold']) for i in ids]) for m in c.METHODS}
print('3. HOLM sobre las 21 comparaciones con full y las 20 con bm25_docs')
for ref in('full','bm25_docs'):
    ps=sorted((mc(Q[ref],Q[m])[1],m) for m in Q if m!=ref);k=len(ps);mx=0;ok=[]
    for j,(p,m) in enumerate(ps):
        mx=max(mx,p*(k-j))
        if mx<.05 : ok.append(m)
    print('  frente a',ref,'pasan',len(ok),ok,'| p menor',ps[0], '| prior ajustada o no:', [round(p,4) for p,m in ps if m=='prior'])
print('4. E y B frente a full en TODO lo que hay generado, con estos aciertos')
for m,sel in(('E',orden),('E',orden[350:]),('B',[i for i in orden if i in A['B']]),('B',[i for i in orden[350:] if i in A['B']])):
    x=np.array([acierto(A['full'][i]['answer'],by[i]['gold']) for i in sel]);y=np.array([acierto(A[m][i]['answer'],by[i]['gold']) for i in sel])
    print('  ',m,'n',len(sel),'full',x.sum(),m,y.sum(),mc(x,y)[0],ic(y-x))
    for d in('wiki','hot'):
        z=np.array([by[i]['domain']==d for i in sel]);print('      ',d,z.sum(),x[z].sum(),y[z].sum(),mc(x[z],y[z])[0])
print('5. LEER MENOS O QUITAR ESTORBO: mismo recorte, distinta seleccion')
def cubre(i,m):
    s=by[i];p=set(map(tuple,s['plans'][m]));need=hit=0
    for t,l in zip(s['support']['title'],s['support']['sent_id']):
        js=[j for j,x in enumerate(s['titles']) if x==t and 0<=l<len(s['sentences'][j])]
        if js: need+=1;hit+=any((j,l) in p for j in js)
    return need and hit==need
for m,r in(('A','A_bm25'),('A','A_tfidf'),('B','B_bm25'),('B','B_tfidf'),('prior','bm25_docs')):
    z=np.array([bool(cubre(i,r) and cubre(i,m)) for i in ids])
    print('  ',m,'/',r,'tokens',round(np.mean([A[m][i]['input'] for i in ids])),round(np.mean([A[r][i]['input'] for i in ids])),'| todas',Q[m].sum(),Q[r].sum(),mc(Q[r],Q[m])[0],'| con evidencia completa en los dos: n',z.sum(),'full',Q['full'][z].sum(),m,Q[m][z].sum(),r,Q[r][z].sum(),mc(Q[r][z],Q[m][z])[0],'; rival vs full',mc(Q['full'][z],Q[r][z])[0])
print('6. CONTROL: preguntas cuya solucion ya esta en la pregunta (elegir entre dos)')
z=np.array([acierto(by[i]['question'],by[i]['gold'])==1 or c.norm(by[i]['gold']) in('yes','no') for i in ids])
print('   n',z.sum())
for m in('full','prior','I','C','bm25_docs','A_bm25'): print('  ',m,'en ellas',Q[m][z].sum(),'fuera',Q[m][~z].sum(),'fuera frente a full',mc(Q['full'][~z],Q[m][~z])[0])
