import sys; sys.path.insert(0,"/private/tmp/claude-501/s/042050857586/scratchpad/politicas")
import common, json, os
rows={s['id']:s for s in common.load()}
full=common.read_lines(os.path.join(common.CAMP,'full.jsonl'))
E=common.read_lines(os.path.join(common.CAMP,'E.jsonl'))
ids=sorted(set(full)&set(E))
lost=[k for k in ids if full[k]['em'] and not E[k]['em']]
won=[k for k in ids if not full[k]['em'] and E[k]['em']]
print('EM: full',sum(full[k]['em'] for k in ids),'E',sum(E[k]['em'] for k in ids),'perdidas',len(lost),'ganadas',len(won))
fmt=[k for k in lost if common.contains(E[k]['answer'],rows[k]['gold'])]
print('de las perdidas por EM, cuantas siguen conteniendo la respuesta:',len(fmt),'de',len(lost))
print('fallos reales (ni EM ni contencion):',len(lost)-len(fmt))
for k in fmt[:3]:
    print('  gold:',repr(rows[k]['gold']),'-> E:',repr(E[k]['answer'])[:90])
