"""Exploratory evaluation of the *binary OR* strategy on the historical blocks."""
from apply128 import run
from game import cert
import csv,struct,json,sys
from fractions import Fraction as F
from pathlib import Path
src=Path(sys.argv[1]) if len(sys.argv)>1 else Path('../Motor')
trees=json.load(open('prefix3.json'))['trees']
with open(src/'bank.bin','rb') as fi,open('bank128.csv','w') as fo:
 w=csv.writer(fo);w.writerow(['name','id','ones','cert_d','expected','ratio','max_tree','min_tree'])
 N=0;C=0;T=0;M=0;M0=0
 for line in open(src/'names.txt'):
    name,a=line.split();a=int(a);assert a==struct.unpack('<i',fi.read(4))[0]
    for _ in range(a):
      fi.read(1024)
      x=int.from_bytes(fi.read(16),'little')
      idx=struct.unpack('<6i',fi.read(24))[0]
      y=[x>>i&1 for i in range(128)]
      costs=[]
      for p,t in trees:
         calls=0
         def read(i,j):
             global calls
             calls+=1
             return int(bool(x&((1<<j)-(1<<i))))
         assert run(128,3,t,read)==y
         costs.append(calls)
      mean=sum(F(p)*c for (p,t),c in zip(trees,costs))
      certd=3*cert(x,128,16)
      assert certd<=mean<=F(11,8)*certd
      w.writerow([name,idx,x.bit_count(),certd,str(mean),str(mean/certd),max(costs),min(costs)])
      N+=1;C+=certd;T+=mean;M=max(M,mean/certd);M0=max(M0,max(costs)/certd)
 assert N==6413 and not fi.read()
 print('blocks',N,'runs',N*len(trees),'certificate',C,'expected',T,'ratio',T/C,float(T/C),'max_expected',M,'max_single_tree',M0)
