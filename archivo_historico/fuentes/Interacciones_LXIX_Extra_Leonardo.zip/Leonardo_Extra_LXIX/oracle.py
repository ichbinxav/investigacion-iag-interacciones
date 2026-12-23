import gzip,json,csv
from pathlib import Path
from tokenizers import Tokenizer
from collections import defaultdict
p=Path('/mnt/data/Leonardo_LXVIII')
tok=Tokenizer.from_file(str(p/'q63tok')).compile()
rows=[json.loads(l) for l in gzip.open(p/'questions.jsonl.gz','rt')]
def count(q,c):
 return len(tok.encode('Answer the question with a short answer.\nQuestion: '+q+'\nContext: '+c+'\nAnswer:').ids)
def render(s,p):
 b=s['sentences'];t=s['titles'];p=sorted(set(map(tuple,p)))
 return '\n'.join(t[j]+'\n'+''.join(b[j][l] for a,l in p if a==j) for j in sorted(set(a for a,l in p)))
out=[]
for s in rows:
 full=set(map(tuple,s['plans']['full']));G=set(zip(s['support']['title'],s['support']['sent_id']))
 good={(j,l) for j,l in full if (s['titles'][j],l) in G}
 known=len(s['titles'])==len(set(s['titles'])) and len(good)==len(G)
 base=count(s['question'],render(s,full))
 for m in ['A','B','C','D','crossfit','prior']:
  z=set(map(tuple,s['plans'][m]));c=count(s['question'],render(s,z));hit=G<={(s['titles'][j],l) for j,l in z}
  # Conservative fallback if supporting annotation cannot be mapped unambiguously.
  fixed=z if hit else (z|good if known else full)
  assert (G<={(s['titles'][j],l) for j,l in fixed}) or not known
  final=count(s['question'],render(s,fixed))
  # full replay only on incomplete annotated evidence; this is oracle and excludes final answer certainty.
  replay=c+(base if not hit else 0)
  inc=c if hit else final
  targeted=c+(final if not hit else 0)
  out.append([s['id'],m,base,c,int(hit),len(good-z),inc,replay,targeted,int(known)])
with open('oracle.csv','w') as f:
 w=csv.writer(f);w.writerow('id method full initial hit missing incremental full_retry targeted_retry known'.split());w.writerows(out)
for m in ['A','B','C','D','crossfit','prior']:
 a=[r for r in out if r[1]==m];f=sum(r[2] for r in a)
 print(m,'losses',sum(not r[4] for r in a),'slack for 60%',round(.4*f-sum(r[3] for r in a)), 'added missing',sum(r[6]-r[3] for r in a),'raw',1-sum(r[3] for r in a)/f,'incremental_oracle',1-sum(r[6] for r in a)/f,'full_replay_oracle',1-sum(r[7] for r in a)/f,'targeted_retry_oracle',1-sum(r[8] for r in a)/f)
