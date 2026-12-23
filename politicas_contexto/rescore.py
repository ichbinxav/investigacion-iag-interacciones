import sys; sys.path.insert(0,"/private/tmp/claude-501/s/042050857586/scratchpad/politicas")
import common, json, os
rows={s['id']:s for s in common.load()}
for m in ['full','E','B']:
    r=common.read_lines(os.path.join(common.CAMP,m+'.jsonl'))
    em=con=0; f1=0.0
    for k,v in r.items():
        g=rows[k]['gold']
        e,f=common.metrics(v['answer'],g)
        assert e==v['em']
        em+=e; f1+=f; con+=common.contains(v['answer'],g)
    n=len(r)
    print(f"{m}: n={n} EM={em} ({em/n:.4f}) CONT={con} ({con/n:.4f}) F1={f1/n:.4f}")
