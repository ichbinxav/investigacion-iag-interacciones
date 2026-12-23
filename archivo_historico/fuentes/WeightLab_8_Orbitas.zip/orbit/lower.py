"""Finite-sample certificate for interventions that leave specified positions unchanged."""
import math,json,csv
from pathlib import Path
lines=[['test','n','variant','positions','count_prefix','ppl','ppl_max_allowed','floor_after_infinite_group_shift','floor_after_perfect_prefix','excess_nats_even_after_perfect_prefix','extra_needed_per_ordinary_token','excluded']]
for s in ('ud','transfer'):
 for n,tag in [(70,'safe'),(1000,'ref')]:
    p=Path(f'{n}_{tag}_{s}.json')
    if not p.exists():continue
    ctrl=json.loads(p.read_text());ceiling=1.02*ctrl['ppl']
    for p in sorted(Path('.').glob(f'{n}_*_{s}.json')):
        q=json.loads(p.read_text())
        T=q['tokens'];M=sum(q['num']);base=sum(q['nll']);g=sum(q['group']);inner=sum(q['within'])
        assert min(q['within'])>=-1.e-4 and min(q['group'])>=-1.e-4
        assert abs(math.log(q['ppl'])-base/T)<1e-10
        assert q['num']==ctrl['num']
        a=math.exp((base-g)/T);b=math.exp((base-g-inner)/T)
        gap=math.log(b/ceiling)
        assert b<=a+1.e-5 and a<=q['ppl']+1.e-5
        row=[s,n,q['tag'],T,M,q['ppl'],ceiling,a,b,gap,max(0,gap)*T/(T-M),gap>=0];lines.append(row)
        if q['tag']=='straight':print(row)
with open('bounds.csv','w',newline='') as f:csv.writer(f).writerows(lines)
