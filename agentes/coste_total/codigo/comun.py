import gzip,json,hashlib,re,string,math,os,sys
from collections import Counter
import numpy as np
W='/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/'
BANK=W+'work/audit_interacciones/IX_Lanzar/questions.jsonl.gz'
CAMP=W+'outputs/Benchmarks/Mac_Qwen/Interacciones/'
AQUI=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
POL=os.path.join(os.path.dirname(os.path.dirname(AQUI)),'politicas_contexto','resultados')+'/'
MODEL=W+'work/mac_campaign/model'
RES=AQUI+'/resultados/'
def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(1<<20),b''):h.update(b)
    return h.hexdigest()
def load():
    r=[json.loads(l) for l in gzip.open(BANK,'rt',encoding='utf-8')]
    assert len({s['id'] for s in r})==3205
    return sorted(r,key=lambda s:hashlib.sha256(('LXVIII-20261222-'+s['id']).encode()).hexdigest())
def norm(a):
    a=a.lower().translate(str.maketrans('','',string.punctuation))
    return ' '.join(re.sub(r'\b(a|an|the)\b',' ',a).split())
def contains(v,g):
    a,b=norm(v),norm(g); return int(b in a) if b else int(not a)
def exact(v,g): return int(norm(v).split()==norm(g).split())
def render_plan(s,plan):
    t,b=s['titles'],s['sentences'];p=sorted(set(map(tuple,plan)))
    return '\n'.join(t[j]+'\n'+''.join(b[j][l] for a,l in p if a==j) for j in sorted({a for a,l in p}))
def render(s,name): return render_plan(s,s['plans'][name])
def text(s,c): return 'Answer the question with the shortest correct answer only.\nQuestion: '+s['question']+'\nContext: '+c
def lines(p):
    r={}
    if os.path.exists(p):
        for l in open(p,encoding='utf-8'):
            if l.strip():
                x=json.loads(l); r[x['id']]=x
    return r
def policy(m):
    a=lines(CAMP+m+'.jsonl'); b=lines(POL+m+'.jsonl')
    return a if len(a)>=len(b) else b
def mcnemar(b,c):
    n=b+c
    return 1.0 if n==0 else min(1.0,2*sum(math.comb(n,i) for i in range(min(b,c)+1))/2**n)
def cov(s,plan):
    plan=set(map(tuple,plan));need=hit=0
    for ti,si in zip(s['support']['title'],s['support']['sent_id']):
        js=[j for j,x in enumerate(s['titles']) if x==ti and 0<=si<len(s['sentences'][j])]
        if not js: continue
        need+=1;hit+=any((j,si) in plan for j in js)
    return hit==need
