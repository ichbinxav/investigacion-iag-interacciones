"""Descriptive stress test of monotonicity on the raw mean-intensity scale."""
from pathlib import Path
import csv,json
from statistics import median
p=Path(__file__).parent
rows=list(csv.DictReader(open(p/'datos/ma_medias.csv',encoding='utf-8')))
pairs=set();delta=[];viol=set()
for r in rows:
    a,b,v=map(float,[r['IA'],r['IB'],r['IAB']]);pair=tuple(sorted([r['odor A'],r['odor B']]))
    pairs.add(pair)
    d=v-max(a,b);delta.append(d)
    if d<0:viol.add(pair)
assert len(pairs)==198 and len(rows)==222
summary=dict(rows=len(rows),pairs=len(pairs),below_larger=sum(d<0 for d in delta),pairs_with_at_least_one=len(viol),
             below_larger_by_0_25=sum(d<=-.25 for d in delta),below_larger_by_0_50=sum(d<=-.5 for d in delta),
             minimum=min(delta),median=median(delta),maximum=max(delta))
print(summary)
(p/'resultados/olor.json').write_text(json.dumps(summary,indent=2))
