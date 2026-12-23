# Reuse query definitions on the same local dataset
exec(open('sql.py').read().split("with open('sql.csv'")[0])
def choose(rows,t,k,ok):
 known=sum(b-a+1 for a,b,l,h in parts if l>=t)
 hi=sum(b-a+1 for a,b,l,h in parts if h>=t)
 needed=k-known if ok else hi-k+1
 values={i:z if ok else parts[i][1]-parts[i][0]+1-z for i,z in rows.items()}
 use={}
 for i in sorted(rows,key=values.get,reverse=True):
    if needed<=0:break
    needed-=values[i];use[i]=rows[i]
 assert needed<=0
 return use
with open('minimal.csv','w') as f:
 out=csv.writer(f);out.writerow('t k ok method rows tokens'.split())
 for t in (200,400,600,800,1000,1200):
    for k in (1,N//20,N//4,N//2,3*N//4,N-1):
        for m in ['all','stop','minimum']:
            ok,r=solve('all' if m=='all' else 'stop',t,k)
            if m=='minimum':r=choose(r,t,k,ok)
            low=sum(b-a+1 for a,b,l,h in parts if l>=t)+sum(r.values())
            high=sum(b-a+1 for a,b,l,h in parts if h>=t)-sum(parts[i][1]-parts[i][0]+1-v for i,v in r.items())
            assert (low>=k if ok else high<k)
            tokens=len(tok.encode(f'At least {k} documents of length >= {t}?\n'+' '.join(f'{i}={v}' for i,v in r.items())).ids)
            out.writerow([t,k,int(ok),m,len(r),tokens])
print(pd.read_csv('minimal.csv').groupby('method')[['rows','tokens']].sum())
