import pyarrow.parquet as pq,sqlite3,csv,time,numpy as np,pandas as pd
from tokenizers import Tokenizer
tok=Tokenizer.from_file('tokenizer.json').compile()
rng=np.random.default_rng(606)
src=pq.read_table('../hp4.parquet',columns=['context']).to_pylist()
data=[len(''.join(x)) for r in src for x in r['context']['sentences']]
db=sqlite3.connect(':memory:')
db.execute('create table docs(id integer primary key, size integer)')
db.executemany('insert into docs values (?,?)',enumerate(data))
N=len(data);G=np.array_split(np.arange(N),16)
parts=[(int(g.min()),int(g.max()),min(data[g.min():g.max()+1]),max(data[g.min():g.max()+1])) for g in G]
def solve(mode,t,k):
 if mode=='count':return db.execute('select count(*)>=? from docs where size>=?',(k,t)).fetchone()[0],{}
 if mode=='offset':return db.execute('select 1 from docs where size>=? limit 1 offset ?',(t,k-1)).fetchone() is not None,{}
 # metadata bounds on remaining rows
 left=sum(b-a+1 for a,b,l,h in parts if l>=t)
 hi=sum(b-a+1 for a,b,l,h in parts if h>=t)
 res={}
 for i,(a,b,l,h) in enumerate(parts):
    if mode=='stop' and (left>=k or hi<k):break
    if l<t<=h:
        z=db.execute('select count(*) from docs where id between ? and ? and size>=?',(a,b,t)).fetchone()[0]
        res[i]=z;left+=z;hi-=b-a+1-z
 return left>=k,res
with open('sql.csv','w') as f:
 out=csv.writer(f);out.writerow('indexed rep t k method result us calls tokens'.split())
 for indexed in (0,1):
    if indexed:db.execute('create index idx on docs(size)')
    for rep in range(5):
     for t in (200,400,600,800,1000,1200):
        exact=sum(x>=t for x in data)
        for k in (1,N//20,N//4,N//2,3*N//4,N-1):
            for m in rng.permutation(['count','offset','all','stop']):
                start=time.perf_counter_ns();ok,rows=solve(m,t,k);us=(time.perf_counter_ns()-start)/1000
                assert ok==(exact>=k)
                tokens=len(tok.encode(f'At least {k} documents of length >= {t}?\n'+(' '.join(f'{i}={v}' for i,v in rows.items()) if m in ['all','stop'] else str(bool(ok)))).ids)
                out.writerow([indexed,rep,t,k,m,int(ok),us,len(rows) if m in ['all','stop'] else 1,tokens])
print(N,sqlite3.sqlite_version)
print(pd.read_csv('sql.csv').groupby(['indexed','method'])[['us','calls','tokens']].sum())
