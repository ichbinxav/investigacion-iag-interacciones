"""Diagnostic switches only. These hybrids do not obey either size constraint."""
from model import *
class Cross(Model):
 def __init__(self,num,body,lex):
    super().__init__(num,body)
    self.table=Model(num,lex)
    if hasattr(self,'mapping'):del self.mapping
    if hasattr(self.table,'mapping'):self.mapping=self.table.mapping
 def stream(self,k):
    if 'embed' in k:yield from self.table.stream(k)
    else:yield from super().stream(k)
ids=np.load('hold.npy')[::4]
for b,l in [('mix','ref'),('ref','mix')]:
 m=Cross(1000,b,l)
 result=m.eval(ids)
 for k in ('mode','bytes','bpw'):result.pop(k)
 result['body']=b;result['vocabulary']=l
 print(b,l,result['ppl'],result['accuracy'],flush=True)
 json.dump(result,open('cross_'+b+'_'+l+'.json','w'))
