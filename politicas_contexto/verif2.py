import sys; sys.path.insert(0,"/private/tmp/claude-501/s/042050857586/scratchpad/politicas")
import common, os
RES='/private/tmp/claude-501/s/042050857586/scratchpad/politicas/resultados'
rows=common.load(); by={s['id']:s for s in rows}
subset=[s['id'] for s in common.choose(rows,350)]
full=common.read_lines(os.path.join(common.CAMP,'full.jsonl'))
SEL=['L','A','C','D','prior','crossfit','F','G','H','I','J','K']
def cov(s,m):
    t=s['titles']; plan=set(map(tuple,s['plans'][m])); need=hit=0
    for ti,si in zip(s['support']['title'],s['support']['sent_id']):
        js=[j for j,x in enumerate(t) if x==ti and 0<=si<len(s['sentences'][j])]
        if not js: continue
        need+=1; hit+=any((j,si) in plan for j in js)
    return hit,need
qs={}
for m in SEL:
    for k in subset:
        h,nd=cov(by[k],m)
        if nd and h<nd: qs.setdefault(k,[]).append(m)
print('preguntas distintas con evidencia incompleta en la familia de selección:',len(qs))
print('pares:',sum(len(v) for v in qs.values()))
ok=sum(common.contains(full[k]['answer'],by[k]['gold']) for k in qs)
print('de esas preguntas, en cuántas acierta el contexto completo (contención):',ok,'de',len(qs))
for k in list(qs)[:8]:
    print('  gold',repr(by[k]['gold'])[:40],'| full:',repr(full[k]['answer'])[:60],'|',len(qs[k]),'políticas')
