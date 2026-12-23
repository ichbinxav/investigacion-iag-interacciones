import gzip, json, hashlib
from collections import defaultdict
p='/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/outputs/Interacciones_LXX/IX_Lanzar/questions.jsonl.gz'
rows=[json.loads(l) for l in gzip.open(p,'rt',encoding='utf-8')]
METHODS=['full','E','B','L','A','C','D','prior','crossfit','bm25_docs','A_bm25','A_tfidf','A_rrf','B_bm25','B_tfidf','B_rrf','F','G','H','I','J','K']
def render(s,name):
    t,b=s['titles'],s['sentences'];pl=sorted(set(map(tuple,s['plans'][name])))
    return '\n'.join(t[j]+'\n'+''.join(b[j][l] for a,l in pl if a==j) for j in sorted(set(a for a,l in pl)))
# hash of all rendered contexts per method
h={m:hashlib.sha256() for m in METHODS}
for s in rows:
    for m in METHODS:
        h[m].update(render(s,m).encode()); h[m].update(b'\x00')
groups=defaultdict(list)
for m in METHODS: groups[h[m].hexdigest()].append(m)
for k,v in groups.items(): print(v)
