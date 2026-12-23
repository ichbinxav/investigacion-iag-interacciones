import csv
def rows(s):return list(csv.DictReader(open(s+'.csv')))
g=rows('gain');p=rows('pairs');t=rows('triple')
assert len(g)==len(p)==len(t)==6413
def total(r,k):return sum(int(a[k]) for a in r)
for a,b,c in zip(g,p,t):
 assert (a['base'],a['b'])==(b['base'],b['b'])==(c['base'],c['b'])
 assert a['calls']==b['c'+a['plan']]
assert total(g,'calls')==59975 and total(g,'robust')==90038
for z in [p[:975],p[975:],p]: print('fixed',min((total(z,'c'+str(i)),i)for i in range(27)))
for i in range(3):
 for j in range(4):
  k='f'+str(i)+str(j);print(k,total(g,k),total(p,k))
cycles=set()
for v,w,k,r,a,size in csv.reader(open('cycle.csv')):
 w,k=int(w),int(k)
 if v=='cycle':cycles.add((k,int(r)));continue
 assert int(r)==int(a)
assert cycles=={(w,k) for w in range(3,11) for k in range(2,(w+1)//2+1)}
print('OK')
