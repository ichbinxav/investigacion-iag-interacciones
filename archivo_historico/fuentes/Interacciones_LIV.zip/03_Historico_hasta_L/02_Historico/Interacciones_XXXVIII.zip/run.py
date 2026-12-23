import struct,pickle,hashlib
from pathlib import Path
from core import *
from motor import lower,run
import csv,math,numpy as np,matplotlib,json
from collections import deque
def test(tag,rows,spatial=False):
    recovered=[];history=deque(maxlen=32);result=Counter();m=train([])
    for row in rows:
        for i in range(0,len(row),128):
            x=row[i:i+128]
            if result['blocks']%16==0:m=train(history)
            y,a,b,fail=execute(x,m)
            assert y==x and not fail
            history.append(y);recovered.extend(y)
            noisy=execute(x,m,(a//2,))
            assert noisy[0]==x
            result.update(dict(blocks=1,n=len(x),events=sum(x),lb=lower(x),first=run(x,'first',policy=(16,1)),learned=a,robust=b,tripled=3*a,double=2*a,one_flip=noisy[2],double_fault=a+a//2+2))
    print(tag,dict(result),flush=True);writer.writerow([tag,*result.values()])
    return recovered
bench=test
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
with open('results.csv','w') as f:
    writer=csv.writer(f);writer.writerow('source blocks n events lb first learned robust tripled double one_flip double_fault'.split())
    ecg=np.load('ecg.dat')['ecg'].astype(int)
    bench('ecg',[(abs(np.diff(ecg))>40).astype(int).tolist()])
    dem=np.load(matplotlib.get_data_path()+'/sample_data/jacksboro_fault_dem.npz')['elevation'].astype(float)
    assert np.isfinite(dem).all()
    bench('dem',(abs(np.diff(dem,axis=1))>5).astype(int).tolist(),True)
    audit()
    blob=Path('ascent.dat').read_bytes()
    if hashlib.sha256(blob).hexdigest()!='03ce124c1afc880f87b55f6b061110e2e1e939679184f5614e38dacc6c1957e2':raise ValueError()
    img=np.array(pickle.loads(blob),dtype=int)
    bench('ascent',(abs(np.diff(img,axis=1))>20).astype(int).tolist())
