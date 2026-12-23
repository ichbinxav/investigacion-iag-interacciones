import json,hashlib,re,collections
from pathlib import Path
O=Path('/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/outputs')
j=json.loads((O/'Reproducibility/SHA256SUMS.json').read_text())
print(type(j),list(j)[:8] if isinstance(j,dict) else j[:2])
F=j.get('files',j) if isinstance(j,dict) else j
it=F.items() if isinstance(F,dict) else [(x.get('path'),x) for x in F]
bad=[];mis=[];n=0
for k,v in it:
    h=v if isinstance(v,str) else v.get('sha256')
    if not h: continue
    n+=1;p=O/k
    if not p.exists(): mis.append(k);continue
    if hashlib.sha256(p.read_bytes()).hexdigest()!=h: bad.append(k)
print(n,'bad',bad,'mis',mis)
listed={k for k,_ in it}
allf=[str(p.relative_to(O)) for d in ('Reports','Reproducibility','Benchmarks','Leonardo_Jobs','Interacciones_LXX','WeightLab_22_UNIFIED') for p in (O/d).rglob('*') if p.is_file()]
print('no listados',collections.Counter('/'.join(a.split('/')[:2]) for a in allf if a not in listed))
h=(O/'Reports/dashboard/index.html').read_text();s=json.loads((O/'Reports/status.json').read_text())
for m in re.finditer(r'<script[^>]*application/json[^>]*>(.*?)</script>',h,re.S):
    print('json embebido == status:',json.loads(m.group(1))==s)
H=json.loads((O/'Reproducibility/historical_inventory.json').read_text());print({k:(v if not isinstance(v,(list,dict)) else type(v).__name__+str(len(v))) for k,v in H.items()})
