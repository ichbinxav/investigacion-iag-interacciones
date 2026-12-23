from experiment import *
sel={(a['base'],int(a['b'])):int(a['plan']) for a in csv.DictReader(open('gain.csv'))}
with open('pairs.csv','w') as stream:
 w=csv.writer(stream);w.writerow(['base','b','plan']+['c'+str(i) for i in range(27)]+['f'+str(i)+str(m) for i in range(3) for m in range(4)])
 for f in sorted(Path('datos').glob('*.npz'))+sorted(Path('nuevos').glob('*.npz')):
  failed=set()
  for b,x,y in blocks(f):
   p=plans(x);j=sel[f.stem,b];vals=[]
   for plan in p:
    path={}
    def read(q):path[q]=bool(q&y);return path[q]
    assert search(read,plan)==y
    vals.append(len(path))
    if plan==p[j]:trace=list(path)
   counts=[]
   for i in range(3):
    for m in range(4):
     c=0
     for q in trace:
      c+=1
      if (i,m) in failed:continue
      c+=1
      if i<2 and [bool((y&(y-1))&q),False,True,not bool(y&q)][m]!=bool(y&q):
       c+=1;failed.add((i,m))
     counts.append(c)
   w.writerow([f.stem,b,j,*vals,*counts])
  stream.flush()
