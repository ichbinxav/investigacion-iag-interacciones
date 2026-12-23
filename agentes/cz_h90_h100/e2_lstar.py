"""E2: H99 sin docente omnisciente, y rivales. python e2.py RUTA_H91 SALIDA MUNDOS familia"""
import sys,json,random,itertools
sys.path.insert(0,sys.argv[1])
from automata import DFA,compare,Teacher,lstar,graph
from collections import deque
BASE=7400000
def minimal(d):
    acc=d.access();S=list(acc);cl={s:int(d.accept[s]) for s in S}
    while True:
        sig={s:(cl[s],)+tuple(cl[x] for x in d.f[s]) for s in S};ids={}
        for s in S:ids.setdefault(sig[s],len(ids))
        new={s:ids[sig[s]] for s in S}
        if len(ids)==len(set(cl.values())):break
        cl=new
    rep={}
    for s in S:rep.setdefault(cl[s],s)
    order=list(rep);pos={c:i for i,c in enumerate(order)}
    return DFA([[pos[cl[x]] for x in d.f[rep[c]]] for c in order],[d.accept[rep[c]] for c in order])
def wset(d):
    """palabras que distinguen todo par de estados (d minima)"""
    n=len(d.f);word={}
    for i in range(n):
        for j in range(i):
            if d.accept[i]!=d.accept[j]:word[i,j]=()
    ch=True
    while ch:
        ch=False;add={}
        for i in range(n):
            for j in range(i):
                if (i,j) in word:continue
                for a in range(d.A):
                    u,v=d.f[i][a],d.f[j][a];k=(max(u,v),min(u,v))
                    if k in word:add[i,j]=(a,)+word[k];break
        if add:word.update(add);ch=True
    return sorted(set(word.values()),key=lambda w:(len(w),w)) or [()]
def words(A,k):return [w for n in range(k+1) for w in itertools.product(range(A),repeat=n)]
class Tester(Teacher):
    def __init__(s,target,oracle,rng):super().__init__(target);s.o=oracle;s.rng=rng;s.test=0
    def tests(s,h):
        kind,k=s.o;r=s.rng
        if kind=='R':
            for _ in range(k):yield tuple(r.randrange(h.A) for _ in range(r.randrange(21)))
            return
        P=list(h.access().values());E=wset(h)
        if kind=='M':
            for _ in range(k):yield r.choice(P)+tuple(r.randrange(h.A) for _ in range(r.randrange(1,9)))+r.choice(E)
            return
        T=dict.fromkeys(P+[p+(a,) for p in P for a in range(h.A)])
        for m in words(h.A,k):
            for t in T:
                for e in E:yield t+m+e
    def equivalent(s,model):
        s.eq+=1
        if s.o[0]=='X':
            w,_,_=compare(s.target,model);return w
        before=len(s.cache);h=minimal(model)
        for w in s.tests(h):
            if s.member(w)!=h.run(w):s.test+=len(s.cache)-before;return w
        s.test+=len(s.cache)-before;return None
def tree(A,t,first=(),model=None):
    """Kearns-Vazirani con descomposicion binaria de Rivest-Schapire."""
    acc=[()];root=['leaf',0]
    def sift(w):
        nd=root
        while nd[0]!='leaf':nd=nd[2][t.member(w+nd[1])]
        return nd
    # raiz: distinguir por aceptacion
    root=['in',(),{True:None,False:None}]
    leaf=['leaf',0];root[2][t.member(())]=leaf
    pend=list(first)
    def sift2(w):
        nd=root
        while nd[0]=='in':
            b=t.member(w+nd[1]);nx=nd[2][b]
            if nx is None:
                acc.append(w);nx=['leaf',len(acc)-1];nd[2][b]=nx
            nd=nx
        return nd[1]
    trans={}
    while True:
        i=0
        while i<len(acc):
            for a in range(A):
                if (i,a) not in trans:trans[i,a]=sift2(acc[i]+(a,))
            i+=1
        h=DFA([[trans[i,a] for a in range(A)] for i in range(len(acc))],[t.member(p) for p in acc])
        w=None
        while pend:
            if t.member(pend[-1])!=h.run(pend[-1]):w=pend[-1];break
            pend.pop()
        if w is None:
            w=t.equivalent(h)
            if w is None:return h
            pend.append(w)
        st=[0]
        for a in w:st.append(h.f[st[-1]][a])
        val=lambda i:t.member(acc[st[i]]+w[i:])
        lo,hi=0,len(w);v0=val(0)
        while hi-lo>1:
            m=(lo+hi)//2
            if val(m)==v0:lo=m
            else:hi=m
        old=st[hi];suf=w[hi:];new=acc[st[lo]]+(w[lo],)
        acc.append(new);k=len(acc)-1
        def rep(nd):
            for b in (True,False):
                c=nd[2][b]
                if c is None:continue
                if c[0]=='leaf':
                    if c[1]==old:
                        bn=t.member(new+suf);nd[2][b]=['in',suf,{bn:['leaf',k],(not bn):['leaf',old]}];return True
                elif rep(c):return True
            return False
        assert rep(root)
        for key in [q for q,v in trans.items() if v==old]:del trans[key]
