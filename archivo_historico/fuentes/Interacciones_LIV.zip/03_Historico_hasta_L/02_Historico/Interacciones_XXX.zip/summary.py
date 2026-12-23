import csv,collections
from pathlib import Path
out=collections.defaultdict(collections.Counter)
def name(a):return 'original' if Path('datos/'+a['base']+'.npz').exists() else 'external'
for a in csv.DictReader(open('results.csv')):
 for k in (name(a),a['base']):
  out[k].update({c:int(n)for c,n in a.items() if c not in ('base','b','plan')});out[k]['n']+=128
for k,d in out.items():print(k,*[d[i]for i in 'n pos old calls volume robust1 robust2 fixed best'.split()])
out.clear()
for a in csv.DictReader(open('noise.csv')):
 out[(name(a),a['method'])].update({c:int(n)for c,n in a.items() if c not in ('base','b','method')})
for k,d in out.items():print(k,*d.values())
out.clear()
for a in csv.DictReader(open('optimal.csv')):
 out[name(a)].update({c:int(n)for c,n in a.items() if c not in ('base','b')})
for k,d in out.items():print(k,d)
out.clear()
for a in csv.DictReader(open('rivals.csv')):
 out[name(a)].update({c:int(n)for c,n in a.items() if c not in ('base','b')})
for k,d in out.items():print(k,d)
