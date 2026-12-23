import json,sys,re,string,gzip
from scipy.stats import binomtest
B=sys.argv[1];O=sys.argv[2]
rd=lambda f:{r['id']:r for r in map(json.loads,open(B+'/Interacciones/'+f+'.jsonl'))}
g={s['id']:s for s in map(json.loads,gzip.open(O+'/IX_Lanzar/questions.jsonl.gz','rt'))}
def norm(a):
 a=a.lower().translate(str.maketrans('','',string.punctuation));return ' '.join(re.sub(r'\b(a|an|the)\b',' ',a).split())
def sub(v,x):return norm(x) in norm(v)
def pal(v,x):
 a,b=norm(v).split(),norm(x).split()
 if b in (['yes'],['no']):return a[:1]==b
 return bool(b) and any(a[i:i+len(b)]==b for i in range(len(a)-len(b)+1))
f=rd('full')
for m in 'EB':
 r=rd(m);k=[i for i in r if i in f]
 for n,h in (('exacta',lambda v,x:norm(v)==norm(x)),('subcadena',sub),('palabras',pal)):
  a=[h(f[i]['answer'],g[i]['gold']) for i in k];b=[h(r[i]['answer'],g[i]['gold']) for i in k]
  w=sum(y and not x for x,y in zip(a,b));l=sum(x and not y for x,y in zip(a,b))
  print(m,len(k),n,'completo',sum(a),'metodo',sum(b),'+%d/-%d p=%.3g'%(w,l,binomtest(w,w+l).pvalue))
 print(' ahorro entrada real',1-sum(r[i]['input'] for i in k)/sum(f[i]['input'] for i in k),'si/no en oro',sum(norm(g[i]['gold']) in('yes','no') for i in k))
import collections
r=rd('E');sn=[i for i in f if norm(g[i]['gold']) in('yes','no')]
print('si/no: subcadena completo',sum(sub(f[i]['answer'],g[i]['gold']) for i in sn),'primera palabra',sum(pal(f[i]['answer'],g[i]['gold']) for i in sn),'E',sum(sub(r[i]['answer'],g[i]['gold']) for i in sn),sum(pal(r[i]['answer'],g[i]['gold']) for i in sn),len(sn))
