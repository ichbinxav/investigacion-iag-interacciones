"""Report actual measured results. Partial campaigns clearly identified."""
import argparse,csv,json
from pathlib import Path
from evaluate import read_lines,score
from optimize_gpu import main as unused
p=argparse.ArgumentParser();p.add_argument('manifest');a=p.parse_args()
with open(a.manifest) as f:tasks=list(csv.reader(f,delimiter='\t'))
complete=0;folders=set()
for model,m,v,n,dir,c,rate in tasks:
 root=Path(dir)
 if m=='profile':
  f=root/'profiles.jsonl';count=sum(1 for _ in open(f)) if f.exists() else 0;expected=5*int(n)
 elif m=='compute':
  f=root/'compute.jsonl';count=sum(1 for _ in open(f)) if f.exists() else 0;expected=144
 else:
  count=len(read_lines(root/(v+'.jsonl')));expected=int(n);folders.add(root)
 complete+=count==expected
 print(Path(model).name,v,count,expected,'COMPLETE' if count==expected else 'PENDING')
print('COMPLETE TASKS',complete,'/',len(tasks))
for root in sorted(folders):
 print('\nMODEL',root)
 score(argparse.Namespace(out=root))
