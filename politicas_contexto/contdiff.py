import sys; sys.path.insert(0,"/private/tmp/claude-501/s/042050857586/scratchpad/politicas")
import common, os
rows={s['id']:s for s in common.load()}
full=common.read_lines(os.path.join(common.CAMP,'full.jsonl'))
def lax(v,g): return g.strip().lower() in v.lower()
a=sum(common.contains(v['answer'],rows[k]['gold']) for k,v in full.items())
b=sum(lax(v['answer'],rows[k]['gold']) for k,v in full.items())
print('contención normalizada (misma norm que EM):',a)
print('contención laxa (minúsculas, sin normalizar):',b)
ex=[k for k,v in full.items() if lax(v['answer'],rows[k]['gold'])!=common.contains(v['answer'],rows[k]['gold'])]
print('discrepantes:',len(ex))
for k in ex[:6]:
    print('  gold',repr(rows[k]['gold']),'| resp',repr(full[k]['answer'])[:80])
