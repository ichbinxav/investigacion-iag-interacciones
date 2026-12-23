"""WeightLab en Qwen 0,5B: medida comun de tamano, referencia BF16 e intervalos con las 24 ventanas guardadas."""
import json,struct
import numpy as np
from pathlib import Path
C=Path('/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a');M=C/'outputs/Benchmarks/Mac_Qwen'
J=lambda p:json.loads(p.read_text())
bf=J(M/'WeightLab_barrido/dev/bf16/result.json');D={p.parent.name:J(p) for p in (M/'WeightLab_barrido/dev').glob('b[23]*/result.json')}
E={m:J(M/f'Controles_externos/{m}-dev.json') for m in('awq','gptq')}
P=bf['parameters'];assets=sum((C/'work/mac_campaign/model'/f).stat().st_size for f in('config.json','generation_config.json','merges.txt','tokenizer.json','tokenizer_config.json','vocab.json'))
print('ficheros auxiliares que WL22 cuenta: %.4f bits/param (sin LICENSE ni revision.json)'%(8*assets/P))
for m in E:
    p=C/f'work/mac_campaign/controles/{m}/model.safetensors';f=p.open('rb');h=json.loads(f.read(struct.unpack('<Q',f.read(8))[0]));h.pop('__metadata__',None)
    z={k:v['data_offsets'][1]-v['data_offsets'][0] for k,v in h.items()};dup=sum(v for k,v in z.items() if k.startswith('lm_head'))
    q=sum(v for k,v in z.items() if k.split('.')[-1] in('qweight','qzeros','scales','g_idx'));n=2*sum(v for k,v in z.items() if k.endswith('qweight'))
    s=p.stat().st_size;print(m,'publicado %.4f | sin la cabeza duplicada %.4f | + auxiliares como WL22 %.4f | solo matrices de 4 bits %.4f (%.1f %% de los pesos)'%(8*s/P,8*(s-dup)/P,8*(s-dup+assets)/P,8*q/n,100*n/P))
rng=np.random.default_rng(38);ix=rng.integers(0,24,(20000,24))
def rel(a,b):
    d=np.array(a['raw_window_nll'])-np.array(b['raw_window_nll']);return 100*np.expm1(d.mean()),*(100*np.expm1(np.quantile(d[ix].mean(1),[.025,.975])))
assert bf['dev_sha256']==E['awq']['token_sha256']==E['gptq']['token_sha256']
print('PPL BF16 dev',bf['raw_ppl'])
for n,a,b in [('AWQ vs BF16',E['awq'],bf),('GPTQ vs BF16',E['gptq'],bf),('AWQ vs GPTQ',E['awq'],E['gptq'])]+[(f'{k} vs {r}',D[k],E['awq'] if r=='AWQ' else bf) for k in('b2.5-m15','b2.75-m31','b3-m15') for r in('AWQ','BF16')]+[('b2.5-m15 vs b2.5-m31',D['b2.5-m15'],D['b2.5-m31'])]:
    print('%-22s %+.2f %% [%+.2f, %+.2f]'%((n,)+rel(a,b)))
