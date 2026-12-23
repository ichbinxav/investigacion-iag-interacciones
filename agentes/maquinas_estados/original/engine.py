"""Pure symbolic generator. Does not import test worlds, checker or discovery.
A context is a sequence of (tag, gap) lenses. The learned generator is a Mealy
program plus a sequence of active probes. Only the closed VM can execute it.
"""
import itertools

class Stop(Exception):
    pass

def execute(model,tags,values,cap=1000000):
    """Emit values in order. Only strict suffixes on the bounded work stack."""
    if len(tags)!=len(values):
        raise Stop('length')
    out=[]
    stack=[(0,0)]
    while stack:
        state,i=stack.pop()
        if state==-1:
            if len(out)>=cap:
                raise Stop('output budget')
            out.append(values[i])
        elif i<len(tags):
            for token in reversed(model[state][tags[i]]):
                stack.append((-1,i) if token=='x' else (ord(token)-65,i+1))
    return tuple(out)

def decode(g,raw):
    """Execute the mutable instruction table. Returns a clause with open links."""
    if not g['emit']:
        raise Stop('no production')
    q=0
    s=[]
    for b in raw:
        if b not in (0,1):
            raise Stop('unknown origin')
        act,q=g['emit'][q][b]
        if act not in ('x','?','-'):
            raise Stop('unknown instruction')
        if act!='-':
            s.append(act)
    row=''.join(s)
    if 'x' not in row or '??' in row:
        raise Stop('cannot parse observations')
    return row

def hand(raw):
    return ''.join('x' if i==0 else '?' for j,i in enumerate(raw) if i==0 or j==0 or raw[j-1]!=i)

def validate(g):
    if set(g)!={'emit','probes'} or len(g['emit'])>8 or len(g['probes'])>256:
        raise Stop('invalid program')
    for row in g['emit']:
        if len(row)!=2:
            raise Stop('branch count')
        for action,t in row:
            if action not in ('x','?','-') or type(t)!=int or not (0<=t<len(g['emit'])):
                raise Stop('invalid edge')
    for w in g['probes']:
        if not (1<=len(w)<=32) or any(type(i)!=int or i<0 for i in w):
            raise Stop('invalid probe')

class Session:
    def __init__(self,n,query,budget=4096):
        self.n=n
        self.query=query
        self.cache={}
        self.budget=budget
        self.work=0
        self.lenses={}
    def ask(self,w):
        w=tuple(w)
        if w not in self.cache:
            if len(self.cache)>=self.budget:
                raise Stop('query budget')
            self.cache[w]=tuple(self.query(w))
        return self.cache[w]
    def observe(self,ctx,w):
        """Project one whole observation down a path of open links."""
        key=(ctx,w)
        if key in self.lenses:
            return self.lenses[key]
        y=self.ask(tuple(a for a,k in ctx)+w)
        for marker,(_,gap) in enumerate(ctx):
            index=0
            part=[]
            for v in y:
                if v==marker:
                    index+=1
                elif index==gap:
                    part.append(v)
                elif index>gap:
                    break
            y=part
        out=tuple(z-len(ctx) for z in y)
        self.lenses[key]=out
        return out
    def synth(self,g,override=None,lazy=True):
        """Explore the residual graph. No state labels, number of states or
        expected targets are passed. Names are assigned by first encounter."""
        validate(g)
        n=self.n
        if not g['emit'] and override is None:
            # One proper subset of the old language. Empty or identity.
            if all(self.ask(w)==tuple(range(len(w))) for w in itertools.product(range(n),repeat=2)):
                return [['xA']*n]
            raise Stop('opaque argument')
        contexts=[]
        shapes={}
        witnesses=[tuple(w) for w in g['probes'] if max(w)<n]
        def component(c,a):
            if a>=n:
                return self.observe(c,witnesses[a-n])
            key=(c,a)
            if key not in shapes:
                raw=self.observe(c,(a,0))
                self.work+=len(raw)
                shapes[key]=override(raw) if override else decode(g,raw)
            return shapes[key]
        def intern(c):
            active=list(range(len(contexts)))
            for a in range(n+len(witnesses)):
                if not active and lazy:
                    break
                x=component(c,a)
                active=[i for i in active if component(contexts[i],a)==x]
            if active:
                return chr(65+active[0])
            if len(contexts)>=26:
                raise Stop('state budget')
            contexts.append(c)
            return chr(64+len(contexts))
        intern(())
        result=[]
        for c in contexts:
            row=[]
            for a in range(n):
                clause=[]
                gap=0
                for ins in component(c,a):
                    if ins=='x':
                        clause.append('x')
                        gap+=1
                    else:
                        clause.append(intern(c+((a,gap),)))
                row.append(''.join(clause))
            result.append(row)
        return result

def summarize(s):
    return dict(queries=len(s.cache),input_items=sum(map(len,s.cache)),output_items=sum(map(len,s.cache.values())),read_ops=s.work)
