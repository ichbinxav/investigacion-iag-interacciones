"""Meta-search. The editable generator g is input and output.
No gold program or independent semantic checker is imported here.
"""
from itertools import product
from engine import Stop, Session, execute, summarize
from copy import deepcopy

def initial():
    return dict(emit=[],probes=[])

def machines(limit=2):
    # Minimum number of control states first. No table of hand-written edits.
    for k in range(1,limit+1):
        pool=list(product(('x','?','-'),range(k)))
        for flat in product(pool,repeat=2*k):
            if k>1 and all(t==0 for _,t in flat[:2]):
                continue
            yield [[list(v) for v in flat[i:i+2]] for i in range(0,len(flat),2)]

def replay(model,w):
    return execute(model,w,range(len(w)),cap=20000)

def trial(s,g,words):
    try:
        p=s.synth(g)
        for w in words:
            if replay(p,w)!=s.ask(w):
                return False,w
        # Older queries from the search cannot be contradicted by the winner.
        for w,y in s.cache.items():
            if replay(p,w)!=y:
                return False,w
        return True,None
    except Stop as e:
        if str(e)=='query budget':
            raise
        return False,None

def checks(s,horizon):
    return [w for k in range(1,horizon+1) for w in product(range(s.n),repeat=k)]

def alter(old,lessons,horizon=3,cap=4096):
    """Retain old lessons and attempt structural edits from the shortest
    disagreeing words. Lexicographic objective: fit all, small, few probes."""
    sessions=[Session(n,q,cap) for n,q in lessons]
    tests=[checks(s,horizon) for s in sessions]
    attempts=0
    history=[]
    def find_error(g):
        nonlocal attempts
        attempts+=1
        for i,(s,words) in enumerate(zip(sessions,tests)):
            valid,w=trial(s,g,words)
            if not valid:
                return i,w
        return None
    def report(g,event):
        return g,dict(event=event,attempts=attempts,history=history,
                      cost=[summarize(s) for s in sessions])
    g=deepcopy(old)
    error=find_error(g)
    if error is None:
        return report(g,'no change')
    # Search for a new residual observable before replacing the program.
    if g['emit']:
        for _ in range(32):
            i,w=error
            if not w:
                break
            options=[list(w[j:]) for j in range(len(w)-1,0,-1)]
            for suffix in options:
                if suffix in g['probes']:
                    continue
                p=deepcopy(g)
                p['probes'].append(suffix)
                e=find_error(p)
                if e is None or e[0]>i or (e[0]==i and e[1] and
                                         (len(e[1]),e[1])>(len(w),w)):
                    history.append(dict(lesson=i,failed=list(w),added=suffix))
                    g,error=p,e
                    break
            else:
                break
            if error is None:
                # Delete redundant tests on the acquisition set, newest first.
                for word in list(reversed(g['probes'])):
                    p=deepcopy(g)
                    p['probes'].remove(word)
                    if find_error(p) is None:
                        g=p
                return report(g,'probe edit')
    for table in machines():
        p=dict(emit=table,probes=deepcopy(old['probes']))
        if find_error(p) is None:
            return report(p,'emitter edit')
    return report(deepcopy(old),'no fitting edit')
