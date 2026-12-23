from experiment import *
def robust(p,read):
 z=search(lambda q:read(0,q),p)
 checks=([ALL^z]if ALL!=z else [])+[1<<i for i in range(128) if z>>i&1]
 for q in checks:
  if read(1,q)!=bool(q&z):
   if read(2,q)==bool(q&z):return z
   return search(lambda q:read(1,q),p)
 return z
def simulate(p,y,broken):
 counts=[0,0,0];volume=0
 def read(i,q):
  nonlocal volume
  counts[i]+=1;volume+=q.bit_count()
  if i not in broken:return bool(y&q)
  mode=broken[i]
  return [bool((y&(y-1))&q),False,True,not bool(y&q)][mode]
 z=robust(p,read)
 return z,sum(counts),volume,counts[2]
def main():
 sel={(a['base'],int(a['b'])):int(a['plan']) for a in csv.DictReader(open('results.csv'))}
 with open('triple.csv','w') as stream:
  w=csv.writer(stream);w.writerow('base b pos old clean volume vote seq double lost'.split()+['c'+str(i)+str(m) for i in range(3) for m in range(4)])
  for f in sorted(Path('datos').glob('*.npz'))+sorted(Path('nuevos').glob('*.npz')):
   for b,x,y in blocks(f):
    p=plans(x)[sel[f.stem,b]];z,c,v,u=simulate(p,y,{})
    assert y==z and u==0
    q=0
    def orig(a):
     nonlocal q
     q+=1;return bool(a&y)
    assert search(orig,p)==y
    costs=[]
    for i in range(3):
     for mode in range(4):
      hit,n,_,a=simulate(p,y,{i:mode});assert hit==y and a<=1;costs.append(n)
    blind=simulate(p,y,{0:0,1:0})[0]
    w.writerow([f.stem,b,y.bit_count(),q,c,v,3*q,2*q,256+(y!=0),(y&~blind).bit_count(),*costs])
   stream.flush()
if __name__=='__main__':main()
