import sys,os,time,json,random,signal,inspect,ast,gc,importlib,pkgutil,types,dis,functools
import sympy
from sympy import Integer,Rational
import sympy.ntheory as N
R=os.path.dirname(sympy.__file__)
ATOM=(int,bool,str,float,type(None),Integer,Rational)
CAP=3000; LIM=0.1
class Tarda(BaseException): pass
ACT=[False]
def al(*a):
    if ACT[0]: ACT[0]=False; raise Tarda()
signal.signal(signal.SIGALRM,al)
def carga():
    pr={}
    d=os.path.join(R,'ntheory','tests')
    for f in sorted(os.listdir(d)):
        if f.startswith('test_') and f.endswith('.py') and f not in('test_ecm.py','test_qs.py','test_hypothesis.py'):
            m=importlib.import_module('sympy.ntheory.tests.'+f[:-3])
            for k,v in vars(m).items():
                if k.startswith('test_') and isinstance(v,types.FunctionType) and v.__module__==m.__name__: pr[f[5:-3]+':'+k]=v
    fs={}
    for _,n,p in pkgutil.iter_modules([os.path.join(R,'ntheory')]):
        if p: continue
        m=importlib.import_module('sympy.ntheory.'+n)
        for k,v in vars(m).items():
            if callable(v) and not isinstance(v,type):
                try: v=inspect.unwrap(v)
                except Exception: continue
                if isinstance(v,types.FunctionType) and v.__code__.co_filename==m.__file__: fs[(m.__name__,v.__name__)]=v
    return pr,fs
PR,FS=carga()
CACHES=[o for o in gc.get_objects() if isinstance(o,functools._lru_cache_wrapper)]
def limpia():
    for c in CACHES: c.cache_clear()
    try: N.generate.sieve._reset()
    except Exception: pass
    random.seed(0)
def corre(t,perfil=None,tope=0.6,vaciar=True):
    if vaciar: limpia()
    ok=True; ACT[0]=True; signal.setitimer(signal.ITIMER_REAL,tope); a=time.perf_counter()
    try:
        if perfil: sys.setprofile(perfil)
        PR[t](); ACT[0]=False
    except BaseException as e: ACT[0]=False; ok=False
    finally: sys.setprofile(None); signal.setitimer(signal.ITIMER_REAL,0)
    return ok,time.perf_counter()-a
def clave(x):
    if type(x) is tuple: return ('t',)+tuple(clave(y) for y in x)
    if isinstance(x,ATOM): return (type(x).__name__,repr(x) if isinstance(x,float) else x)
    raise TypeError
class Deps:
    def __init__(s): s.d=set()
    def __call__(s,fr,ev,arg):
        if ev=='call': s.d.add(fr.f_code)
class Graba:                       # dependencias + entradas y salidas
    def __init__(s,cods,mem): s.d=set(); s.c=cods; s.m=mem; s.p={}; s.uso={}; s.mal=set()
    def __call__(s,fr,ev,arg):
        c=fr.f_code
        if ev=='call':
            s.d.add(c)
            if c in s.c and c not in s.mal:
                try:
                    L=fr.f_locals; n=c.co_argcount+c.co_kwonlyargcount; V=c.co_varnames
                    if c.co_flags&8 and L[V[n+bool(c.co_flags&4)]]: raise TypeError
                    a=tuple(L[v] for v in V[:n]); va=L[V[n]] if c.co_flags&4 else ()
                    s.p[fr]=(clave(a),clave(va),a,va)
                except TypeError: s.mal.add(c)
        elif ev=='return' and c in s.c and c not in s.mal:
            q=s.p.pop(fr,None)
            if q is None or arg is None: s.mal.add(c); return   # None puede ser excepcion
            try: r=clave(arg)
            except TypeError: s.mal.add(c); return
            M=s.m.setdefault(c,{}); k=q[:2]
            if k in M:
                if M[k][1]!=r: s.mal.add(c); return
            elif len(M)>=CAP: s.mal.add(c); return
            else: M[k]=(q[2:],r)
            s.uso.setdefault(c,set()).add(k)
