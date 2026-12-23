"""Reproducible, compressed transcripts. A separate command audits them."""
from base64 import b64encode,b64decode
from collections import Counter
import gzip,sys,json
from time import process_time
from isolated import loadbatch,bootstrap,source
from compact import optimize
from run import save,OUT,pack

def freeze(seed):
    g,_=bootstrap()
    compare=loadbatch(seed)
    start=process_time()
    with gzip.GzipFile(filename=str(OUT/f'transcript_{seed}.jsonl.gz'),mode='wb',mtime=0,compresslevel=5) as z:
        for label,i,p in compare:
            r,h=optimize(g,*source(p),walk=True)
            data=[[list(w),b64encode(bytes(y)).decode()] for w,y in h.items()]
            z.write((pack(dict(family=label,index=i,proposal=r,evidence=data))+'\n').encode())
            if i==39:print('ready',seed,label,flush=True)
    print('generation CPU, s',round(process_time()-start,4),flush=True)

def read(seed):
    with gzip.open(OUT/f'transcript_{seed}.jsonl.gz','rt') as z:
        for line in z:
            r=json.loads(line)
            yield r['family'],r['index'],r['proposal'],{tuple(w):tuple(b64decode(y)) for w,y in r['evidence']}

def history_only(seed):
    from compact_check import check
    count=0
    for f,i,r,h in read(seed):
        assert check(r['model'],7,r['ids'],h),(f,i)
        count+=1
    print(seed,'pure transcripts',count)

def minimum(p):
    # Independent minimization on the reference, after the estimates are saved.
    alive={0}; pending=[0]
    for q in pending:
        for w in p[q]:
            for v in w:
                if v!='x' and ord(v)-65 not in alive:
                    alive.add(ord(v)-65)
                    pending.append(ord(v)-65)
    labels=[0]*len(p)
    while True:
        names={}
        nxt=[]
        for row in p:
            pattern=tuple(tuple(-1 if k=='x' else labels[ord(k)-65] for k in rule) for rule in row)
            nxt.append(names.setdefault(pattern,len(names)))
        if nxt==labels:
            return len({labels[q] for q in alive})
        labels=nxt

def audit(seed):
    from compact_check import check
    from checker import certificate
    from cancel import decoder
    totals=Counter();groups={};sizes=Counter();items=[]
    start=process_time()
    for (a,j,p),(f,i,r,h) in zip(loadbatch(seed),read(seed),strict=True):
        assert (a,j)==(f,i) and r['status']=='ready'
        assert (len(h),sum(map(len,h)),sum(map(len,h.values())))==(r['queries'],r['inputs'],r['outputs'])
        # Check the data against the actual black box AFTER the tape was locked.
        oracle=source(p)[1]
        assert all(oracle(w)==y for w,y in h.items())
        ok=check(r['model'],7,r['ids'],h)
        proof=certificate(r['model'],p)
        true_size=minimum(p)
        assert ok and proof['ok'] and true_size==r['states']
        sizes[true_size]+=1
        # Last possible initial read and a replacement read of the final
        # experiment are both corrupted. Count a worst-case replay.
        logical=len(h)
        def faulty(w):
            y=h[w]
            return y+(0,) if guarded.stats['calls'] in (3*logical,3*logical+1) else y
        guarded=decoder(faulty,2)
        assert all(guarded(w)==y for w,y in h.items())
        assert guarded.stats['calls']==3*logical+2
        # A corruption is caught if a claimed observation is tampered with.
        tampered=h.copy()
        first=next(iter(h))
        tampered[first]=tampered[first]+(0,)
        assert not check(r['model'],7,r['ids'],tampered)
        stats=dict(certified=int(ok),exact=int(proof['ok']),size=int(r['states']==true_size),
            queries=logical,inputs=r['inputs'],outputs=r['outputs'],edits=len(r['trace']),
            corrected=int(bool(r['trace'])),faulty_calls=guarded.stats['calls'],
            nonadaptive=guarded.stats['fixed'])
        totals.update(stats)
        groups.setdefault(f,Counter()).update(stats)
        items.append(dict(family=f,index=i,minimum=true_size,proof=proof,**stats))
    print(seed,totals,sizes,'audit CPU',round(process_time()-start,4),flush=True)
    save(f'reduced_{seed}.json',dict(totals=totals,groups=groups,sizes=sizes,results=items))

if __name__=='__main__':
    mode,seed=sys.argv[1:]
    {'freeze':freeze,'audit':audit,'history':history_only}[mode](int(seed))
