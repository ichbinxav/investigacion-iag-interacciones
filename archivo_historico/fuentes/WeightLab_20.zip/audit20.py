from report20 import *
train=np.load('train.npy')
S=set().union(*(grams(r) for r in train))
print('common 8-grams training and evaluation',len(S&set().union(*(grams(r) for r in seq[11:]))))
print('KL change',a['after']-a['before'],'upper bound',a['bound'])
assert a['after']-a['before']<=a['bound']+1e-4
for j in range(1,7):
 u=cal[j]
 print(tags[j],'new top1',np.mean(a['pred'][j,192:].reshape(24,24)[ok]==seq[17:,1:][ok]), 'new excess nats vs 4',row(u).mean()-row(cal[0]).mean())
for j,k in [(1,8),(2,1),(4,3),(5,4),(6,4)]:
 d=row(cal[j])-row(cal[k])
 print(tags[j],tags[k],100*np.expm1(d.mean()),100*np.expm1(np.quantile(d[idx].mean(1),[.025,.975])))
print('gap permitted nats',np.log(1.02))
