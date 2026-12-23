"""Offline inference on recovered ONNX model, no network calls."""
import os,json,time,re,collections,sys
import pyarrow.parquet as pq,numpy as np
from infer import Generator
from select62 import prompt,length
from retrieval import parts
from pathlib import Path
def normalize(s):
 s=re.sub(r'[^\w\s]',' ',s.lower());return ' '.join(x for x in s.split() if x not in ('a','an','the'))
def em(x,y):return int(normalize(x)==normalize(y))
def f1(x,y):
 a,b=normalize(x).split(),normalize(y).split();n=sum((collections.Counter(a)&collections.Counter(b)).values())
 return 2*n/(len(a)+len(b)) if a and b else float(a==b)
def supported(ans,docs):
 a=normalize(ans)
 if a in ('yes','no') or not a:return False
 return any(' '+a+' ' in ' '+normalize(d)+' ' for d in docs)
def main():
 limit=int(os.getenv('LIMIT','240'));g=Generator();p=pq.read_table('/tmp/wiki.parquet')
 while not Path('wiki_plans.jsonl').exists():time.sleep(2)
 with open('wiki_plans.jsonl') as f,open('generated.jsonl','a') as out:
  done=sum(1 for _ in open('generated.jsonl'))
  for n,s in enumerate(p.slice(7500,limit).to_pylist()):
   line=f.readline()
   while not line:time.sleep(1);line=f.readline()
   i,sets=json.loads(line);assert i==n+7500
   if n<done:continue
   q,t,d=parts(s);r={};cache={}
   if length(prompt(q,d,sets['full']))>2048:
    out.write(json.dumps(dict(i=i,skipped='full prompt exceeds 2048 token memory cap'))+'\n');out.flush();continue
   methods=['full','lxii','pair','dp'];methods=methods[n%4:]+methods[:n%4]
   for m in methods:
    j=sets[m];text=prompt(q,d,j)
    if text not in cache:cache[text]=g(text)
    z=cache[text].copy();z.update(em=em(z['answer'],s['answer']),f1=f1(z['answer'],s['answer']),support=supported(z['answer'],[d[k] for k in j]))
    r[m]=z
   out.write(json.dumps(dict(i=i,gold=s['answer'],results=r))+'\n');out.flush()
   if n%10==0:print(n,flush=True)
if __name__=='__main__':main()
