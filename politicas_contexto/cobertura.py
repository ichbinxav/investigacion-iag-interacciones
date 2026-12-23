import sys; sys.path.insert(0,"/private/tmp/claude-501/s/042050857586/scratchpad/politicas")
import common, json
from collections import Counter
rows=common.load()
bad_title=0; bad_sent=0; dup_title=0; nsup=Counter(); total_pairs=0
for s in rows:
    t=s['titles']
    if len(set(t))!=len(t): dup_title+=1
    idx={x:i for i,x in enumerate(t)}
    sup=s['support']
    nsup[len(sup['title'])]+=1
    for ti,si in zip(sup['title'],sup['sent_id']):
        total_pairs+=1
        if ti not in idx: bad_title+=1; continue
        j=idx[ti]
        if not (0<=si<len(s['sentences'][j])): bad_sent+=1
print('rows',len(rows),'dup_title_rows',dup_title,'support pairs',total_pairs,
      'title not found',bad_title,'sent out of range',bad_sent)
print('support size distribution',dict(nsup))
# coverage per method, over the whole bank
print()
print('method  cobertura_total  frases_cubiertas')
for m in common.METHODS:
    full_cov=0; frac=0.0; n=0
    for s in rows:
        idx={x:i for i,x in enumerate(s['titles'])}
        plan=set(map(tuple,s['plans'][m]))
        need={(idx[ti],si) for ti,si in zip(s['support']['title'],s['support']['sent_id'])
              if ti in idx and 0<=si<len(s['sentences'][idx[ti]])}
        if not need: continue
        n+=1
        hit=len(need&plan)
        frac+=hit/len(need)
        full_cov+= (hit==len(need))
    print(f'{m:11s} {full_cov/n:.4f}  {frac/n:.4f}   (n={n})')
