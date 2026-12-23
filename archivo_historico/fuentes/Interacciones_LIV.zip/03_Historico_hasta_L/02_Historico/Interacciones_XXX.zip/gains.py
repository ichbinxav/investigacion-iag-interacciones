from experiment import *
def detect(p,read,state):
 if state[0]!=None:return search(lambda q:read(state[0],q),p)
 z=search(lambda q:read(0,q),p)
 for q in ([ALL^z] if z!=ALL else [])+[1<<i for i in range(128)if z>>i&1]:
  if read(1,q)!=bool(q&z):
   if read(2,q)==bool(q&z):
    state[0]=0;return z
   state[0]=1;return search(lambda q:read(1,q),p)
 return z
def simulate30(y,p,bad,mode,state):
 count=0;cache={}
 def read(i,q):
  nonlocal count
  if (i,q) in cache:return cache[i,q]
  count+=1
  if i!=bad:cache[i,q]=bool(y&q);return cache[i,q]
  cache[i,q]=[bool((y&(y-1))&q),False,True,not bool(y&q)][mode];return cache[i,q]
 z=detect(p,read,state);assert z==y
 return count
def main():
 with open('gain.csv','w') as stream:
  w=csv.writer(stream);w.writerow('base b plan calls robust fastvote static minpast'.split()+['f'+str(i)+str(m)for i in range(3)for m in range(4)])
  for f in sorted(Path('datos').glob('*.npz'))+sorted(Path('nuevos').glob('*.npz')):
   states=[[None]for _ in range(12)]
   score=[0]*27;rec=[0]*27
   for b,x,y in blocks(f):
    ps=plans(x);j=min(range(27),key=lambda i:(score[i],i!=14,i))
    # dynamic order with a cache of prior probes within a block
    def cachedcost(p):
     q=set()
     def read(a):q.add(a);return bool(y&a)
     assert search(read,p)==y
     return len(q)
    costs=[cachedcost(p)for p in ps]
    c=costs[j];pay=c+y.bit_count()+int(y!=ALL)
    faults=[]
    for i in range(3):
     for mode in range(4):
      faults.append(simulate30(y,ps[j],i,mode,states[4*i+mode]))
    w.writerow([f.stem,b,j,c,pay,2*c,costs[14],min(costs),*faults])
    score=[s+t for s,t in zip(score,costs)]
   stream.flush()
if __name__=='__main__':main()
