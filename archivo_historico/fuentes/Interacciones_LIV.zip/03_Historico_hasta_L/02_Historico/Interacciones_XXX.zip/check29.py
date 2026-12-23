from pathlib import Path
import csv
def rows(s):return list(csv.DictReader(open(s+'.csv')))
a=rows('results');u=rows('optimal');r=rows('rivals');h=rows('noise')
assert len(a)==len(u)==len(r)==6413 and len(h)==6*6413
def key(x):return x['base'],int(x['b'])
assert len(set(map(key,a)))==6413
assert list(map(key,a))==list(map(key,u))==list(map(key,r))
assert all(key(t)==key(a[i//6])for i,t in enumerate(h))
prior={key(t):int(t['auto'])for t in rows('localiza')}
assert len(prior)==975
assert all(int(t['old'])==prior[key(t)] for t in a[:975])
assert all(int(i['c1'])<=int(j['robust1']) and int(i['c2'])<=int(j['robust2'])for i,j in zip(u,a))
for data,name,v in [(a,'calls',60575),(a,'pos',23654),(u,'calls',2398257),(u,'bad',0),(r,'blind',1673)]:
 assert sum(int(t[name]) for t in data)==v
for path,num in [('exact',442),('extra',55),('extend',63),('stress',696)]:
 data=list(csv.reader(open(path+'.csv')));assert len(data)==num
 for row in data:
  n,w,k,v,g=map(int,row[:5]);d=max(w-k,k-1)
  assert v==g==d*((n+1)//(w+1))+(min(d,max(0,(n-w)%(w+1)-2)) if d<w-1 else 0)
print('OK')
