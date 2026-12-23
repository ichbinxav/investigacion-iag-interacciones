"""Rival sin entrenar que faltaba: BM25 por documentos con el titulo y un segundo salto
(suma puntos al documento cuyo titulo aparece en los ya elegidos). Sin etiquetas en la eleccion.
Los pesos se eligen con las 2.855 preguntas FUERA de las 350 y se informan en las 350.
Mide evidencia y tokens, NO aciertos: no genera respuestas."""
import sys,re,math,os,json
os.environ['TOKENIZERS_PARALLELISM']='false'
from pathlib import Path
from collections import Counter
import numpy as np
from tokenizers import Tokenizer
RAIZ=Path(__file__).resolve().parents[2]/'politicas_contexto'
sys.path.insert(0,str(RAIZ)); import common as c
MD='/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/work/mac_campaign/model/tokenizer.json'
tok=Tokenizer.from_file(MD)
rows=c.choose(c.load(),3205)
STOP=set('a an the of in on at to for and or is was were are be been by with from as that which who whom whose what when where how did do does it its his her he she they their this these those than has have had not both same'.split())
ws=lambda s:[w for w in re.findall(r'[^\W_]+',s.lower()) if w not in STOP]
limpia=lambda t:re.sub(r'\s*\(.*?\)','',t)
def tokens(s,plan):
    p='<|im_start|>system\nYou are Qwen, created by Alibaba Cloud. You are a helpful assistant.<|im_end|>\n<|im_start|>user\n'+c.text(s,c.render(dict(s,plans={'x':plan}),'x'))+'<|im_end|>\n<|im_start|>assistant\n'
    return len(tok.encode(p,add_special_tokens=False).ids)
def prep(s):
    q=set(ws(s['question']));T=[ws(limpia(t)) for t in s['titles']];D=[t+ws(' '.join(b)) for t,b in zip(T,s['sentences'])]
    n=len(D);df=Counter(w for d in D for w in set(d));L=sum(map(len,D))/n;bm=[]
    for d in D:
        f=Counter(d);bm.append(sum(math.log(1+(n-df[w]+.5)/(df[w]+.5))*f[w]*2.2/(f[w]+1.2*(.25+.75*len(d)/L)) for w in q if f[w]))
    bm=np.array(bm);bm=bm/max(bm.max(),1e-9)
    tq=np.array([len(set(t)&q)/max(1,len(set(t))) for t in T])
    # M[i,j]: el titulo de j aparece en el texto de i
    txt=[' '+' '.join(re.findall(r'[^\W_]+',' '.join(b).lower()))+' ' for b in s['sentences']]
    tt=[' '+' '.join(re.findall(r'[^\W_]+',limpia(t).lower()))+' ' for t in s['titles']]
    M=np.array([[float(i!=j and len(tt[j])>4 and tt[j] in txt[i]) for j in range(n)] for i in range(n)])
    return bm,tq,M
P=[prep(s) for s in rows]
def elige(s,P,a,b,k):
    n=len(s['titles'])
    if len(set(s['titles']))<n: return list(range(n)) # mismo recurso que usa 'prior'
    bm,tq,M=P;sel=[]
    base=bm+a*tq
    while len(sel)<min(k,n):
        sc=base+(b*M[sel].max(0) if sel else 0); sc=sc.copy(); sc[sel]=-9
        sel.append(int(sc.argmax()))
    return sel
def cubre(s,plan):
    p=set(map(tuple,plan));need=hit=0
    for t,l in zip(s['support']['title'],s['support']['sent_id']):
        js=[j for j,x in enumerate(s['titles']) if x==t and 0<=l<len(s['sentences'][j])]
        if js: need+=1;hit+=any((j,l) in p for j in js)
    return int(need>0 and hit==need)
plan=lambda s,sel:[(j,l) for j in sel for l in range(len(s['sentences'][j]))]
import itertools
dev,ex=range(350,3205),range(350)
C={}
def cob(par,R): return np.mean([C.setdefault((par,i),cubre(rows[i],plan(rows[i],elige(rows[i],P[i],*par)))) for i in R])
out=[('ajuste (2.855) elige pesos por numero de documentos k; examen = 350','','','','')]
print(out[0][0]);print('%-34s %8s %8s %8s'%('metodo','cob.2855','cob.350','tokens350'))
def linea(n,f):
    print('%-34s %7.1f%% %7.1f%% %8.0f'%(n,100*np.mean([cubre(rows[i],f(i)) for i in dev]),100*np.mean([cubre(rows[i],f(i)) for i in ex]),np.mean([tokens(rows[i],f(i)) for i in ex])),flush=True)
for m in('full','prior','bm25_docs','I'): linea(m,lambda i:rows[i]['plans'][m])
G=list(itertools.product((0,.5,1,2),(0,.5,1,2)))
S={}
for k in(2,3,4,5):
    linea(f'BM25 un salto k={k}',lambda i:plan(rows[i],elige(rows[i],P[i],0,0,k)))
    best=max(G,key=lambda g:cob((*g,k),dev));S[k]=best
    linea(f'dos saltos k={k} titulo={best[0]} enlace={best[1]}',lambda i:plan(rows[i],elige(rows[i],P[i],*best,k)))
# Donde el rival manda exactamente el mismo texto que prior/bm25_docs/full la respuesta ya se conoce
for k in(2,3,4):
    igual=Counter()
    for i in ex:
        z=set(plan(rows[i],elige(rows[i],P[i],*S[k],k)))
        for m in('prior','bm25_docs','full'):
            if z==set(map(tuple,rows[i]['plans'][m])): igual[m]+=1
    print('k',k,'mismo contexto que',dict(igual))
print('pesos',S)
