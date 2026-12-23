import gzip, json, hashlib, re, string
from collections import Counter
BANK='/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/work/audit_interacciones/IX_Lanzar/questions.jsonl.gz'
CAMP='/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/outputs/Benchmarks/Mac_Qwen/Interacciones'
METHODS=['full','E','B','L','A','C','D','prior','crossfit','bm25_docs','A_bm25','A_tfidf','A_rrf','B_bm25','B_tfidf','B_rrf','F','G','H','I','J','K']
def load():
    r=[json.loads(l) for l in gzip.open(BANK,'rt',encoding='utf-8')]
    assert len(r)==len(set(s['id'] for s in r))==3205
    return r
def choose(r,limit):
    return sorted(r,key=lambda s:hashlib.sha256(('LXVIII-20261222-'+s['id']).encode()).hexdigest())[:limit]
def norm(a):
    a=a.lower().translate(str.maketrans('','',string.punctuation))
    return ' '.join(re.sub(r'\b(a|an|the)\b',' ',a).split())
def metrics(v,g):
    a,b=norm(v).split(),norm(g).split()
    common=sum((Counter(a)&Counter(b)).values())
    return int(a==b),2*common/(len(a)+len(b)) if a or b else 1.0
def contains(v,g):
    a,b=norm(v),norm(g)
    if not b: return int(not a)
    return int(b in a)
def render(s,name):
    t,b=s['titles'],s['sentences'];p=sorted(set(map(tuple,s['plans'][name])))
    return '\n'.join(t[j]+'\n'+''.join(b[j][l] for a,l in p if a==j) for j in sorted(set(a for a,l in p)))
def text(s,c):
    return 'Answer the question with the shortest correct answer only.\nQuestion: '+s['question']+'\nContext: '+c
def read_lines(path):
    import os
    if not os.path.exists(path): return {}
    r={}
    for l in open(path,encoding='utf-8'):
        l=l.strip()
        if not l: continue
        s=json.loads(l); r[s['id']]=s
    return r
