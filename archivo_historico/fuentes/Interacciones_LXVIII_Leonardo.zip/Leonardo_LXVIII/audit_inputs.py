from evaluate import *
from tokenizers import Tokenizer
tok=Tokenizer.from_file('q63tok').compile()
rows=load();tot={}
for m in METHODS:
 n=h=0
 for s in rows:
  p=render(s,m)
  n+=len(tok.encode('Answer the question with a short answer.\nQuestion: '+s['question']+'\nContext: '+p+'\nAnswer:').ids)
  f=set(zip(s['support']['title'],s['support']['sent_id']))
  h+=f<={(s['titles'][j],k) for j,k in s['plans'][m]}
 tot[m]=(n,h)
print('Historical prompt, not exact GPU chat template')
for m,(n,h) in tot.items():print(m,n,round(100*(1-n/tot['full'][0]),4),h,flush=True)
