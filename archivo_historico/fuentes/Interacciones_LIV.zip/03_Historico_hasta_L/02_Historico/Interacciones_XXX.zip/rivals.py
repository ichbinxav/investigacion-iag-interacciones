from experiment import *
sel={(a['base'],int(a['b'])):int(a['plan']) for a in csv.DictReader(open('results.csv'))}
def dorfman(y,o,h):
 calls=0;z=0
 for a in range(0,len(o),h):
  q=sum(1<<j for j in o[a:a+h]);calls+=1
  if y&q:
   for j in o[a:a+h]:calls+=1;z|=y&(1<<j)
 assert z==y
 return calls
def scan(y,o,h):
 calls=z=0
 while o:
  a=o[:h];calls+=1
  if not y&sum(1<<i for i in a):o=o[h:];continue
  start=0;end=len(a)
  while end-start>1:
   j=(start+end)//2;calls+=1
   if y&sum(1<<i for i in a[start:j]):end=j
   else:start=j
  z|=1<<a[start];o=o[end:]
 assert z==y
 return calls
with open('rivals.csv','w') as stream:
 w=csv.writer(stream);w.writerow(['base','b','blind']+[m+str(h) for m in 'ds' for h in (2,4,8,16,32,64,128)])
 for f in sorted(Path('datos').glob('*.npz'))+sorted(Path('nuevos').glob('*.npz')):
  for b,x,y in blocks(f):
   p=plans(x)[sel[f.stem,b]];o=plans(x)[14][0]
   blind=y&(y-1) if y else 0
   z=protect(lambda q:bool(q&blind),p,2)
   assert z==blind
   w.writerow([f.stem,b,int(y!=z)]+[fn(y,o,h)for fn in (dorfman,scan)for h in (2,4,8,16,32,64,128)])
