import json,re,struct,hashlib,math,collections,os
from pathlib import Path
C=Path('/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a');O=C/'outputs'
for m in ('awq','gptq'):
    p=C/'work/mac_campaign/controles'/m/'model.safetensors'
    if os.stat(p).st_blocks==0: print('nube',p);continue
    f=p.open('rb');n=struct.unpack('<Q',f.read(8))[0];h=json.loads(f.read(n));h.pop('__metadata__',None)
    c=collections.Counter()
    for k,v in h.items():
        b=v['data_offsets'][1]-v['data_offsets'][0]
        c['lm_head' if 'lm_head' in k else 'embed' if 'embed' in k else k.split('.')[-1]]+=b
    P=494032768;t=p.stat().st_size;print(m,t,dict(c),'bpw',8*t/P,'sin lm_head duplicado',8*(t-c['lm_head'])/P)
    q=sum(c[x] for x in('qweight','qzeros','scales','g_idx'));qn=c['qweight']*2;print('  solo matrices cuantizadas: params',qn,'bpw',8*q/qn)
# json embebido
h=(O/'Reports/dashboard/index.html').read_text();s=json.loads((O/'Reports/status.json').read_text())
for m in re.finditer(r'<script([^>]*application/json[^>]*)>(.*?)</script>',h,re.S):
    j=json.loads(m.group(2));print(m.group(1)[:80],len(m.group(2)),j==s,str(j)[:300])
# manifiesto de cierre
E=O/'Entrega_Claude/Cierre_por_parada';M=json.loads((E/'MANIFIESTO_SHA256.json').read_text())
act={str(p.relative_to(E)) for p in E.rglob('*') if p.is_file() and p.name!='MANIFIESTO_SHA256.json'}
print('manif',len(M),'disco',len(act),'extra',sorted(act-set(M))[:5],'faltan',sorted(set(M)-act)[:5],'bytes',sum(v['bytes'] for v in M.values()))
sz=[k for k in act&set(M) if (E/k).stat().st_size!=M[k]['bytes']];bad=[];n=0;tot=0
for k in sorted(act&set(M)):
    if M[k]['bytes']<3_000_000 and (E/k).stat().st_blocks:
        n+=1;tot+=M[k]['bytes']
        if hashlib.sha256((E/k).read_bytes()).hexdigest()!=M[k]['sha256']:bad.append(k)
print('tamanos distintos',sz,'huellas revisadas',n,tot,'malas',bad)
dif=[k for k in M if k.startswith('outputs/') and (C/k).is_file() and (C/k).stat().st_size!=M[k]['bytes']];print('copia vs vivo distinto tamano',dif, 'no en vivo',[k for k in M if k.startswith('outputs/') and not (C/k).exists()][:5])
H=json.loads((O/'Reproducibility/historical_inventory.json').read_text());print(H['summary'],H['python_ast'])