def impura(c): return any(i.opname in('STORE_GLOBAL','STORE_ATTR','DELETE_ATTR','STORE_DEREF') for i in dis.get_instructions(c))
OP={ast.Lt:ast.Gt,ast.Gt:ast.Lt,ast.LtE:ast.GtE,ast.GtE:ast.LtE,ast.Eq:ast.Eq,ast.NotEq:ast.NotEq}
def muta(f,neutro,rng):
    c=f.__code__
    src=inspect.getsource(c); import textwrap
    T=ast.parse(textwrap.dedent(src)); fn=T.body[0]
    if not isinstance(fn,ast.FunctionDef): return None
    fn.decorator_list=[]; fn.returns=None; ops=[]
    for n in ast.walk(fn):
        if neutro:
            if isinstance(n,ast.Compare) and len(n.ops)==1 and type(n.ops[0]) in OP: ops.append((n,'gira'))
            if isinstance(n,ast.If) and n.orelse: ops.append((n,'ramas'))
        else:
            if isinstance(n,ast.Compare) and len(n.ops)==1 and type(n.ops[0]) in OP: ops.append((n,'comp'))
            if isinstance(n,ast.BinOp) and isinstance(n.op,(ast.Add,ast.Sub)): ops.append((n,'signo'))
            if isinstance(n,ast.Constant) and type(n.value) is int: ops.append((n,'const'))
    if not ops: return None
    n,k=rng.choice(ops); lin=(n.lineno,(n.test if k=='ramas' else n).end_lineno)
    if k=='gira': n.left,n.comparators,n.ops=n.comparators[0],[n.left],[OP[type(n.ops[0])]()]
    if k=='ramas': n.test=ast.UnaryOp(ast.Not(),n.test); n.body,n.orelse=n.orelse,n.body
    if k=='comp': n.ops=[{ast.Lt:ast.LtE,ast.LtE:ast.Lt,ast.Gt:ast.GtE,ast.GtE:ast.Gt,ast.Eq:ast.NotEq,ast.NotEq:ast.Eq}[type(n.ops[0])]()]
    if k=='signo': n.op=ast.Sub() if isinstance(n.op,ast.Add) else ast.Add()
    if k=='const': n.value+=1
    ast.fix_missing_locations(T); ast.increment_lineno(T,c.co_firstlineno-1)
    co=[x for x in compile(T,c.co_filename,'exec').co_consts if isinstance(x,types.CodeType)]
    co=[x for x in co if x.co_name==c.co_name][0]
    if co.co_freevars!=c.co_freevars: return None
    o=c.co_firstlineno-1
    return co,k,(lin[0]+o,lin[1]+o)
def base():
    t={}; 
    for x in PR:
        ok,s=corre(x,tope=0.3)
        if ok and s<=LIM:
            v=[s]+[corre(x)[1] for _ in range(2)]; t[x]=sorted(v)[1]
    cods={f.__code__ for f in FS.values() if not f.__code__.co_flags&0x20 and not impura(f.__code__)}
    dep={};uso={};mem={};mal={};tr=tg=0
    for x in t:
        p=Deps(); tr+=corre(x,p,3)[1]; dep[x]=p.d
        g=Graba(cods,mem); ok,s=corre(x,g,6); tg+=s; assert ok; uso[x]=g.uso; mal[x]=g.mal
    sucio={}
    limpia()
    for x in t:
        p=Deps(); corre(x,p,3,False); sucio[x]=p.d
    return t,dep,uso,mem,mal,tr,tg,sucio
