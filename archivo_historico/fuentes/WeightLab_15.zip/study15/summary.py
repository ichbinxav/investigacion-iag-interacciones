import numpy as np,json
p='study15/'
r=json.load(open(p+'results.json'));z=np.load(p+'scores15.npz')
assert set(open(p+'download.log'))<=set(open('download.log')) and len(set(open(p+'download.log')))==29
assert len(set(z['ids'][1:].flatten()))>1
print('GPTQ limit',r['GPTQ']['ppl']*1.02)
for i,k in enumerate(z['names']):
 d=(z['loss'][i]-z['loss'][2]).reshape(6,24).mean(1)
 print(k,'PPL by window',np.round(np.exp(z['loss'][i].reshape(6,24).mean(1)),2),'wins vs WL14',sum(d<0),'change %',100*np.expm1(d.mean()),'vs 4 %',100*(r[k]['ppl']/r['GPTQ']['ppl']-1))
