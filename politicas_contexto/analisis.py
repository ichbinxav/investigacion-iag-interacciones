import sys; sys.path.insert(0,"/private/tmp/claude-501/s/042050857586/scratchpad/politicas")
import common, json, os, math
from collections import Counter

RES='/private/tmp/claude-501/s/042050857586/scratchpad/politicas/resultados'
N=int(sys.argv[1]) if len(sys.argv)>1 else 800
rows=common.load()
by={s['id']:s for s in rows}
subset=[s['id'] for s in common.choose(rows,N)]
subset_set=set(subset)

def binom_exact(b,c):
    "McNemar exacto de dos colas (binomial con p=0.5 sobre los discordantes)."
    n=b+c
    if n==0: return 1.0
    k=min(b,c)
    p=sum(math.comb(n,i) for i in range(0,k+1))/2**n*2
    return min(1.0,p)

def cov(s,m,lenient=True):
    titles=s['titles']
    plan=set(map(tuple,s['plans'][m]))
    need=0; hit=0
    for ti,si in zip(s['support']['title'],s['support']['sent_id']):
        js=[i for i,x in enumerate(titles) if x==ti] if lenient else [titles.index(ti)] if ti in titles else []
        js=[j for j in js if 0<=si<len(s['sentences'][j])]
        if not js: continue
        need+=1
        hit+= any((j,si) in plan for j in js)
    return hit,need

def load_method(m):
    p=os.path.join(RES,m+'.jsonl')
    if os.path.exists(p) and len(common.read_lines(p))>=N: return common.read_lines(p),'nuevo'
    pc=os.path.join(common.CAMP,m+'.jsonl')
    return common.read_lines(pc),'campana'

base,_=load_method('full')
assert subset_set<=set(base), 'baseline incompleta'

def score(rec,ids):
    em=con=0; f1=0.0; inp=outp=0
    per={}
    for k in ids:
        v=rec[k]; g=by[k]['gold']
        e,f=common.metrics(v['answer'],g); c=common.contains(v['answer'],g)
        em+=e; f1+=f; con+=c; inp+=v['input']; outp+=v['output']
        per[k]=dict(em=e,cont=c,f1=f)
    n=len(ids)
    return dict(n=n,em=em,em_rate=em/n,cont=con,cont_rate=con/n,f1=f1/n,
                input_total=inp,input_mean=inp/n,output_total=outp,output_mean=outp/n),per

base_s,base_per=score(base,subset)
out=[]
METH=[m for m in common.METHODS]
for m in METH:
    rec,src=load_method(m)
    have=[k for k in subset if k in rec]
    if len(have)<N:
        print(f'# {m}: solo {len(have)}/{N}, se omite', file=sys.stderr); continue
    s,per=score(rec,subset)
    b_s,_=score(base,subset)
    row=dict(method=m,source=src,n=N)
    row.update({k:v for k,v in s.items() if k!='n'})
    row['input_saving']=1-s['input_total']/b_s['input_total']
    row['output_saving']=1-s['output_total']/b_s['output_total']
    row['total_token_saving']=1-(s['input_total']+s['output_total'])/(b_s['input_total']+b_s['output_total'])
    for met in ['em','cont']:
        kept=sum(base_per[k][met] and per[k][met] for k in subset)
        lost=sum(base_per[k][met] and not per[k][met] for k in subset)
        won=sum((not base_per[k][met]) and per[k][met] for k in subset)
        row[f'{met}_kept']=kept; row[f'{met}_lost']=lost; row[f'{met}_won']=won
        row[f'{met}_mcnemar_p']=binom_exact(lost,won)
        row[f'{met}_baseline']=b_s[met]
    row['f1_baseline']=b_s['f1']
    # cobertura de evidencia en el subconjunto
    fullcov=0; fracsum=0.0; nn=0
    cov_hit_em=[0,0]; cov_miss_em=[0,0]; cov_hit_cont=[0,0]; cov_miss_cont=[0,0]
    lost_cov=[0,0]  # [perdidas con cobertura completa, perdidas sin cobertura]
    for k in subset:
        h,nd=cov(by[k],m)
        if nd==0: continue
        nn+=1; fracsum+=h/nd; full=(h==nd); fullcov+=full
        tgt=cov_hit_em if full else cov_miss_em
        tgt[0]+=per[k]['em']; tgt[1]+=1
        tgt=cov_hit_cont if full else cov_miss_cont
        tgt[0]+=per[k]['cont']; tgt[1]+=1
        if base_per[k]['cont'] and not per[k]['cont']:
            lost_cov[0 if full else 1]+=1
    row['cov_full']=fullcov/nn; row['cov_sentences']=fracsum/nn
    row['em_if_cov']=cov_hit_em[0]/max(1,cov_hit_em[1]); row['em_if_nocov']=cov_miss_em[0]/max(1,cov_miss_em[1])
    row['cont_if_cov']=cov_hit_cont[0]/max(1,cov_hit_cont[1]); row['cont_if_nocov']=cov_miss_cont[0]/max(1,cov_miss_cont[1])
    row['n_cov']=cov_hit_em[1]; row['n_nocov']=cov_miss_em[1]
    row['cont_lost_with_cov']=lost_cov[0]; row['cont_lost_without_cov']=lost_cov[1]
    out.append(row)
with open(os.path.join(RES,'resumen.jsonl'),'w') as f:
    for r in out: f.write(json.dumps(r,ensure_ascii=False)+'\n')
hdr=f"{'politica':11s} {'ent.tok':>8s} {'ahorroE':>8s} {'sal.tok':>7s} {'ahorroS':>8s} {'EM':>5s} {'CONT':>5s} {'F1':>6s} {'cons':>5s} {'perd':>5s} {'gan':>5s} {'McN p':>8s} {'cobT':>6s}"
print(hdr); print('-'*len(hdr))
for r in out:
    print(f"{r['method']:11s} {r['input_mean']:8.1f} {r['input_saving']*100:7.1f}% {r['output_mean']:7.2f} {r['output_saving']*100:7.1f}% "
          f"{r['em']:5d} {r['cont']:5d} {r['f1']:6.4f} {r['cont_kept']:5d} {r['cont_lost']:5d} {r['cont_won']:5d} {r['cont_mcnemar_p']:8.2e} {r['cov_full']*100:5.1f}%")
