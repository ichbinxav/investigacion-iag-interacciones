from experiment import *
rng=random.Random(2900)
r={(a['base'],int(a['b'])):int(a['plan']) for a in csv.DictReader(open('results.csv'))}
with open('noise.csv','w') as stream:
 w=csv.writer(stream);w.writerow('base b method trials calls fn fp bad'.split())
 for f in sorted(Path('datos').glob('*.npz'))+sorted(Path('nuevos').glob('*.npz')):
  for b,x,y in blocks(f):
   if (f.stem,b) not in r:raise RuntimeError('missing')
   p=plans(x)[r[f.stem,b]]
   for name,e,reps in [('clean',0,1),('verify1',1,1),('verify2',2,1),('majority',0,3),('combined',1,3)]:
    miss=fp=bad=calls=0
    for _ in range(10):
     z,c,v=simulate(y,p,e,rate=.01,rng=rng,reps=reps)
     miss+=(y&~z).bit_count();fp+=(z&~y).bit_count();bad+=z!=y;calls+=c
    w.writerow([f.stem,b,name,10,calls,miss,fp,bad])
   q=simulate(y,p,1)[1]
   flips=range(1,q+1) if f.parent.name=='datos' else {1,q,(q+1)//2}
   calls=0
   for i in flips:
    z,c,v=simulate(y,p,1,[i]);assert z==y;calls+=c
   w.writerow([f.stem,b,'single',len(flips),calls,0,0,0])
   for _ in range(5):
    q=simulate(y,p,2)[1]
    z,c,v=simulate(y,p,2,rng.sample(range(1,q+1),2));assert z==y
  stream.flush()
