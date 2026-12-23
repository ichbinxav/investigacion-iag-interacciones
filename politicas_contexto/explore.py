import gzip, json, sys
from collections import Counter
p='/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/outputs/Interacciones_LXX/IX_Lanzar/questions.jsonl.gz'
rows=[json.loads(l) for l in gzip.open(p,'rt',encoding='utf-8')]
print(len(rows))
s=rows[0]
print(sorted(s.keys()))
print('domain counter', Counter(r['domain'] for r in rows))
print('question', s['question'][:120])
print('gold', s['gold'])
print('titles n', len(s['titles']), 'sentences n', len(s['sentences']))
print('support type', type(s['support']), repr(s['support'])[:300])
print('plans keys', sorted(s['plans'].keys()))
for k in sorted(s['plans']):
    print(' ', k, len(s['plans'][k]), repr(s['plans'][k])[:120])
