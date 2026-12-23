"""No verifier, world identifiers, reference programs or counterexamples here.
Queries accept an arbitrary chosen input and return an output. A declared
upper bound on the number of hidden states is used ONLY to bound exploration.
"""
from itertools import product,combinations
from engine import Session,Stop,summarize,decode
from copy import deepcopy

def access(p):
    reps=[()]
    edges=[]
    for i,c in enumerate(reps):
        for a,row in enumerate(p[i]):
            k=0
            for y in row:
                if y=='x':
                    k+=1
                else:
                    to=ord(y)-65
                    child=c+((a,k),)
                    if to==len(reps):
                        reps.append(child)
                    else:
                        edges.append((child,reps[to]))
    if len(reps)!=len(p):
        raise Stop('unreachable')
    return reps,edges

def basis(s,reps,E,extra):
    """Minimum subset of added observables separating representatives.
    Fixed root tests are retained. The universe consists of unresolved pairs."""
    pending=[(c,d) for c,d in combinations(reps,2)
             if all(s.observe(c,w)==s.observe(d,w) for w in E)]
    if not pending:
        return []
    choices=[]
    for w in extra:
        mask=sum(1<<j for j,(c,d) in enumerate(pending) if s.observe(c,w)!=s.observe(d,w))
        if mask:
            choices.append((w,mask))
    options={0:[]}
    for w,mask in choices:
        for old,selected in list(options.items()):
            v=old|mask
            if v not in options or len(selected)+1<len(options[v]):
                options[v]=selected+[w]
    wanted=(1<<len(pending))-1
    if wanted not in options:
        raise Stop('indistinguishable representatives')
    return options[wanted]

def find_difference(s,reps,edges,bound,E):
    """Generate an experiment by trying to refute one tentative state merge."""
    for depth in range(bound-len(reps)+1):
        for prefix in product(range(s.n),repeat=depth):
            for e in E:
                w=prefix+e
                for c,d in edges:
                    left=s.observe(c,w)
                    right=s.observe(d,w)
                    if left!=right:
                        return dict(left=c,right=d,probe=w,depth=depth,
                            left_head=left[:16],right_head=right[:16],
                            left_size=len(left),right_size=len(right))
    return None

def learn(g,n,query,bound=7,budget=60000,trim=True):
    """An autonomous episode. All counterexamples arise from s.ask."""
    s=Session(n,query,budget)
    active=deepcopy(g)
    active['probes']=[w for w in active['probes'] if max(w)<n]
    trace=[]
    mandatory=[(a,0) for a in range(n)]
    p=None
    why='bound'
    try:
        for step in range(bound+1):
            p=s.synth(active)
            if len(p)>bound:
                raise Stop('violated bound')
            reps,edges=access(p)
            extra=[tuple(w) for w in active['probes']]
            if trim:
                extra=basis(s,reps,mandatory,extra)
            hit=find_difference(s,reps,edges,bound,mandatory+extra)
            if hit is None:
                # The certificate also needs each representative signature.
                # A context may have only its spanning-tree incoming edge.
                for c in reps:
                    for w in mandatory+extra:
                        s.observe(c,w)
                return dict(model=p,status='closed',probes=extra,trace=trace,
                    edits=step,states=len(p),bound=bound,**summarize(s)),s.cache
            hit['states']=len(p)
            hit['queries']=len(s.cache)
            trace.append(hit)
            w=list(hit['probe'])
            if w in active['probes']:
                raise Stop('no progress')
            active['probes'].append(w)
    except Stop as e:
        why=str(e)
    return dict(model=p,status='abstain',reason=why,trace=trace,edits=len(trace),
                states=len(p or []),bound=bound,**summarize(s)),s.cache
