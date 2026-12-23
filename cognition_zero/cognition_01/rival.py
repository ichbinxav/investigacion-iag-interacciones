"""Rival clásico: búsqueda bidireccional con los mismos 16 pares vistos y el mismo presupuesto de candidatos. Sin memoria."""
import importlib.util,csv,random,collections,sys
C,B=sys.argv[1],int(sys.argv[2]); s=importlib.util.spec_from_file_location('ex',C+'/experiment.py'); ex=importlib.util.module_from_spec(s); s.loader.exec_module(ex)
def bidi(ops,ob,ya,B):
    inv=[]
    for o in ops:
        assert len(set(o))==len(o); v=[0]*len(o)
        for i,y in enumerate(o): v[y]=i
        inv.append(v)
    F={ob:()};G={ya:()};qf=collections.deque([ob]);qg=collections.deque([ya]);n=0
    while n<B and (qf or qg):
        lado=len(F)<=len(G) and qf or not qg
        q,M,O,otro=(qf,F,ops,G) if lado else (qg,G,inv,F)
        t=q.popleft()
        for k,o in enumerate(O):
            if n>=B: break
            n+=1; u=tuple(o[x] for x in t)
            if u in M: continue
            M[u]=M[t]+(k,) if lado else (k,)+M[t]
            if u in otro: return F[u]+G[u],n
            q.append(u)
    return None,n
R=[]
for dom,ops in ex.domains().items():
    for seed in range(3000,3010):
        for i,(ph,_,tg,ob,va) in enumerate(ex.make_tasks(ops,seed)):
            xs=ob+va; seq,n=bidi(ops,xs,tuple(tg[x] for x in xs),B)
            pred=ex.program_map(seq,ops) if seq is not None else None
            held=[x for x in range(len(tg)) if x not in xs]
            R.append((dom,seed,i,ph,int(pred is not None and all(pred[x]==tg[x] for x in held)),int(pred is not None),n))
mio={r[:3]:r for r in R}; T=collections.defaultdict(list)
for r in csv.DictReader(open(C+'/validation/results.csv')):
    if int(r['budget'])==B: T[r['mode'],r['phase']].append((r['domain'],int(r['seed']),int(r['correct']),int(r['wrong']),int(r['candidate_checks'])+int(r['macro_build_ops']),float(r['seconds'])))
print('presupuesto',B)
for ph in('acquisition','transfer','novel','retention'):
    x=[r for r in R if r[3]==ph]; print(ph,{m:round(100*sum(a[2] for a in T[m,ph])/len(T[m,ph]),2) for m in('cold','replay','placebo','library','hybrid')},'BIDIRECCIONAL',round(100*sum(r[4] for r in x)/len(x),2),'errores',sum(r[5]-r[4] for r in x))
def dif(A,Bm,n=20000):
    g=collections.defaultdict(lambda:[0,0,0])
    for m,j in((A,0),(Bm,1)):
        L=[(r[0],r[1],r[4]) for r in R if r[3] in('transfer','novel')] if m=='bidi' else [a[:3] for ph in('transfer','novel') for a in T[m,ph]]
        for d,s,c in L: g[d,s][j]+=c; g[d,s][2]+=(j==0)
    K=list(g.values()); rng=random.Random(7); f=lambda k:100*(sum(a[0]-a[1] for a in k)/sum(a[2] for a in k))
    b=sorted(f(rng.choices(K,k=len(K))) for _ in range(n)); return round(f(K),2),[round(b[int(n*.025)],2),round(b[int(n*.975)],2)]
print('transferencia+novedad: hibrido-frio',dif('hybrid','cold'),'| bidireccional-hibrido',dif('bidi','hybrid'))
for m in('cold','hybrid'):
    a=[z for ph in('transfer','novel') for z in T[m,ph]]; print(m,'aciertos',sum(z[2] for z in a),'errores',sum(z[3] for z in a),'trabajo/acierto',round(sum(z[4] for z in a)/sum(z[2] for z in a),1),'CPU',round(sum(z[5] for z in a),2))
z=[r for r in R if r[3] in('transfer','novel')]; print('bidireccional aciertos',sum(r[4] for r in z),'trabajo/acierto',round(sum(r[6] for r in z)/sum(r[4] for r in z),1))
