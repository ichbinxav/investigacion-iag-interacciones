from xl import *
from core import train
from collections import deque
from motor import lower
from pathlib import Path
import numpy as np,csv,hashlib,struct,matplotlib,pickle,json,bz2
modes=['tree',(16,1),(8,1),(1,1),(16,16),(16,2),(4,1)]
def bench(tag,rows,spatial=False):
    history=deque(maxlen=32);out=[];m=train([])
    costs=np.zeros(len(modes));total=np.zeros(13,dtype=np.int64)
    for row in rows:
        for i in range(0,len(row),128):
            x=row[i:i+128]
            if total[0]%16==0:m=train(history)
            mode=modes[int(costs.argmin())]
            clean,a,y,_=measure(x,mode,m,2)
            out.extend(y);history.append(y)
            vals=np.array([measure(y,t,m,2)[0] for t in modes])
            costs=.9*costs+vals
            err={0,1};spread={0,max(1,a-1)}
            bad=measure(x,mode,m,2,err)[0]
            other=measure(x,mode,m,2,spread)[0]
            comp=repeat(x,mode,m,2,err)
            comp2=repeat(x,mode,m,2,spread)
            total+=[1,len(x),sum(x),3*lower(x),clean,3*a,bad,comp,other,comp2,vals[0],vals[1],vals[4]]
    print(tag,*total,flush=True);writer.writerow([tag,*total]);f.flush()
    return out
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
with open('xl.csv','w') as f:
    writer=csv.writer(f);writer.writerow('source blocks n positives lb clean repeat burst burst_repeat spread spread_repeat tree first16 fixed16'.split())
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
    for name,v in [('daily-min-temperatures',5),('daily-total-female-births',20),('monthly-sunspots',40)]:
        data=[float(r[-1]) for r in list(csv.reader(open(name+'.csv')))[1:] if r]
        bench(name,[(abs(np.diff(data))>v).astype(int).tolist()])
    for name in ['power','bike','concrete','wine','air','temperaturas','abalone']:
        a=np.array([float(r[-1]) for r in list(csv.reader(open('datos/'+name+'.csv')))[1:]])
        n=len(a)//3
        bench(name,[(a[n:]>sorted(a[:n])[int(n*.95)]).astype(int).tolist()])
    for name,v in [('max',6),('stock',2)]:
        data=[float(r[-1]) for r in list(csv.reader(open(name+'.csv')))[1:] if r]
        bench(name,[(abs(np.diff(data))>v).astype(int).tolist()])
    face=np.frombuffer(bz2.decompress(Path('face.dat').read_bytes()),dtype=np.uint8).reshape(768,1024,3).astype(int)
    bench('face',(abs(np.diff(face[:,:,0],axis=1))>30).astype(int).tolist())
