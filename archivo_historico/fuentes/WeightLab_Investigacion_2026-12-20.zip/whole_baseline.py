from experiment import *
rows=[]
for model,filters in [('gpt2',['h.']),('pythia',['layers.'])]:
 for name,dtype,sh,raw in reader('/tmp/weightlab/'+model+'.safetensors',filters):
  if '.attn.bias' in name or '.attn.masked_bias' in name or 'rotary_emb' in name:continue
  rows.append(dict(model=model,tensor=name,n=len(raw),zipnn_whole=zipcore(raw,dtype),zstd_whole=len(z(raw))))
pathlib.Path(ROOT/'whole_baseline.json').write_text(json.dumps(rows,indent=2))
for m in ('gpt2','pythia'):
 q=[r for r in rows if r['model']==m];print(m,len(q),sum(r['zipnn_whole'] for r in q),sum(r['zstd_whole'] for r in q))
