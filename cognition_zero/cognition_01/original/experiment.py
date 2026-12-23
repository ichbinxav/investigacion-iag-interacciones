#!/usr/bin/env python3
"""COGNITION-01, CPU-only, standard library. No model or neural training.
Synthetic finite deterministic domains; target code never supplied to learner.
"""
import argparse, csv, json, random, time, itertools, collections, statistics
from pathlib import Path

def mapping(n, f): return bytes(f(i) for i in range(n))
def pad(t): return t+bytes(range(len(t),256))
def compose(a,b): return a.translate(pad(b))
def domains():
    def grid(i, fn, p=7):
        a,b=fn(i//p,i%p); return (a%p)*p+b%p
    def bits(i,fn): return fn(i)&63
    def trit(i,fn):
        a,b,c=fn(i//9,(i//3)%3,i%3); return (a%3)*9+(b%3)*3+c%3
    return {
     'grid49':[mapping(49,lambda i,f=f:grid(i,f)) for f in [
       lambda a,b:(a+1,b),lambda a,b:(a,b+1),lambda a,b:(b,a),
       lambda a,b:(a+b,b),lambda a,b:(a,b+a),lambda a,b:(a+b*b,b),
       lambda a,b:(a,b+a*a),lambda a,b:(2*a,b)]],
     'bits64':[mapping(64,lambda i,f=f:bits(i,f)) for f in [
       lambda a:a^1,lambda a:a^9,lambda a:(a<<1)|(a>>5),
       lambda a:(a>>1)|(a<<5),lambda a:a^((a<<2)&63),
       lambda a:a^((a>>3)&63),lambda a:a+1,lambda a:((a&7)<<3)|(a>>3)]],
     'trits27':[mapping(27,lambda i,f=f:trit(i,f)) for f in [
       lambda a,b,c:(a+1,b,c),lambda a,b,c:(a,b+1,c),
       lambda a,b,c:(b,c,a),lambda a,b,c:(b,a,c),
       lambda a,b,c:(a+b,b,c),lambda a,b,c:(a,b+c,c),
       lambda a,b,c:(a,b,c+a*b),lambda a,b,c:(a,b+1 if a==0 else b,c)]]
    }

def program_map(seq, ops):
    t=bytes(range(len(ops[0])))
    for op in seq: t=compose(t,ops[op])
    return t

def make_tasks(ops,seed):
    r=random.Random(seed); n=len(ops[0]); seen={bytes(range(n)),*ops}; tasks=[]; motifs=[]
    def add(seq, phase, repeat=False):
        target=program_map(seq,ops)
        if target in seen and not repeat: return False
        seen.add(target); samples=r.sample(range(n),16)
        tasks.append((phase,tuple(seq),target,tuple(samples[:8]),tuple(samples[8:])))
        return True
    for _ in range(500):
        if len(motifs)==8: break
        seq=tuple(r.randrange(8) for _ in range(r.choice([2,3])))
        if add(seq,'acquisition'): motifs.append(seq)
    assert len(motifs)==8
    for _ in range(20000):
        if sum(t[0]=='transfer' for t in tasks)==32: break
        seq=r.choice(motifs)+r.choice(motifs)
        if r.random()<.5: seq+= (r.randrange(8),)
        add(seq,'transfer')
    for _ in range(20000):
        if sum(t[0]=='novel' for t in tasks)==16: break
        seq=tuple(r.randrange(8) for _ in range(r.choice([4,5,6])))
        if any(tuple(seq[i:i+len(m)])==m for m in motifs for i in range(len(seq)-len(m)+1)):continue
        add(seq,'novel')
    assert collections.Counter(t[0] for t in tasks)=={'acquisition':8,'transfer':32,'novel':16}
    for _,seq,*_ in tasks[:8]:add(seq,'retention',True)
    return tasks

class Agent:
    def __init__(self,ops,mode,seed,budget):
        self.ops=ops; self.mode=mode;self.budget=budget
        self.episodes=collections.OrderedDict();self.stats=collections.Counter()
        self.macro_cache={};self.preparation=0
        self.random=random.Random(seed)
        if mode=='placebo':
            for _ in range(16):
                seq=tuple(self.random.randrange(8) for _ in range(self.random.choice([2,3])))
                self.macro_cache[seq]=program_map(seq,ops)
                self.preparation+=len(seq)
    def actions(self):
        primitive=[((i,),op) for i,op in enumerate(self.ops)]
        if self.mode in ('library','hybrid'):
            return [(s,self.macro_cache[s]) for s in sorted(self.stats,key=lambda s:(-self.stats[s]*(len(s)-1),-len(s),s))[:16]]+primitive
        if self.mode=='placebo':return list(self.macro_cache.items())+primitive
        return primitive
    def solve(self,obs,verify):
        # Only input-output pairs are exposed to the learner.
        n=len(self.ops[0]); start=bytes(range(n)); count=0; rejected=0
        prep=self.preparation;self.preparation=0
        def matches(t, pairs): return all(t[x]==y for x,y in pairs)
        def check(t):
            nonlocal rejected
            if not matches(t,obs): return False
            if matches(t,verify): return True
            rejected+=1;return False
        for seq,t in list(self.episodes.items())[::-1]:
            if count>=self.budget: return None,None,count,rejected,prep
            count+=1
            if check(t):return seq,t,count,rejected,prep
        def candidates(actions):
            actions=[(seq,pad(t)) for seq,t in actions]
            q=collections.deque([((),start)]);seen={start}
            while q:
                seq,t=q.popleft()
                for code,table in actions:
                    nxt=t.translate(table)
                    if nxt in seen:
                        yield None,None
                        continue
                    seen.add(nxt);new=seq+code
                    q.append((new,nxt))
                    yield new,nxt
        if self.mode=='hybrid':
            # Fixed portfolio: reserve 1/4 of search for primitives,
            # then alternate primitive and learned-language search.
            cold=candidates([((i,),op) for i,op in enumerate(self.ops)])
            learned=candidates(self.actions())
            while count<self.budget:
                arm=cold if count<self.budget//4 or count%2==0 else learned
                new,nxt=next(arm,(None,None));count+=1
                if nxt is not None and check(nxt):return new,nxt,count,rejected,prep
        else:
            for new,nxt in candidates(self.actions()):
                if count>=self.budget:break
                count+=1
                if nxt is not None and check(nxt):return new,nxt,count,rejected,prep
        return None,None,count,rejected,prep
    def learn(self,seq,t):
        if seq is None or self.mode=='cold':return 0
        self.episodes[seq]=t;self.episodes.move_to_end(seq)
        cap=64 if self.mode=='replay' else 48
        while len(self.episodes)>cap:self.episodes.popitem(last=False)
        work=0
        if self.mode in ('library','hybrid'):
            # Score fragments only from programs passing both observed and verification probes.
            # Bounded proposal inventory; count construction work explicitly.
            for length in (2,3,4):
                for i in range(len(seq)-length+1):
                    s=seq[i:i+length];self.stats[s]+=1
            for s in sorted(self.stats,key=lambda s:(-self.stats[s]*(len(s)-1),-len(s),s))[128:]:
                del self.stats[s]
            active=set(sorted(self.stats,key=lambda s:(-self.stats[s]*(len(s)-1),-len(s),s))[:16])
            for s in list(self.macro_cache):
                if s not in active:del self.macro_cache[s]
            for s in active:
                if s not in self.macro_cache:
                    self.macro_cache[s]=program_map(s,self.ops);work+=len(s)
        return work

def run(out,seeds,budgets,seed_offset):
    rows=[]; t0=time.perf_counter()
    for domain,ops in domains().items():
        for seed in range(seeds):
            tasks=make_tasks(ops,seed_offset+seed)
            for budget in budgets:
                for mode in ('cold','replay','placebo','library','hybrid'):
                    a=Agent(ops,mode,20000+seed,budget)
                    for i,(phase,targetseq,target,ob,va) in enumerate(tasks):
                        start=time.perf_counter()
                        seq,pred,work,reject,prep=a.solve(tuple((x,target[x]) for x in ob),tuple((x,target[x]) for x in va))
                        # Result evaluation uses all withheld states; no grading feedback passed to agent.
                        held=[x for x in range(len(target)) if x not in ob+va]
                        correct=pred is not None and all(pred[x]==target[x] for x in held)
                        extra=a.learn(seq,pred)
                        rows.append(dict(domain=domain,seed=seed_offset+seed,budget=budget,mode=mode,task=i,phase=phase,correct=int(correct),answered=int(pred is not None),wrong=int(pred is not None and not correct),candidate_checks=work,macro_build_ops=extra+prep,seconds=time.perf_counter()-start,stored_episodes=len(a.episodes),active_macros=len(a.macro_cache),proposal_counts=len(a.stats),true_length=len(targetseq),program_length=len(seq) if seq else 0))
            print(domain,seed,'done',flush=True)
    out.mkdir(exist_ok=True,parents=True)
    with (out/'results.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0]);writer.writeheader();writer.writerows(rows)
    summary=[]
    for budget,phase,mode in itertools.product(budgets,('acquisition','transfer','novel','retention'),('cold','replay','placebo','library','hybrid')):
        s=[r for r in rows if r['budget']==budget and r['phase']==phase and r['mode']==mode]
        ok=sum(r['correct'] for r in s)
        work=sum(r['candidate_checks']+r['macro_build_ops'] for r in s)
        sec=sum(r['seconds'] for r in s)
        per_seed=[]
        for domain in domains():
            for seed in range(seeds):
                a=[r for r in s if r['domain']==domain and r['seed']==seed_offset+seed]
                per_seed.append(sum(r['correct'] for r in a)/len(a))
        summary.append(dict(budget=budget,phase=phase,mode=mode,n=len(s),accuracy=round(ok/len(s),5),wrong=sum(r['wrong'] for r in s),abstained=sum(1-r['answered'] for r in s),mean_work=round(work/len(s),1),work_per_correct=round(work/ok,1) if ok else None,seconds=round(sec,4),max_episodes=max(r['stored_episodes'] for r in s),max_macros=max(r['active_macros'] for r in s),mean_seed_accuracy=round(statistics.mean(per_seed),5)))
    data=dict(seed_offset=seed_offset,seeds_per_domain=seeds,unique_tasks=3*seeds*56,retention_repeats=3*seeds*8,total_attempts=len(rows),wall_seconds=time.perf_counter()-t0,summary=summary)
    (out/'summary.json').write_text(json.dumps(data,indent=2))
    print(json.dumps(data,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--seeds',type=int,default=10);p.add_argument('--budgets',type=int,nargs='+',default=[500,2000]);p.add_argument('--out',type=Path,default=Path('results'));p.add_argument('--seed-offset',type=int,default=3000)
    a=p.parse_args();run(a.out,a.seeds,a.budgets,a.seed_offset)
