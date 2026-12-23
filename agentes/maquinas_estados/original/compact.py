"""Generate distinguishing experiments from the current hypothesis, induced
residuals and a ceiling. No gold program, equivalence teacher or task type."""
from itertools import product,combinations
from functools import lru_cache
from engine import Stop,Session,execute
from inquire import access
from copy import deepcopy

class PrefixSession(Session):
    def __init__(self,n,query,budget,use=True):
        super().__init__(n,query,budget)
        self.cover={}
        self.use=use
        self.direct={}
    def ask(self,w):
        w=tuple(w)
        if w in self.cache:
            return self.cache[w]
        if self.use and w in self.cover:
            y=self.direct[self.cover[w]]
            self.cache[w]=tuple(v for v in y if v<len(w))
        else:
            if len(self.direct)>=self.budget:
                raise Stop('budget')
            self.direct[w]=self.cache[w]=tuple(self.query(w))
            for k in range(1,len(w)):
                self.cover.setdefault(w[:k],w)
        return self.cache[w]

def endpoints(row):
    gap=0
    for ch in row:
        if ch=='x':
            gap+=1
        else:
            yield gap,ord(ch)-65

def output(model,w,q=0):
    # Same interpreter but with the root chosen for testing a residual.
    if q==0:
        return execute(model,w,range(len(w)))
    return emit_from(model,w,q)

def emit_from(p,w,q):
    y=[]
    def visit(i,b):
        if i<len(w):
            for token in p[b][w[i]]:
                if token=='x':
                    y.append(i)
                else:
                    visit(i+1,ord(token)-65)
    visit(0,q)
    return tuple(y)

def refine(s,p,reps,w):
    # Find the first false state identification along a failed path.
    q=0
    while len(w)>1:
        a,t=w[0],w[1:]
        for gap,r in endpoints(p[q][a]):
            child=reps[q]+((a,gap),)
            y=s.observe(child,t)
            if y!=output(p,t,r):
                z=s.observe(reps[r],t)
                if z!=y:
                    return next(t[:k] for k in range(1,len(t)+1) if tuple(v for v in y if v<k)!=tuple(v for v in z if v<k))
                q=r
                w=t
                break
        else:
            raise Stop('no consistent child')
    raise Stop('bad local rule')

def suite(p,extra,mode='new'):
    """Synthesize experiments distinguishing each pair, in model space.
    Reuse a single test for many pairs where possible. No minimum asserted."""
    n=len(p[0]); m=len(p)
    if mode=='all':
        words=list(dict.fromkeys([(a,0) for a in range(n)]+extra))
        return [words for q in p]
    if m==1:
        return [[(0,)]]
    pairs=list(combinations(range(m),2))
    universe=(1<<len(pairs))-1
    bank={}
    for length in range(1,5):
        seq=list(product(range(n),repeat=length))
        if length==4:
            seq.extend(w for w in extra if len(w)>4)
        for w in seq:
            y=[output(p,w,q) for q in range(m)]
            mask=sum(1<<j for j,(a,b) in enumerate(pairs) if y[a]!=y[b])
            if mask:
                score=(len(w),sum(map(len,y)),w)
                if mask not in bank or bank[mask]>score:
                    bank[mask]=score
        if universe in bank:
            return [[bank[universe][-1]] for _ in range(m)]
    ids=[set() for _ in p]
    todo=universe
    while todo:
        mask=min(bank,key=lambda b:(-(b&todo).bit_count(),bank[b]))
        if not (mask&todo):
            raise Stop('model not yet separated')
        for j,(a,b) in enumerate(pairs):
            if (todo&mask)>>j&1:
                for q in (a,b):
                    ids[q].add(bank[mask][-1])
        todo&=~mask
    return [sorted(v) for v in ids]

