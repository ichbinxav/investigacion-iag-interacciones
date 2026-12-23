from rescue import rescue,exchange
import sys
sys.path.append('previous')
import validate as old
import sense as new
from solve import *
def verify(A,y):
 for name in ['greedy','trim','LP']:
    if name=='LP':
        a=decode(A,y,.25)
        if a is not None:a=new.accept(A,y,new.fit(A,y,list(a)))
    else:a=new.fast(A,np.clip(y,-1801,1801),name=='trim')
    if a is not None:return name,a
 a=rescue(A,y) or exchange(A,y);return ('rescue' if a is not None else 'none'),a
if __name__=='__main__':
 with open('final.csv','w') as f:
    w=csv.writer(f);w.writerow('seed k mode m method abstain wrong ms'.split())
    for s in range(103000,103060):
     for k in (1,8,15):
      for mode in range(5):
       A,y,j=sample(s,k,mode)
       if mode==4:y[:4]*=-1
       for m in ([111,100] if s%2 else [100,111]):
        t=time.perf_counter();name,a=(old.verify111 if m==111 else verify)(A[:m],y[:m])
        w.writerow([s,k,mode,m,name,int(a is None),int(a is not None and a!=j),1000*(time.perf_counter()-t)])
     f.flush()
