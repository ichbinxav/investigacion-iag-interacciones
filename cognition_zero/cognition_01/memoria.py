import importlib.util,random,collections,sys,json
C,B,out=sys.argv[1],int(sys.argv[2]),sys.argv[3]; s=importlib.util.spec_from_file_location('ex',C+'/experiment.py'); ex=importlib.util.module_from_spec(s); s.loader.exec_module(ex)
def inv(o):
    v=[0]*len(o)
    for i,y in enumerate(o): v[y]=i
    return v
def bidi(acts,ob,ya,B):
    F={ob:()};G={ya:()};qf=collections.deque([ob]);qg=collections.deque([ya]);n=0
    if ob==ya: return (),0
    while n<B and (qf or qg):
        lado=bool(qf) and (len(F)<=len(G) or not qg)
        q,M,otro=(qf,F,G) if lado else (qg,G,F); t=q.popleft()
        for seq,f,g in acts:
            if n>=B: break
            n+=1; o=f if lado else g; u=tuple([o[x] for x in t])
            if u in M: continue
            M[u]=M[t]+seq if lado else seq+M[t]
            if u in otro: return F[u]+G[u],n
            q.append(u)
    return None,n
def mundo(dom,ops,seed,modo):
    prim=[((i,),o,inv(o)) for i,o in enumerate(ops)]; st=collections.Counter(); eps=collections.OrderedDict(); cache={}; r=random.Random(20000+seed); res=[]
    mk=lambda q:(q,)+(lambda m:(m,inv(m)))(ex.program_map(q,ops))
    azar=[mk(tuple(r.randrange(8) for _ in range(r.choice([2,3])))) for _ in range(16)]
    key=lambda q:(-st[q]*(len(q)-1),-len(q),q)
    for ph,_,tg,ob,va in ex.make_tasks(ops,seed):
        xs=ob+va; ys=tuple(tg[x] for x in xs); seq=None;n=0;w=0
        if modo!='bidi':
            for q,m in reversed(eps.items()):
                if n>=B: break
                n+=1
                if all(m[x]==y for x,y in zip(xs,ys)): seq=q;break
        if seq is None:
            lib=[cache[q] for q in sorted(st,key=key)[:16]]
            if modo=='mixto':
                seq,k=bidi(prim,xs,ys,(B-n)//2); n+=k
                if seq is None: seq,k=bidi(lib+prim,xs,ys,B-n); n+=k
            else:
                seq,k=bidi({'bidi':prim,'biblio':lib+prim,'azar':azar+prim}[modo],xs,ys,B-n); n+=k
        ok=0
        if seq is not None:
            p=ex.program_map(seq,ops); ok=int(all(p[x]==tg[x] for x in range(len(tg)) if x not in xs))
            if modo!='bidi':
                eps[seq]=p; eps.move_to_end(seq)
                while len(eps)>48: eps.popitem(last=False)
                if modo!='azar':
                    for L in(2,3,4):
                        for i in range(len(seq)-L+1): st[seq[i:i+L]]+=1
                    for q in sorted(st,key=key)[128:]: del st[q]
                    act=sorted(st,key=key)[:16]
                    for q in act:
                        if q not in cache: cache[q]=mk(q); w+=len(q)
                    for q in list(cache):
                        if q not in act: del cache[q]
        res.append((ph,ok,int(seq is not None and not ok),n+w))
    return res
M=('bidi','biblio','azar','mixto'); g=[]; T=collections.defaultdict(lambda:[0,0,0,0])
for dom,ops in ex.domains().items():
    for seed in range(5000,5020):
        f={}
        for m in M:
            x=mundo(dom,ops,seed,m); f[m]=[sum(a[1] for a in x if a[0]==p) for p in('transfer','novel')]
            for p,o,e,n in x: t=T[m,p]; t[0]+=1;t[1]+=o;t[2]+=e;t[3]+=n
        g.append(f)
rng=random.Random(7)
def dif(a,b,k=(0,1)):
    v=[sum(x[a][i]-x[b][i] for i in k)/(48 if len(k)==2 else (32,16)[k[0]])*100 for x in g]; bs=sorted(sum(rng.choices(v,k=60))/60 for _ in range(10000)); return [round(z,2) for z in(sum(v)/60,bs[250],bs[9749])]
R=dict(B=B,tabla={m:{p:[round(100*T[m,p][1]/T[m,p][0],1),T[m,p][2],round(T[m,p][3]/T[m,p][0],1)] for p in('acquisition','transfer','novel','retention')} for m in M},
 principal_mixto_menos_bidi=dif('mixto','bidi'),biblio_menos_bidi=dif('biblio','bidi'),biblio_menos_azar=dif('biblio','azar'),transfer_biblio_bidi=dif('biblio','bidi',(0,)),novel_biblio_bidi=dif('biblio','bidi',(1,)))
json.dump(R,open(out,'w'),indent=1)
print('B',B); [print(' ',m,R['tabla'][m]) for m in M]; print({k:v for k,v in R.items() if k not in('B','tabla')})
