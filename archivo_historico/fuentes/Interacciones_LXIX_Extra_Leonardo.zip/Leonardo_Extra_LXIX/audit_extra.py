import gzip,json,csv
from tokenizers import Tokenizer
src='/mnt/data/Leonardo_LXVIII/'
tok=Tokenizer.from_file(src+'q63tok').compile()
S=[json.loads(l) for l in gzip.open(src+'questions.jsonl.gz','rt')]
P={s['id']:s['plans'] for s in map(json.loads,gzip.open('extra_plans.jsonl.gz','rt'))}
tot={}
for s in S:
 t=s['titles'];B=s['sentences'];q=s['question'];full=set(map(tuple,s['plans']['full']));g=set(zip(s['support']['title'],s['support']['sent_id']));good={(j,l) for j,l in full if (t[j],l) in g}
 def c(p):
  p=sorted(p);txt='\n'.join(t[j]+'\n'+''.join(B[j][l] for a,l in p if a==j) for j in sorted({a for a,l in p}))
  return len(tok.encode('Answer the question with a short answer.\nQuestion: '+q+'\nContext: '+txt+'\nAnswer:').ids)
 f=c(full)
 for name,plan in P[s['id']].items():
  z=set(map(tuple,plan));n=c(z);hit=g<={(t[j],l) for j,l in z};fix=c(z|good) if not hit else n
  v=tot.setdefault(name,[0,0,0,0,0]);v[0]+=f;v[1]+=n;v[2]+=hit;v[3]+=fix;v[4]+=n+f*(not hit)
with open('extra_summary.csv','w') as stream:
 w=csv.writer(stream);w.writerow(['method','full','initial','complete','saving','pre_generation_oracle_saving','full_replay_oracle_saving'])
 for k,(f,n,h,fix,r) in sorted(tot.items()):
  w.writerow([k,f,n,h,1-n/f,1-fix/f,1-r/f]);print(k,'saving',1-n/f,'evidence',h,'oracle full retry',1-r/f)