def agenda(p,reps,edges,ids,extra_depth):
    """Deduplicate by tag word. One measurement sees all same-tag paths."""
    words=set()
    n=len(p[0])
    def need(u,q,interior):
        words.update(u+tuple(e) for e in ids[q])
        if interior:
            for a,row in enumerate(p[q]):
                if not any(t!='x' for t in row):
                    words.add(u+(a,0))
    def tags(path):
        return tuple(a for a,k in path)
    for q,r in enumerate(reps):
        need(tags(r),q,True)
    transitions=[[(a,b) for a,row in enumerate(state) for b in sorted({b for k,b in endpoints(row)})] for state in p]
    level={(tags(c),reps.index(r)) for c,r in edges}
    for depth in range(extra_depth+1):
        for u,q in level:
            need(u,q,depth<extra_depth)
        if depth<extra_depth:
            level={(u+(a,),b) for u,q in level for a,b in transitions[q]}
            if len(level)>120000:
                raise Stop('agenda budget')
    return words

def maximal(words):
    # In lexical order every nonmaximal word is immediately before an extension.
    ordered=sorted(words)
    return [w for i,w in enumerate(ordered) if i+1==len(ordered) or not ordered[i+1][:len(w)]==w]


def excursions(n,bound):
    """Cover overlapping tag blocks on a single predicted linear walk. This
    challenges a conjecture only. No completeness follows from substring cover."""
    k=max(1,min(bound-1,6))
    if n**k>1024:
        return
    a=[0]*(n*k+1)
    cyclic=[]
    def visit(t,p):
        if t>k:
            if k%p==0:
                cyclic.extend(a[1:p+1])
        else:
            a[t]=a[t-p]
            visit(t+1,p)
            for x in range(a[t-p]+1,n):
                a[t]=x
                visit(t+1,t)
    visit(1,1)
    long=cyclic+cyclic[:k]
    for i in range(0,len(cyclic),12):
        yield tuple(long[i:i+12+k])

def optimize(g,n,query,bound=7,budget=60000,prefix=True,mode='new',guesses=False,walk=False):
    """bound only sets the depth of the final proof. The constructor never
    receives the hidden size and starts from one reachable residual."""
    s=PrefixSession(n,query,budget,prefix)
    active=deepcopy(g)
    log=[]
    p=None
    ids=[]
    try:
        for i in range(26):
            p=s.synth(active)
            m=len(p)
            if m>bound:
                raise Stop('ceiling contradicted')
            reps,edges=access(p)
            # Check all experiments already paid for, before spending any more.
            failure=next((w for w,y in s.direct.items() if output(p,w)!=y),None)
            if failure is None and walk and m==1 and bound>2 and all(sum(x!='x' for x in raw)==1 for raw in p[0]):
                # Abort this optional route if an output expansion exceeds the
                # query interface. Use only lengths with bounded accepted output.
                for word in excursions(n,bound):
                    if s.ask(word)!=output(p,word):
                        failure=word
                        break
            if failure is None:
                ids=suite(p,[tuple(w) for w in active['probes']],mode)
                depth=bound-m
                # A shallow pass is an experiment for change, never a proof.
                # If used it is charged. The second pass is the complete closure.
                for d in ([min(2,depth),depth] if guesses and depth>2 else [depth]):
                    words=agenda(p,reps,edges,ids,d)
                    plan=maximal(words) if prefix else sorted(words)
                    for w in plan:
                        if s.ask(w)!=output(p,w):
                            failure=w
                            break
                    if failure:
                        break
            if failure is None:
                break
            suffix=refine(s,p,reps,failure)
            if list(suffix) in active['probes']:
                raise Stop('no new experiment')
            active['probes'].append(list(suffix))
            log.append(dict(m=m,own_input=failure,insert=suffix,queries=len(s.direct)))
        else:
            raise Stop('revision limit')
        status='ready'
    except Stop as e:
        status=str(e)
    return dict(model=p,status=status,ids=ids,trace=log,states=len(p or []),
                probes=active['probes'],queries=len(s.direct),inputs=sum(map(len,s.direct)),
                outputs=sum(map(len,s.direct.values()))),s.direct
