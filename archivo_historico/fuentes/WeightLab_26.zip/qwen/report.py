from slices import *
measure=json.load(open('language.json'))
assert all(np.isfinite(x['ppl']) for x in measure.values())
n=sum(int(np.prod(t[3])) for t in entries.values())
assert n==7615616512
blocks={}
for variant,d in measure.items():
 bits=0
 for k,(_,a,b,sh) in entries.items():
  if variant=='bf16' or len(sh)<2:bits+=16*int(np.prod(sh));continue
  prec=4
  if variant!='fixed4':
   if '.mlp.' in k or k=='model.embed_tokens.weight':prec=2
   if k=='lm_head.weight':prec=3
  bits+=(prec+.125)*int(np.prod(sh))
 if variant=='coupled':bits+=28*2*2*3584*48*16
 ref=measure['fixed4'];q=np.array(ref['pred'])==ref['truth'];z=np.array(d['pred'])==d['truth']
 delta=(np.array(d['loss'])-ref['loss']).reshape(6,24).mean(1)
 assert len(z)==144
 blocks[variant]=dict(estimated_bpw=bits/n,ppl=d['ppl'],exact=int(z.sum()),gain=int((~q&z).sum()),lost=int((q&~z).sum()),window_delta_nll=delta.tolist())
print(json.dumps(blocks,indent=2));json.dump(blocks,open('language_report.json','w'),indent=2)
