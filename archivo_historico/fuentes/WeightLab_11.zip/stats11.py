import json,numpy as np
get=lambda n:json.load(open(n+'.json'))
d=get('dev11')
for k,v in d['dev'].items():print(k,d['sizes'][k]*8/1543714304,np.exp(np.mean(v)))
def report(new,old,ref):
 diff=np.array(new)-old
 print('n',len(new),'PPL iter, control, 4-bit',np.exp([np.mean(t) for t in (new,old,ref)]))
 print('delta vs control and 4-bit %',100*np.expm1([diff.mean(),np.mean(new)-np.mean(ref)]))
 print('wins',sum(diff<0),'bootstrap paired 95%',100*np.expm1(np.quantile(np.random.default_rng(42).choice(diff,(50000,len(new))).mean(1),[.025,.975])))
report(get('res11')['iter'],get('q_trust_result')['test']['trust_selected']['loss'],get('q_result')['test']['ref']['loss'])
e=get('extra11')
n=len(e)*4
ix=np.delete(np.arange(24),np.arange(0,24,3))[:n]
ref=np.array(get('ref_score')['samples'])[ix,0]
def extract(k):return np.concatenate([r[k] for r in e])
report(extract('iter'),extract('control'),ref)
if n==16:report(np.r_[get('res11')['iter'],extract('iter')],np.r_[get('q_trust_result')['test']['trust_selected']['loss'],extract('control')],np.r_[get('q_result')['test']['ref']['loss'],ref])
