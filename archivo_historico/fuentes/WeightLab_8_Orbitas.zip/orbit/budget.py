"""Measure standalone equivalent for controls with the same tokenizer and model configuration."""
from orbit import *
import zipfile,io,csv
class Counter:
 def __init__(self):self.n=self.size=0
 def tell(self):return self.n
 def seek(self,n,w=0):
    self.n=n if not w else (self.n+n if w==1 else self.size+n);return self.n
 def write(self,b):self.n+=len(b);self.size=max(self.n,self.size);return len(b)
 def flush(self):pass
rows=[['model','tag','N','bytes','bpw','method']]
for n,t in [(70,'safe'),(70,'pkg3'),(70,'pkg25'),(1000,'ref'),(1000,'mix')]:
 data=json.load(open(f'{n}_{t}_new8.json'));m=data['params']
 p=Counter()
 # ZIP_STORED has the same length for any payload of the same size
 with zipfile.ZipFile(p,'w',compression=zipfile.ZIP_STORED) as f:
    with f.open(f'{n}_w7.bin','w') as w:
        b=bytes(1<<20);left=data['bytes']
        while left:w.write(b[:min(len(b),left)]);left-=min(len(b),left)
    f.writestr('tokenizer.json.xz',lzma.compress(Path('tokenizer.json').read_bytes()))
    f.write('config70.json' if n==70 else 'config1.json','config.json')
 rows.append([n,t,m,p.size,p.size*8/m,'conjunto ZIP_STORED equivalente'])
for f in sorted(Path('.').glob('*_size.json')):
 n,t,_=f.stem.split('_');d=json.load(f.open());rows.append([n,t,d['N'],d['bytes'],d['bytes']*8/d['N'],'contenedor físico'])
with open('budget.csv','w',newline='') as f:csv.writer(f).writerows(rows)
