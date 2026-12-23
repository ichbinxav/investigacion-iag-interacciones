from grid import *
def verify111(A,y):
 for name in ['greedy','trim','LP']:
    if name=='LP':
        a=decode(A,y,.25)
        if a is not None:a=accept(A,y,fit(A,y,list(a)))
    else:a=fast(A,np.clip(y,-1801,1801),name=='trim')
    if a is not None:return name,a
 return 'none',None
if __name__=='__main__':
 with open('validation.csv','w') as f:
    w=csv.writer(f);w.writerow('seed k mode method abstain wrong ms'.split())
    for s in range(94000,94100):
     for k in (1,8,15):
      for mode in range(5):
       A,y,j=sample(s,k,mode)
       if mode==4:y[:4]*=-1
       t=time.perf_counter();name,a=verify111(A,y)
       w.writerow([s,k,mode,name,int(a is None),int(a is not None and a!=j),1000*(time.perf_counter()-t)])
     f.flush()