def relabel(prior,t):
    ac=prior.access();return DFA(prior.f,[t.member(ac[i]) for i in range(len(prior.f))])
def reuse(prior,t,A,learner):
    m=relabel(prior,t);w=t.equivalent(m)
    if w is None:return m,True
    return (lstar(A,t,[w]) if learner=='L' else tree(A,t,[w])),False
def product(a,b):
    ids={(0,0):0};q=[(0,0)];f=[]
    for u,v in q:
        row=[]
        for x in range(a.A):
            z=(a.f[u][x],b.f[v][x])
            if z not in ids:ids[z]=len(ids);q.append(z)
            row.append(ids[z])
        f.append(row)
    return DFA(f,[0]*len(f))
def lock(r,A):
    m=r.randrange(7,11);pat=[r.randrange(A) for _ in range(m)]
    f=[]
    for i in range(m):f.append([i+1 if a==pat[i] else (1 if a==pat[0] else 0) for a in range(A)])
    f.append([m]*A);return f,[0]*m+[1]
ORA=[('X',0),('W',0),('W',1),('W',2),('R',30),('R',100),('R',300),('M',30),('M',100),('M',300)]
MODES=['frio_L','reuso_L','frio_arbol','reuso_arbol','reuso_acum']
def main():
    W=int(sys.argv[3]);kind=sys.argv[4];out=[]
    for i in range(W):
        r=random.Random(BASE+i+{'random':0,'modular':1000,'pattern':2000,'cerradura':3000}[kind]);A=2+i%2;n=r.randrange(4,11)
        tg=[]
        if kind=='cerradura':
            f0,ac=lock(r,A);base=DFA(f0,ac)
            for j in range(6):
                if j<4:
                    k=len(f0);lab=[0]*k;lab[k-1]=1
                    if j:lab[r.randrange(k-3,k-1)]=1
                    tg.append(('related',DFA(f0,lab)))
                else:tg.append(('shifted',DFA(*lock(r,A))))
        else:
            f=graph(r,kind,n,A);base=DFA(f,[r.randrange(2) for _ in range(n)])
            for j in range(6):
                g=f if j<4 else graph(r,'random',n,A)
                tg.append(('related' if j<4 else 'shifted',DFA(g,[r.randrange(2) for _ in range(n)])))
        for o in ORA:
            t0=Tester(base,o,random.Random(i));prior=lstar(A,t0)
            t1=Tester(base,o,random.Random(i));p1=tree(A,t1);acum=p1
            out.append(dict(w=i,kind=kind,o=o[0]+str(o[1]),reg='base',m={'frio_L':[len(t0.cache),t0.test,compare(base,prior)[0] is None,0],'frio_arbol':[len(t1.cache),t1.test,compare(base,p1)[0] is None,0]}))
            for j,(reg,target) in enumerate(tg):
                rec=dict(w=i,kind=kind,o=o[0]+str(o[1]),reg=reg,task=j,n=len(minimal(target).f),m={})
                for mode in MODES:
                    t=Tester(target,o,random.Random(1000*i+j));hit=False
                    if mode=='frio_L':m=lstar(A,t)
                    elif mode=='reuso_L':m,hit=reuse(prior,t,A,'L')
                    elif mode=='frio_arbol':m=tree(A,t)
                    elif mode=='reuso_arbol':m,hit=reuse(p1,t,A,'T')
                    else:
                        m,hit=reuse(acum,t,A,'T')
                        J=product(acum,minimal(m))
                        if len(J.f)<=len(acum.f)+len(m.f)-1:acum=J
                    ok=compare(target,m)[0] is None
                    if o[0]=='X':assert ok
                    if o[0]=='W':assert ok or len(minimal(target).f)>len(minimal(m).f)+o[1]
                    rec['m'][mode]=[len(t.cache),t.test,ok,int(hit),t.eq]
                out.append(rec)
    json.dump(out,open(sys.argv[2],'w'))
main()
