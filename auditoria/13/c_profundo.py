"""C. H115 reparado: buscar ramas ocultas mirando a profundidades al azar, no solo la celda 0.
Uso: c_profundo.py CARPETA_H108 bloque(0|D1|D3) semilla0 cuantos SALIDA [K] [checks]"""
import sys,json,random,itertools
sys.path.insert(0,sys.argv[1])
import blind,autonomous
from induction import Reject,source
from active_views import learn_active
from grow import instantiate
from indexed import infer,emit,fit,origin,DATA,BLANK
from composition import guarded,make_cases
from sequence_memory import solve
from lstar import DFA,compare,lstar
from memory_lab import oracle,world,certify
from evaluate_composition import truth_dfa
def sintetiza(demos,ask,A,K,CH,rr):
    ops=sorted({a for p in demos for a,_ in p})
    m,_=infer(ops,ask,width=32);R0=dict(m['rules'])
    marks=[chr(0x700+i) for i in range(117)]
    tape=tuple((m['load'],x) for x in reversed(marks));slot={x:j for j,x in enumerate(marks)}
    pal=lambda w:''.join(A[z] for z in w)
    def lee(op,w,j):
        x=pal(w);y=ask(tape+((op,x),)+((m['read'],'_'),)*j)
        if y==x:return DATA
        if not y:return BLANK
        if y not in slot:raise Reject('non-routing')
        return slot[y]
    azar=lambda a,b:tuple(rr.choices(range(len(A)),k=rr.randint(a,b)))
    upd={}
    for op in ops:
        no=R0[op];ley=None
        def criba():
            for t in range(K):
                w=azar(1,3) if t%3==0 else azar(4,24);j=0 if t%3==1 else rr.randint(0,12)
                if lee(op,w,j)!=origin(no,j):return w
        w=criba()
        if w is None:continue
        yes=fit([lee(op,w,j) for j in range(32)])
        cab=next((j for j in range(32) if origin(yes,j)!=origin(no,j)),None)
        if cab is None:raise Reject('rama sin ley')
        t,f=origin(yes,cab),origin(no,cab)
        class T:
            def member(s,seq):
                if not seq:return False
                z=lee(op,seq,cab)
                if z not in(t,f):raise Reject('mas de dos respuestas')
                return z==t
            def equivalent(s,d):
                ex=[azar(4,24) for _ in range(CH)]
                return next((v for v in itertools.chain(make_cases(A,3),ex) if d.run(v)!=s.member(v)),None)
        c=lstar(len(A),T());upd[op]=dict(transitions=c.f,accept=c.accept,yes=yes,no=no)
    # vigilancia final: programas nuevos con todo mezclado, leidos a profundidad al azar
    extras=[tape+((op,pal(azar(1,15))),)+tuple((m['read'],pal(azar(1,3))) for _ in range(rr.randint(0,12))) for op in ops for _ in range(6)]
    return m,upd,guarded(m,upd,A),extras
def inventa(demos,oraculo,A,K=48,CH=128,cap=12000):
    cache={}
    def ask(p):
        p=tuple(p)
        if p not in cache:
            if len(cache)>=cap:raise Reject('budget exhausted')
            cache[p]=oraculo(p)
        return cache[p]
    rr=random.Random(38491)
    def prueba(e,mod,code,extra=()):
        fn=instantiate(code)
        return dict(strategy=e,model=mod,code=code) if all(fn(p)==ask(p) for p in list(demos)+list(extra)) else None
    r=None
    try:
        m,_=learn_active(demos,ask);r=prueba('fold',m,source(m))
    except Reject:pass
    if r is None:
        ex=[]
        try:
            m,upd,code,ex=sintetiza(demos,ask,A,K,CH,rr)
            r=prueba('controller' if upd else 'indexed',dict(core=m,machines=upd) if upd else m,code,ex)
        except Reject:pass
        if r is None:
            try:code,reg=solve(demos,ask);r=prueba('sequence',reg,code,ex)
            except Reject:pass
    r=r or dict(strategy='abstain',model=None,code=None);r['queries']=len(cache);return r
def mundo3(seed):
    """El D3 de cz_h101_h115/d_ciega.py: la rama nunca toca la primera celda."""
    r=random.Random(seed);g=world(seed);A='abcd';c=blind.label(A,'new',r)
    al=r.sample(list('ABCDEFGHIJKLMNPQRST'),len(g)+1);g=dict(zip(al,g.values()));op=al[-1]
    g[op]=('remove',r.randint(1,3));si=('add',r.randint(1,3));ext=dict(g,**{'0':si})
    ask=lambda p:oracle(ext,[('0' if a==op and all(v in A for v in x) and c.run(tuple(A.index(v) for v in x)) else a,x) for a,x in p])
    W=lambda n,a,b,l,h:[tuple((r.choice(al),''.join(r.choices(A,k=r.randint(l,h)))) for _ in range(r.randint(a,b))) for _ in range(n)]
    demos=W(32,8,16,1,1);tests=W(50,40,65,6,40)
    def juez(t):
        if t['strategy']!='controller' or set(t['model']['machines'])!={op}:return False
        q=t['model']['machines'][op];d=DFA(q['transitions'],q['accept']);reg=dict(t['model']['core']['rules'])
        for lado in(True,False):
            y,n=(q['yes'],q['no']) if lado else (q['no'],q['yes'])
            if compare(truth_dfa(c,lado),d)[0] is None and certify(g,dict(rules=dict(reg,**{op:n}))) is None and certify(dict(g,**{op:si}),dict(rules=dict(reg,**{op:y}))) is None:return True
        return False
    return ask,juez,demos,tests,A
if __name__=='__main__':
    bl,s0,n,sal=sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),sys.argv[5];K=int(sys.argv[6]) if len(sys.argv)>6 else 48;CH=int(sys.argv[7]) if len(sys.argv)>7 else 128
    filas=[]
    for i in range(n):
        s=s0+i;ask,juez,demos,tests,A=mundo3(s) if bl=='D3' else blind.make(s,0 if bl=='0' else 1+i%3)
        f=dict(seed=s)
        for modo in('original','profundo'):
            c=[0,0]
            def q(p):c[0]+=1;c[1]+=len(p);return ask(p)
            r=autonomous.invent(demos,q,A,True) if modo=='original' else inventa(demos,q,A,K,CH)
            ok=0
            if r['code']:fn=instantiate(r['code']);ok=sum(fn(p)==ask(p) for p in tests)
            f[modo]=dict(est=r['strategy'],entrega=bool(r['code']),cert=bool(r['code'] and juez(r)),ok=ok,preg=c[0],pasos=c[1])
        filas.append(f)
    json.dump(filas,open(sal,'w'))
    for modo in('original','profundo'):
        z=[f[modo] for f in filas];print(bl,s0,modo,dict(n=len(z),entrega=sum(x['entrega'] for x in z),cert=sum(x['cert'] for x in z),falsos=sum(x['entrega'] and not x['cert'] for x in z),ok=sum(x['ok'] for x in z),preg=round(sum(x['preg'] for x in z)/len(z),1),pasos=round(sum(x['pasos'] for x in z)/len(z))),flush=True)
