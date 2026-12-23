from motor import run,lower
import numpy as np, matplotlib,json,math,random,csv,struct,hashlib
from pathlib import Path
from itertools import chain
names=['individual','dorf4','split16','first16','first8','first4','split16_1','first16_1','first8_1','context']
def select(x,prior,b):
    if b==0:return len(x),list(x)
    if b==9:return context(x,prior)
    m,size,policy=[('dorf',4,None),('split',16,None),('first',16,None),('first',8,None),('first',4,None),('split',16,(16,1)),('first',16,(16,1)),('first',16,(8,1))][b-1]
    return run(x,m,size,policy,True)
def costs(x,prior):
    z=[len(x),run(x,'dorf',4),run(x,'split'),run(x,'first'),run(x,'first',8),run(x,'first',4),run(x,'split',policy=(16,1)),run(x,'first',policy=(16,1)),run(x,'first',policy=(8,1))]
    return np.array(z+[context(x,prior)[0]])
def context(x,prior):
    # temporal history of eight bits and optionally aligned previous row
    y=[];c=0
    while len(y)<len(x):
        i=len(y); b=1 if sum(y[-8:])>=2 or (prior and prior[i]) else 16
        j=min(len(x),i+b);c+=1
        if not any(x[i:j]):y.extend([0]*(j-i));continue
        while j-i>1:
            m=(i+j)//2;c+=1
            if any(x[i:m]):j=m
            else:y.extend([0]*(m-i));i=m
        y.append(1)
    assert y==x
    return c,y
def bench(tag,rows,spatial=False):
    blocks=[(x[i:i+128],rows[t-1][i:i+128] if spatial and t else None) for t,x in enumerate(rows) for i in range(0,len(x),128)]
    K=len(names);T=len(blocks);eta=math.sqrt(8*math.log(K)/T);rng=random.Random(37)
    tot=np.zeros(K);recent=tot.copy();h=f=lb=n=p=0;expected=0
    recovered=[]
    for x,prior in blocks:
        prob=np.exp(-eta*(tot-tot.min())/640);prob/=prob.sum()
        a=rng.choices(range(K),prob)[0];b=int(recent.argmin())
        paid,y=select(x,prior,b);recovered.extend(y)
        z=costs(y,prior);assert paid==z[b] and y==x
        # # full information simulation, only selected arm charged
        assert z.max()<=640 and z.min()>=lower(x)
        h+=z[a];f+=z[b];expected+=prob@z;tot+=z;recent=.9*recent+z
        lb+=lower(x);n+=len(x);p+=sum(x)
    bound=640*math.sqrt(T*math.log(K)/2)
    assert expected<=tot.min()+bound+1e-6
    row=[tag,n,p,lb,*map(int,tot),h,round(expected,2),f,round(bound,2)]
    print(row);writer.writerow(row)
    return recovered
def audit():
    raw=[]
    rows=[];base=events=unique=err=count=0
    with open('trace.bin','wb') as out:
        for i in range(39):
            for r in json.load(open('56/data/%04d.json'%i)):
                a=np.array(json.loads(r['c']));t=np.array(json.loads(r['d']),dtype=np.int64)
                v=np.rint(a*10).astype(np.int64);assert np.allclose(v,a*10,rtol=0,atol=1e-8)
                # raw decimal tenths, before any lossy coding
                x=(abs(np.diff(v))>100).astype(int).tolist();rows.append(x)
                raw.append((v,t))
    decoded=iter(bench('bolite',rows))
    with open('trace.bin','wb') as out:
        for v,t in raw:
                x=[next(decoded) for _ in range(len(v)-1)]
                ids=sorted({j+k for j,e in enumerate(x) if e for k in (0,1)})
                q=float((np.diff(t)*(v[1:]+v[:-1])).sum())/72000000
                code=round(q*10000);err=max(err,100*abs(code/10000-q)/q)
                out.write(struct.pack('<IIH',len(v),code,len(ids)))
                for j in ids:out.write(struct.pack('<HIh',j,int(t[j]-t[0]),int(v[j])))
                base+=len(v);events+=sum(x);unique+=len(ids);count+=1
    print('trace',count,base,events,unique,err,Path('trace.bin').stat().st_size)
    with open('trace.bin','rb') as src:
        for x in rows:
            n,q,k=struct.unpack('<IIH',src.read(10));d={}
            for _ in range(k):
                j,t,v=struct.unpack('<HIh',src.read(8));d[j]=v
            assert [int(j in d and j+1 in d and abs(d[j]-d[j+1])>100) for j in range(n-1)]==x
        assert not src.read()
    return rows
with open('bench.csv','w') as f:
    writer=csv.writer(f);writer.writerow(['source','n','events','certificate_block',*names,'hedge37','expectation','discounted','bound'])
    ecg=np.load('ecg.dat')['ecg'].astype(int)
    bench('ecg',[(abs(np.diff(ecg))>40).astype(int).tolist()])
    dem=np.load(matplotlib.get_data_path()+'/sample_data/jacksboro_fault_dem.npz')['elevation'].astype(float)
    assert np.isfinite(dem).all()
    bench('dem',(abs(np.diff(dem,axis=1))>5).astype(int).tolist(),True)
    audit()
