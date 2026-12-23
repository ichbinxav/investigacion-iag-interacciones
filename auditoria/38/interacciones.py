"""Pone a prueba el veredicto de Interacciones con las respuestas ya guardadas (no genera nada)."""
import json,gzip,re,string,math
from pathlib import Path
O=Path('/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/outputs');I=O/'Benchmarks/Mac_Qwen/Interacciones'
def norm(a):
    a=a.lower().translate(str.maketrans('','',string.punctuation));return ' '.join(re.sub(r'\b(a|an|the)\b',' ',a).split())
G={s['id']:norm(s['gold']) for s in map(json.loads,gzip.open(O/'Interacciones_LXX/IX_Lanzar/questions.jsonl.gz','rt'))}
R={p.stem:{r['id']:r for r in map(json.loads,p.read_text().splitlines())} for p in sorted(I.glob('*.jsonl'))}
F=R['full']
def em(r):return r['em']==1
def cont(r):return f" {G[r['id']]} " in f" {norm(r['answer'])} "
def yn(k):return G[k] in('yes','no')
def mc(l,g):
    n=l+g;return min(1,2*sum(math.comb(n,j) for j in range(min(l,g)+1))/2**n) if n else 1
def row(m,f,keys,lab):
    a={k for k in keys if f(F[k])};b={k for k in keys if f(R[m][k])};l,g=len(a-b),len(b-a)
    print(f'{m:4} {lab:34} n={len(keys)} completo={len(a)} metodo={len(b)} perdidos={l} ganados={g} McNemar p={mc(l,g):.2g}')
for m in('E','B'):
    K=[k for k in R[m] if k in F];N=[k for k in K if not yn(k)]
    row(m,em,K,'coincidencia exacta');row(m,cont,K,'contiene la respuesta');row(m,cont,N,'contiene, sin si/no')
    short=[k for k in N if F[k]['output']<32 and R[m][k]['output']<32];row(m,cont,short,'contiene, sin si/no ni truncadas')
print('EM en preguntas de si/no, contexto completo:',sum(em(F[k]) for k in F if yn(k)),'de',sum(map(yn,F)))
print('respuestas cortadas a 32 tokens:',{m:round(sum(r['output']>=32 for r in R[m].values())/len(R[m]),4) for m in('full','E','B')})
P=[m for m in R if len(R[m])==8]
print('politicas con 8 preguntas:',len(P),'| descartadas solo por wiki:7766:',sum([k for k in R[m] if em(F[k]) and not em(R[m][k])]==['wiki:7766'] for m in P),'| su respuesta contiene la correcta:',sum(cont(R[m]['wiki:7766']) for m in P))
# suelo de ruido: el mismo prompt exacto evaluado dos veces en lotes distintos
d=n=x=y=0;ex=[]
for a,b in (('full','E'),('full','B'),('E','B')):
    n=d=x=y=0
    for k in R[a].keys()&R[b].keys():
        p,q=R[a][k],R[b][k]
        if p['prompt_sha256']==q['prompt_sha256']:
            n+=1;d+=p['answer']!=q['answer'];x+=em(p)!=em(q);y+=cont(p)!=cont(q)
    print(f'mismo prompt en {a} y {b}: {n}, texto distinto {d}, cambia EM {x}, cambia contiene {y}')
