"""B. De Bruijn + biseccion frente a reglas raras (H101 rare)."""
import sys,os,json,random,statistics as st
os.chdir(sys.argv[1]);sys.path.insert(0,'.')
from experiment import *
def debruijn(n):
    a=[0]*(2*n);seq=[]
    def db(t,p):
        if t>n:
            if n%p==0:seq.extend(a[1:p+1])
        else:
            a[t]=a[t-p];db(t+1,p)
            for j in range(a[t-p]+1,2):a[t]=j;db(t+1,t)
    db(1,1);s=''.join(map(str,seq));return s+s[:n-1]
DB=debruijn(16);assert len(set(DB[i:i+16] for i in range(65536)))==65536
def rare(seed,k=None):
    rng=random.Random(seed);k=k or 8+seed%9;pattern=''.join(rng.choices('01',k=k));t=[]
    for i in range(k):
        row={}
        for a in '01':
            w=pattern[:i]+a;j=max(z for z in range(k) if w.endswith(pattern[:z]))
            row[a]=(j,a+a if w==pattern else a)
        t.append(row)
    return t,k,rng
def shrink(model,ask,x):
    # prefijo fallido mas corto (monotono: si F(p) difiere del modelo, toda extension difiere) 
    lo,hi=0,len(x)
    while hi-lo>1:
        m=(lo+hi)//2
        if run(model,x[:m])!=ask(x[:m]):hi=m
        else:lo=m
    x=x[:hi]
    # recorte del comienzo a potencias de dos y luego de uno en uno, solo si sigue fallando
    n=1
    while n<len(x):
        if run(model,x[-n:])!=ask(x[-n:]):return x[-n:]
        n=n+1 if n<20 else n*2
    return x
def go(seed,usedb):
    t,k,rng=rare(seed);memo={}
    def ask(x):
        if x not in memo:memo[x]=run(t,x)
        return memo[x]
    audit=list(words('01',4))+tests(rng,'01',48,5,20)
    m,obs,h,d=learn('01',ask,audit);vueltas=0
    ciega=proof(m,t)[0] is None
    if usedb:
        while run(m,DB)!=ask(DB):
            w=shrink(m,ask,DB);assert run(m,w)!=ask(w)
            audit.append(w);m,obs,h,d=learn('01',ask,audit);vueltas+=1
    return dict(seed=seed,k=k,ciega=ciega,exacta=proof(m,t)[0] is None,preguntas=len(memo),bits=sum(map(len,memo)),vueltas=vueltas)
out={}
for nom,base in (('publicadas',1040000),('nuevas',910020000)):
    r0=[go(base+i,False) for i in range(200)];r1=[go(base+i,True) for i in range(200)]
    out[nom]={c:dict(exactas=sum(x['exacta'] for x in r),preguntas=round(st.mean(x['preguntas'] for x in r),1),bits=round(st.mean(x['bits'] for x in r)),vueltas=max(x['vueltas'] for x in r)) for c,r in (('original',r0),('debruijn',r1))}
    # mismo numero de bits gastado en palabras al azar de 5-20: probabilidad de contener el patron
json.dump(out,open(sys.argv[2],'w'),indent=1);print(out)
