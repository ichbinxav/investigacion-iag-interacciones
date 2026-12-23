from experiment import *
def verify(read,p,e):
 while True:
  transcript=[]
  def test(q):
   a=read(q);transcript.append((q,a));return a
  z=search(test,p)
  if e==0:return z
  counts={1<<i:0 for i in range(128) if z>>i&1}
  cover=[0]*(e+1)
  for q,a in transcript:
   r=q&z
   if bool(r)!=a:break
   if not r:
    for j in range(e,0,-1):cover[j]|=cover[j-1]&q
    cover[0]|=q
   elif r in counts:counts[r]+=1
  else:
   neg=ALL^z
   tests=[neg for a in cover if neg&~a]+[i for i,n in counts.items() for _ in range(e+1-n)]
   if all(read(q)==bool(z&q) for q in tests):return z
  e-=1
def run(y,p,e,flip=0,mode=0,rng=None):
 n=0
 def read(q):
  nonlocal n
  v=bool(q&y)
  if not mode:
   n+=1;return v^(n==flip)
  # sequential majority
  votes=[0,0]
  while max(votes)<mode//2+1:
   n+=1;votes[v^(rng.random()<.01)]+=1
  return votes[1]>votes[0]
 z=verify(read,p,e)
 return z,n
def main():
 rng=random.Random(920)
 sel={(a['base'],int(a['b'])):int(a['plan']) for a in csv.DictReader(open('results.csv'))}
 with open('optimal.csv','w') as stream:
  w=csv.writer(stream);w.writerow('base b c1 c2 singles reps calls fn fp bad'.split())
  for f in sorted(Path('datos').glob('*.npz'))+sorted(Path('nuevos').glob('*.npz')):
   for b,x,y in blocks(f):
    p=plans(x)[sel[f.stem,b]];a,c=run(y,p,1);u,d=run(y,p,2);assert a==u==y
    flips=range(1,c+1) if f.parent.name=='datos' else {1,c,(c+1)//2}
    for i in flips:assert run(y,p,1,i)[0]==y
    calls=fn=fp=bad=0
    for _ in range(10):
     z,h=run(y,p,2,mode=3,rng=rng);calls+=h;fn+=(y&~z).bit_count();fp+=(z&~y).bit_count();bad+=z!=y
    w.writerow([f.stem,b,c,d,len(flips),10,calls,fn,fp,bad])
   stream.flush()
if __name__=='__main__':main()
