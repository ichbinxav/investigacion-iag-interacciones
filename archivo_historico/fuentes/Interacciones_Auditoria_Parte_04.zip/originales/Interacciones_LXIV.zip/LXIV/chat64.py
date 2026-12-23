"""Private offline benchmark harness. Never sends documents to an external provider."""
import time,hashlib,json,re
from collections import OrderedDict
from sdk import Core
from select62 import prompt
from generation64 import supported
class ExactCache:
 def __init__(self,capacity=256,ttl=600):
  self.capacity=capacity;self.ttl=ttl;self.d=OrderedDict()
 def key(self,scope,model,params,p):
  if not all(scope):raise ValueError('tenant, ACL, snapshot must be supplied')
  return hashlib.sha256(json.dumps([scope,model,params,p],ensure_ascii=False,sort_keys=True).encode()).hexdigest()
 def get(self,k):
  value=self.d.pop(k,None)
  if value is not None and value[0]>time.monotonic():
   self.d[k]=value;return dict(value[1])
  return None
 def put(self,k,value):
  self.d[k]=(time.monotonic()+self.ttl,dict(value))
  while len(self.d)>self.capacity:self.d.popitem(last=False)
class Chat:
 def __init__(self,generator,token_count,model='local/FLAN-T5-Small-ONNX',cache=None,selector=None):
  self.g=generator;self.count=token_count;self.model=model;self.cache=cache or ExactCache();self.selector=selector or Core()
 def ask(self,question,titles,bodies,*,scope,mode='full',approved=False,prices=(2.,8.),cpu_hour=1.,margin_threshold=None):
  if len(titles)!=len(bodies) or not titles or not question.strip():raise ValueError('invalid input')
  if mode not in ('full','adaptive'):raise ValueError('unknown mode')
  if len(scope)!=3:raise ValueError('scope must have tenant, ACL and snapshot')
  if min(*prices,cpu_hour)<0:raise ValueError('negative price')
  t=time.perf_counter();cpu=time.process_time()
  docs=[x+'\n'+y for x,y in zip(titles,bodies)]
  full=prompt(question,docs,range(len(docs)))
  p=full;j=list(range(len(docs)))
  if mode=='adaptive' and approved:
   plan=self.selector.plan(question,titles,bodies,True)
   if plan.get('prompt') is not None:p=plan['prompt'];j=plan['indices']
  prep_cpu=time.process_time()-cpu
  # Exact answer cache only (not model-provider prefix cache). Equal prompt and settings, scoped to approved data.
  params={'greedy':True,'max_new_tokens':12}
  def key(s):return self.cache.key(scope,self.model,params,s)
  def cost(r):return (r['input']*prices[0]+r['output']*prices[1])/1e6
  calls=[]
  def invoke(s):
   k=key(s);r=self.cache.get(k)
   if r is not None:
    calls.append(dict(cache_hit=True,input=0,output=0,cost=0.,answer=r['answer']))
   else:
    r=self.g(s);self.cache.put(k,r)
    calls.append(dict(cache_hit=False,input=r['input'],output=r['output'],cost=cost(r),answer=r['answer']))
   return r
  # If full is already cached, never spend tokens compressing. Otherwise use lower actual prompt length.
  if self.cache.get(key(full)) is not None or self.count(p)>=self.count(full):p=full;j=list(range(len(docs)))
  result=invoke(p);reason='full' if p==full else 'reduced'
  # Optional risk heuristic; no correctness guarantee. Counts both calls when necessary.
  if p!=full and margin_threshold is not None and (result.get('margin',float('-inf'))<margin_threshold or not supported(result['answer'],[docs[k] for k in j])):
   result=invoke(full);reason='expanded'
  return dict(answer=result['answer'],mode=reason,full_tokens=self.count(full),input=sum(v['input'] for v in calls),output=sum(v['output'] for v in calls),calls=calls,estimate=sum(v['cost'] for v in calls)+prep_cpu*cpu_hour/3600,wall=time.perf_counter()-t,selector_cpu=prep_cpu,certification='none; heuristic expansion only')
def smoke():
 from infer import Generator
 g=Generator();c=Chat(g,lambda p:len(g.tok.encode(p).ids))
 docs=['Paris is the capital of France.','London is the capital of the United Kingdom.','The Nile is a river.']
 for mode in ['full','adaptive','full']:
  print(json.dumps(c.ask('What is the capital of France?',['France','UK','Nile'],docs,scope=('demo','public','v1'),mode=mode,approved=True)))
if __name__=='__main__':smoke()
