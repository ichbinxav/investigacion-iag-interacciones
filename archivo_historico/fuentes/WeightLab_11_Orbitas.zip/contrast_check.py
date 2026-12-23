from autovalidate import chosen
import numpy as np,json
def summarize():
 y=np.load('test7.npy')[:8,1:].ravel()
 a,b,c=np.load('bf16.npz'),np.load('sweep_main.npz'),np.load('cross.npz')
 for obj in [a,b,c]:assert np.array_equal(obj['labels'],y)
 k=sorted(set(chosen())|{0,15})
 assert list(c['indices'])==k
 l00=a['loss'];l01=c['l01']
 index=json.load(open('index.json'))
 head=sum(index['common']['H%d.e8'%j][0] for j in range(19))
 delta=152064*3584*2-head
 assert l00.shape==l01.shape==(1024,) and delta>0
 avg=lambda arr:float(arr.mean())
 ppl=lambda arr:float(np.exp(avg(arr)))
 results=dict(bf16_ppl=ppl(l00),head_only_ppl=ppl(l01),head_only_pct=100*np.expm1(avg(l01-l00)),head_bytes=head,delta_bytes=delta,diagnostics=[])
 for i,l10 in zip(k,c['l10'],strict=True):
  l11=b['loss'][i]
  A=l10-l00;B=l01-l00;I=l11-l10-l01+l00
  assert l10.shape==l11.shape==l00.shape
  assert np.max(abs(A+B+I-l11+l00))<1e-10
  results['diagnostics'].append(dict(index=i,budget=(25+i)/10,ppl_both=ppl(l11),ppl_restore_head=ppl(l10),A=avg(A),B=avg(B),I=avg(I),pct_head_effect=100*np.expm1(avg(l11-l10)),bpw_payload_plus_bf_output=(index['total'][i]+delta)*8/index['parameters'],windows_in_favor_bf=int(((l11-l10).reshape(8,128).mean(1)>0).sum())))
 with open('contrast.json','w') as f:json.dump(results,f,indent=2,allow_nan=False)
 print(results)
if __name__=='__main__':summarize()
