"""D. Replica, distribucion sin ventaja, rama oculta y rival Rivest-Schapire. Uso: d_ciega.py CARPETA_H108 bloque desde hasta salida"""
import sys,os,json,random,time
H,bloque,lo,hi,sal=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
sys.path.insert(0,H)
import blind,autonomous,composition
from lstar import DFA,compare,lstar as LS
from grow import instantiate
from memory_lab import oracle,world
from indexed import infer,emit
syn0=composition.synthesize
def rs(A,teacher):
    """Arbol de discriminacion (Kearns-Vazirani) con reparto binario del contraejemplo (Rivest-Schapire)."""
    mem=teacher.member
    # nodo: ['h',estado] u ['n',sufijo,hijo_falso,hijo_verdadero]
    acc=[()];tree=['h',0];leaf={0:tree}
    def sift(w):
        n=tree
        while n[0]=='n':n=n[3 if mem(w+n[1]) else 2]
        if len(n)>1 and n[1] is None:
            n[1]=len(acc);acc.append(w);leaf[n[1]]=n
        return n[1]
    trans={}
    def hyp():
        i=0
        while i<len(acc):
            for a in range(A):
                if (i,a) not in trans or trans[i,a][1]:trans[i,a]=(sift(acc[i]+(a,)),False)
            i+=1
        return DFA([[trans[i,a][0] for a in range(A)] for i in range(len(acc))],[mem(w) for w in acc])
    d=hyp()
    while True:
        w=teacher.equivalent(d)
        if w is None:return d
        while d.run(w)!=mem(w):
            goal=mem(w);l,h=0,len(w)
            f=lambda i:mem(acc[d.state(w[:i])]+w[i:])==goal
            # f(0) cierto, f(len) falso
            while h-l>1:
                m=(l+h)//2
                if f(m):l=m
                else:h=m
            q=d.state(w[:h]);suf=w[h:];new=acc[d.state(w[:l])]+(w[l],)
            node=leaf[q];k=len(acc);acc.append(new)
            a,b=['h',q],['h',k]
            nv=mem(new+suf);node[:]=['n',suf,a,b] if nv else ['n',suf,b,a]
            leaf[q]=a;leaf[k]=b
            for t,(s,_) in list(trans.items()):
                if s==q:trans[t]=(s,True)
            d=hyp()
def natural(A,kind,r):
    while True:
        n=r.randint(3,10);t=[[r.randrange(n) for _ in A] for _ in range(n)];ac=[bool(r.getrandbits(1)) for _ in range(n)]
        d=DFA([[z+1 for z in t[0]]]+[[z+1 for z in f] for f in t],[False]+ac)
        if len({d.accept[s] for s in d.access() if s})==2:return d
label0=blind.label
def ruta(modo):
    composition.lstar=LS if modo=='orig' else rs
    if modo=='rs+':
        rr=random.Random(77);ex=[tuple(rr.randrange(4) for _ in range(rr.randint(4,24))) for _ in range(300)]
        autonomous.synthesize=lambda d,o,A,checks=():syn0(d,o,A,checks=list(checks)+ex)
    else:autonomous.synthesize=syn0
rows=[]
for i in range(lo,hi):
    if bloque in('D1','D2'):
        blind.label=label0 if bloque=='D1' else natural
        n=1+i%3;seed={'D1':910100000,'D2':910200000}[bloque]+i
        ask,judge,demos,tests,A=blind.make(seed,n)
        for modo in ('orig','rs','rs+'):
            ruta(modo);s=[0,0]
            def q(p):s[0]+=1;s[1]+=len(p);return ask(p)
            r=autonomous.invent(demos,q,A,True)
            ok=0
            if r['code']:
                fn=instantiate(r['code']);ok=sum(fn(p)==ask(p) for p in tests)
            rows.append(dict(i=i,n=n,modo=modo,est=r['strategy'],cert=bool(r['code'] and judge(r)),ok=ok,q=r['queries'],pasos=s[1]))
    elif bloque=='D3':
        r=random.Random(910300000+i);g=world(910300000+i);A='abcd';c=label0(A,'new',r)
        al=r.sample(list('ABCDEFGHIJKLMNPQRST'),len(g)+1);g=dict(zip(al,g.values()));op=al[-1]
        g[op]=('remove',r.randint(1,3));ext=dict(g,**{'0':('add',r.randint(1,3))})
        ask=lambda p:oracle(ext,[('0' if a==op and all(v in A for v in x) and c.run(tuple(A.index(v) for v in x)) else a,x) for a,x in p])
        W=lambda n,a,b,l,h:[tuple((r.choice(al),''.join(r.choices(A,k=r.randint(l,h)))) for _ in range(r.randint(a,b))) for _ in range(n)]
        demos=W(32,8,16,1,1);tests=W(50,40,65,6,40);ruta('orig')
        t=autonomous.invent(demos,ask,A,True);ok=0
        if t['code']:fn=instantiate(t['code']);ok=sum(fn(p)==ask(p) for p in tests)
        rows.append(dict(i=i,est=t['strategy'],ok=ok,q=t['queries'],n_ctrl=len(t['model']['machines']) if t['strategy']=='controller' else 0,hist=[h['attempt']+':'+str(h.get('fail',h.get('matched'))) for h in t['history']]))
    elif bloque=='D5':
        n=i%4;seed=1205000+5*(i//4)+n
        ask,judge,demos,tests,A=blind.make(seed,n);al=sorted({a for p in demos for a,x in p})
        m,_=infer(al,ask);fn=instantiate(emit(m));Y=[ask(p) for p in tests]
        rows.append(dict(n=n,vacio=sum(y=='' for y in Y),ultimo=sum(y==p[-1][1] for p,y in zip(tests,Y)),
            ultima_carga=sum(y==next((x for a,x in reversed(p) if a==m['load']),'') for p,y in zip(tests,Y)),sin_ctrl=sum(fn(p)==y for p,y in zip(tests,Y))))
json.dump(rows,open(sal,'w'))
