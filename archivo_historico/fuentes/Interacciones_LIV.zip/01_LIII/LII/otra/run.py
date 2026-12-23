"""Python 3.12. Public Snow et al. labels. Exports aggregates only."""
from collections import defaultdict,Counter
from itertools import product
from random import Random
from pathlib import Path
import math,csv,hashlib,subprocess,sys,io

base='https://raw.githubusercontent.com/CrowdTruth/CrowdTruth-core/1330d5d275b01d93618513ca0956a0b559dd94a2/tutorial/data/'
sources=[('rte',800,'1',.001,'ad43a65dba852dcd108906f80a093fb9bba53c7d6f00e15529c47854e202d37c'),('temp',462,'after',.003,'c1301d7c01e68cefe784fb8a0a0cc5feeb42a423b57c5257173ff141c14ae23c')]
def result(total,tie):
    return int(total>5) if total!=5 else tie
def stop(stream,tie):
    total=0
    for i,b in enumerate(stream,1):
        total+=b
        lo=result(total,tie);hi=result(total+10-i,tie)
        if lo==hi:return i,lo
    raise RuntimeError()
def verify():
    for x in product((0,1),repeat=10):
        for tie in (0,1,2):
            i,ans=stop(iter(x),tie)
            assert ans==result(sum(x),tie)
            # At the previous prefix two completions have different outputs.
            s=sum(x[:i-1]);assert result(s,tie)!=result(s+11-i,tie)
def export(name,stats):
    with open(name,'w') as f:
        w=csv.DictWriter(f,fieldnames=stats[0].keys());w.writeheader();w.writerows(stats)
def load(tag,N,pos,digest):
    filename=tag+'.standardized.csv'
    raw=(Path(sys.argv[1])/filename).read_bytes() if len(sys.argv)>1 else subprocess.check_output(['curl','-fsSL','--retry','2',base+filename])
    assert hashlib.sha256(raw).hexdigest()==digest
    data=defaultdict(list);gold={}
    for row in csv.DictReader(io.StringIO(raw.decode())):
        k=row['orig_id'];data[k].append(int(row['response']==pos))
        assert gold.setdefault(k,int(row['gold']==pos))==int(row['gold']==pos)
    assert len(data)==N and all(len(v)==10 for v in data.values())
    return list(data.values()),list(gold.values())
def run():
    verify();summ=[];rounds=[]
    for tag,n,pos,unit,digest in sources:
        a,g=load(tag,n,pos,digest)
        coins=Random(52);ties=[coins.randrange(2) for _ in range(n)]
        rnd=Random(52)
        for rep in range(101):
            rows=[rnd.sample(row,10) if rep else row for row in a]
            for mode in ('binary','preserve_tie'):
                lengths=[];err=0;accuracy=0
                for idx,row in enumerate(rows):
                    tie=ties[idx] if mode=='binary' else 2
                    i,r=stop(iter(row),tie)
                    err+=int(r!=result(sum(row),tie));lengths.append(i)
                    accuracy+=int((r if r!=2 else ties[idx])==g[idx])
                assert err==0
                calls=[sum(i>=j for i in lengths) for j in range(1,11)]
                assert sum(calls)==sum(lengths)
                if rep==0:
                    for j,k in enumerate(calls,1):rounds.append(dict(data=tag,mode=mode,stage=j,requests=k))
                direct=n*10*unit
                budgets={f'gain_usd_batch_{b}':round(direct-unit*sum(math.ceil(k/b)*b for k in calls),4) for b in [1,10,20]}
                summ.append(dict(data=tag,mode=mode,permutation=rep,n=n,labels_full=n*10,labels_stop=sum(calls),different=err,correct_vs_gold=accuracy,cost_reported_usd=direct,**budgets))
    export('summary.csv',summ);export('stages.csv',rounds)
    for x in summ:
        if not x['permutation']: print(x)
    for mode in ['binary','preserve_tie']:
        group=[x for x in summ if x['mode']==mode]
        for field in ['labels_stop','gain_usd_batch_1','gain_usd_batch_10','gain_usd_batch_20']:
            values=[sum(x[field] for x in group if x['permutation']==r) for r in range(101)]
            print(mode,field,values[0],min(values[1:]),sum(values[1:])/100,max(values[1:]))
if __name__=='__main__':run()
