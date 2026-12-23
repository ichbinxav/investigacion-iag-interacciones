import numpy as np,json
rng=np.random.default_rng(20261220)
def summarize(label,loss,acc,rate,ref):
 a=np.array(loss);b=np.array(ref);d=a-b
 idx=rng.integers(0,len(d),(20000,len(d)))
 ci=np.percentile(100*np.expm1(d[idx].mean(1)),[2.5,97.5])
 print(label, f'{rate:.6f} bpw',f'PPL {np.exp(a.mean()):.5f}',f'gap {100*np.expm1(d.mean()):.3f}%',f'CI {ci.round(3)}',f'accuracy {np.mean(acc):.5f}',f'n {len(a)*64}')
for n,tag,k in [(1000,'mix',128),(410,'tail',64)]:
 r=json.load(open(f'{n}_{tag}_final{k}.json'));d=r['dev'];ref=r['ref']['loss'][d:] if n==1000 else json.load(open('410_nf_test.json'))['loss']
 print('Pythia',n,'params',r['params'])
 for key,rate in [('ref',8*r['refbytes']/r['params']),('base',8*r['basebytes']/r['params']),('layer',8*(r['basebytes']+r['layerbytes'])/r['params']),('head',r['head']['rate'])]:
  summarize(key,r[key]['loss'][d:],r[key]['acc'][d:],rate,ref)
 for mode in (['fp'] if n==1000 else ['nf','fp']):
  x=json.load(open(f'{n}_{mode}_test.json'));summarize(mode,x['loss'],x['acc'],x['rate'],ref)
 if n==1000:
  x=json.load(open('1b_control.json'));summarize('control',x['loss'],x['acc'],x['rate'],ref)
  x=json.load(open('1000_mix_marginal128.json'))['marginal'];summarize('marginal',x['loss'][d:],x['acc'][d:],x['rate'],ref)
r=json.load(open('q/q_result.json'));d=r['dev'];ref=np.array(r['ref']['samples'])[d:,0]
print('Qwen',r['params'])
for k,rate in [('ref',8*r['refbytes']/r['params']),('base',8*r['basebytes']/r['params']),('layer',8*(r['basebytes']+r['layerbytes'])/r['params'])]:
 a=np.array(r[k]['samples'])[d:];summarize(k,a[:,0],a[:,1],rate,ref)
