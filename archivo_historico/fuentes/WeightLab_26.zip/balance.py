from core26 import *
def write(body,r,t):
 variants=[250,275,300,325,335,340,345,350,400]
 ms={k:Fresh('wl%d'%k) for k in variants};ref=ms[300];order=np.argsort(ref.mapping)
 entries=[(k,i) for k,ar in ref.idx.items() for i in range(len(ar))]
 def size(pair,v):return ms[v].idx[pair[0]][pair[1]][-1]
 policy={p:body if 'embed' not in p[0] else 250 for p in entries}
 free=int(3*70426624/8)-ref.bytes-sum(size(p,v)-size(p,300) for p,v in policy.items())-512
 steps=[]
 for p in entries:
  if 'embed' in p[0]:
   for v in variants[1:]:steps.append((v+(.5+p[1])*.05-(r if p[0]=='embed_out.weight' else 0),p,v))
 for _,p,v in sorted(steps):
  cost=size(p,v)-size(p,policy[p])
  if cost<=free:policy[p]=v;free-=cost
 w=Writer(70,t);w.add('_order',0,[0],z(order.astype('<u2').tobytes()))
 for (k,i),v in policy.items():
  m=ms[v];j,sh,off,n=m.idx[k][i];m.file.seek(off);w.add(k,j,sh,m.file.read(n))
 w.finish();assert w.n==70426624 and Path(w.name).stat().st_size*8/w.n<=3
if __name__=='__main__':
 results=[]
 for b in [250,275,300,325,350,400]:
  for r in [-30,0,30]:
   write(b,r,'trial');ppl=score(cache(Fresh('trial')),'trial','dev');results.append((ppl,b,r));print('dev sweep',results[-1],flush=True)
 json.dump(results,open('sweep.json','w'))
 _,b,r=min(results);write(b,r,'balance')
 m=cache(Fresh('balance'))
 for ds in ['dev','hold','long']:score(m,'balance',ds)
