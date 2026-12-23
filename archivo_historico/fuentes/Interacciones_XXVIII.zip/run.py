from banco_XXVII import ordenes,minimo,verify,Path,np,pd
def run(order,k,read):
 m={}
 for a in range(len(order)-15):
  p=z=0
  for i in range(a,a+16):
   if i in m:p+=m[i];z+=1-m[i]
  for i in order[a] if isinstance(order,dict) else []:
   if p>=k or z>=17-k:break
   if i not in m:
    v=read(i)
    if v is None:return m,False
    m[i]=v;p+=v;z+=1-v
 return m,True
def plans(x):
 out=[]
 for o in ordenes(x):
  rank=dict(zip(map(int,o),range(len(x))))
  out.append({a:sorted(range(a,a+16),key=rank.get) if a<=len(x)-16 else [] for a in range(len(x))})
 return out
def bounds(o,k,m):
 p,done=run(o,k,m.get)
 if done:return len(p),len(p)
 union=set()
 for a,ids in o.items():
  if not ids:continue
  bit=int(sum(m.get(i,0) for i in ids)>=k)
  need=k if bit else 17-k
  for i in ids:
   union.add(i)
   need-=m.get(i)==bit
   if not need:break
  assert not need
 return len(p)+1,len(union)
def group(y,ix,size):
 found=[];calls=volume=0
 def test(s):
  nonlocal calls,volume
  calls+=1;volume+=len(s)
  if any(y[i] for i in s):
   if len(s)==1:found.append(s[0])
   else:
    h=len(s)//2;test(s[:h]);test(s[h:])
 for j in range(0,len(ix),size):test(ix[j:j+size])
 assert sorted(found)==[i for i in sorted(ix) if y[i]]
 return calls,volume
def main():
 rows=[];groups=[]
 for f in sorted(Path('datos').glob('*.npz')):
  d=np.load(f);s=int(d['split'].item());x=d['x'].astype(float);y=d['y'].astype(int)
  L=(len(y)-s)//128;score=np.zeros((3,6));history=np.zeros(4)
  lo=x[:s][y[:s]==1].min();hi=x[:s][y[:s]==1].max()
  for b in np.linspace(0,L-1,min(L,120),dtype=int):
   sl=slice(s+128*b,s+128*(b+1));v=x[sl];t=y[sl].tolist();orders=plans(v)
   jg=history.argmin()
   g=[group(t,list(range(128)),size) for size in (1,4,8,16)]
   history+=[a for a,_ in g]
   groups.append([f.stem,b,sum(t),sum(a and not lo<=z<=hi for a,z in zip(t,v)),sum((v<lo)|(v>hi)),jg,*g[jg],*[a for a,_ in g]])
   for h,k in enumerate([1,2,8]):
    j=int(score[h].argmin());m,_=run(orders[j],k,t.__getitem__)
    intervals=[bounds(o,k,m) for o in orders]
    score[h]+=[u for l,u in intervals]
    # full labels below only for evaluation
    costs=[len(run(o,k,t.__getitem__)[0]) for o in orders]
    assert all(l<=c<=u for (l,u),c in zip(intervals,costs))
    opt=minimo(t,k);verify(y[sl],opt,k);miss=verify(y[sl],m,k)
    assert len(opt)<=min(costs)
    gc,gv=group(t,[i for i in range(128) if i not in m],8)
    rows.append([f.stem,b,k,sum(t),j,len(m),len(opt),miss,len(m)+gc,len(m)+gv,sum(l==u for l,u in intervals)-1,*costs])
  print(f.stem,flush=True)
 a=pd.DataFrame(rows,columns='base b k eventos j auto minimo ocultos mixto volumen exactos c0 c1 c2 c3 c4 c5'.split())
 a.to_csv('prueba.csv',index=False)
 z=pd.DataFrame(groups,columns='base b eventos fuera excluidos j auto volumen g1 g4 g8 g16'.split())
 z.to_csv('grupos.csv',index=False)
 print(a.groupby('k').sum(numeric_only=True).T,z.sum(numeric_only=True))
if __name__=='__main__':main()
