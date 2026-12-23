"""Exact token-prefix replay on naturally repeated document bundles. No API calls."""
import collections,numpy as np,pandas as pd,pyarrow.parquet as pq
from sdk import Core
from retrieval import tok
from select62 import length
C=Core()
def prefix(a,b):
 i=0
 while i<min(len(a),len(b)) and a[i]==b[i]:i+=1
 return i
def hit(ids,seen,minimum,block):
 n=max([0]+[prefix(ids,p) for p in seen])
 return (n//block)*block if n>=minimum else 0
def cost(ids,seen,minimum,block,discount):
 h=hit(ids,seen,minimum,block)
 return len(ids)-discount*h,h
def run():
 p=pq.read_table('/tmp/wiki.parquet');groups=collections.defaultdict(list)
 for i,s in enumerate(p.to_pylist()):
  x=s['context'];k=tuple(sorted(zip(x['title'],map(''.join,x['sentences']))));groups[k].append((i,s['question'],set(s['supporting_facts']['title'])))
 rows=[];preps=[]
 for k,v in groups.items():
  if len(v)<2:continue
  t,b=map(list,zip(*k))
  for i,q,g in v:
   p=C.plan(q,t,b,True);j=p['indices']
   def enc(j):return tok.encode('Answer the question with a short answer.\nContext:\n'+'\n'.join(t[l]+'\n'+b[l] for l in j)+'\nQuestion: '+q+'\nAnswer:').ids
   preps.append((i,v[0][0],enc(range(len(t))),enc(j),g<={t[l] for l in j}))
 for minimum in [128,512,1024]:
  for discount in [.5,.9]:
   for method in ['full','small','gate']:
    seen=collections.defaultdict(list)
    for i,k,a,b,g in sorted(preps):
     f,hf=cost(a,seen[k],minimum,128,discount);s,hs=cost(b,seen[k],minimum,128,discount)
     use=method=='small' or (method=='gate' and s<f)
     ids,val,h=(b,s,hs) if use else (a,f,hf)
     rows.append([minimum,discount,method,i,k,len(ids),h,val,int(g or not use),int(use)])
     seen[k].append(ids)
 d=pd.DataFrame(rows,columns='minimum discount method i group tokens cached cost evidence small'.split());d.to_csv('cache64.csv',index=False)
 print(d.groupby(['minimum','discount','method'])[['tokens','cached','cost','evidence','small']].sum())
if __name__=='__main__':run()