def main(sem,n,sal,evita):
    t,dep,uso,mem,mal,tr,tg,sucio=base(); T=sum(t.values())
    info=dict(pruebas=len(t),descartadas=len(PR)-len(t),seg=T,rho_dep=tr/T,rho_graba=tg/T,entradas=sum(map(len,mem.values())),
      sucias=sum(1 for x in t if {c for c in dep[x]-sucio[x] if c.co_filename.startswith(R)}))
    print(json.dumps(info),flush=True); out=open(sal,'w'); out.write(json.dumps(info)+'\n')
    rng=random.Random(sem); todos=set().union(*dep.values())
    cand=sorted(k for k,f in FS.items() if f.__code__ in todos and '.'.join(k) not in evita); rng.shuffle(cand); i=0; ini=time.time()
    for k in cand:
        if i>=n or time.time()-ini>22: break
        m=muta(FS[k],i%2==0,rng)
        if not m: continue
        i+=1; out.flush(); pid=os.fork()
        if pid:
            if os.waitpid(pid,0)[1]: out.write(json.dumps(dict(f='.'.join(k),error=1))+'\n'); out.flush()
            continue
        f=FS[k]; viejo=f.__code__; nuevo,tipo,lin=m; f.__code__=nuevo
        real={x:corre(x) for x in t}
        afe=[x for x in t if viejo in dep[x]]; arch=[x for x in t if any(c.co_filename==viejo.co_filename for c in dep[x])]
        hit=set()
        for x in afe:
            def loc(fr,ev,a):
                if lin[0]<=fr.f_lineno<=lin[1]: hit.add(x)
                return loc
            sys.settrace(lambda fr,ev,a: loc if fr.f_code is nuevo else None); corre(x); sys.settrace(None)
        # corte por valores
        vis={}; rep=0.; ej=[]; cert=[]; limpia()
        for x in sorted(afe,key=t.get):
            a=time.perf_counter(); bien=viejo not in mal[x] and viejo in uso[x]
            if bien:
                ACT[0]=True; signal.setitimer(signal.ITIMER_REAL,max(t[x],1e-4))
                try:
                    for q in uso[x][viejo]:
                        if q not in vis:
                            (ar,va),r=mem[viejo][q]; nk=viejo.co_argcount
                            try: vis[q]=clave(f(*ar[:nk],*va,**dict(zip(viejo.co_varnames[nk:],ar[nk:]))))==r
                            except Exception: vis[q]=False
                        if not vis[q]: bien=False; break
                except Tarda: bien=False
                finally: ACT[0]=False; signal.setitimer(signal.ITIMER_REAL,0)
            rep+=time.perf_counter()-a; (cert if bien else ej).append(x)
        S=lambda xs: sum(real[x][1] for x in xs)
        def puerta(xs):
            s=0
            for x in sorted(xs,key=t.get):
                s+=real[x][1]
                if not real[x][0]: break
            return s
        malas=[x for x in t if not real[x][0]]
        r=dict(f='.'.join(k),tipo=tipo,neutro=(i%2==1),malas=len(malas),n=dict(todo=len(t),archivo=len(arch),funcion=len(afe),linea=len(hit),valores=len(ej)),
          s=dict(todo=S(t),archivo=S(arch),funcion=S(afe),linea=S(hit),valores=S(ej)),rep=rep,puerta=dict(funcion=puerta(afe),valores=puerta(ej)+rep,linea=puerta(hit)),
          escapan=dict(archivo=len(set(malas)-set(arch)),funcion=len(set(malas)-set(afe)),linea=len(set(malas)-hit),valores=len(set(malas)-set(ej)),sucio=sum(viejo not in sucio[x] for x in malas)))
        out.write(json.dumps(r)+'\n'); out.flush(); os._exit(0)
    out.close()
if __name__=='__main__':
    sem,n,sal=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
    ev=[json.loads(l).get('f') for l in open(sys.argv[4])] if len(sys.argv)>4 else []
    padre=os.getpid()
    try: main(sem,n,sal,ev)
    except BaseException:
        import traceback; traceback.print_exc()
        os._exit(1)
