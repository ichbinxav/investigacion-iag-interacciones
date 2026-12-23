import os,tempfile,errno,time,statistics
from experiment import *
def case():
 rows=[]
 for f in sorted(Path('datos').glob('*.npz')):
  for b,x,y in blocks(f):rows.append(y)
 with tempfile.TemporaryFile(dir='/tmp') as file:
  fd=file.fileno();P=os.fstatvfs(fd).f_bsize;N=len(rows)*128;os.ftruncate(fd,P*N)
  actual=[128*i+j for i,y in enumerate(rows) for j in range(128) if y>>j&1]
  for j in actual:os.pwrite(fd,b'1',j*P)
  def first(j):
   try:return os.lseek(fd,j*P,os.SEEK_DATA)//P
   except OSError as e:
    if e.errno!=errno.ENXIO:raise
    return N
  def measure(mode):
   calls=0;out=[]
   def has(i,end):
    nonlocal calls
    calls+=1;return first(i)<end
   def rec(i,n,known=False):
    if not known and not has(i,i+n):return False
    if n==1:out.append(i)
    else:
     a=rec(i,n//2);rec(i+n//2,n//2,not a)
    return True
   start=time.perf_counter_ns()
   if mode==0:out=[i for i in range(N) if has(i,i+1)]
   elif mode==1:
    for i in range(0,N,128):rec(i,128)
   else:
    i=0
    while i<N:
     j=first(i);calls+=1
     if j>=N:break
     out.append(j);i=j+1
   ms=(time.perf_counter_ns()-start)/1e6
   assert out==actual
   return calls,ms
  with open('kernel.csv','w') as stream:
   w=csv.writer(stream);w.writerow(['round','mode','calls','ms'])
   for j in range(12):
    for k in range(3):
     m=(k+j)%3;w.writerow([j,m,*measure(m)])
if __name__=='__main__':case()
