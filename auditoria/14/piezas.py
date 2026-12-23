"""Memoria de piezas que se encuentran por los dos extremos. Tareas y operaciones de COGNITION_01 (experiment.py) y bidi/mundo de memoria.py sin tocar.
Uso: piezas.py CARPETA_ORIGINAL memoria.py presupuesto semilla_ini n salida.json [dominio]"""
import sys,json,random,collections,itertools as it
C,MEM,B,S0,NS,OUT=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]),sys.argv[6]
# de memoria.py solo las definiciones (hasta mundo incluido), con su mismo presupuesto B
src=open(MEM).read().split("M=('bidi'")[0];sys.argv=['x',C,str(B),'nada'];exec(src)
idx=lambda o,t:tuple([o[x] for x in t])
class Bidi:
 "la misma bidireccional de memoria.py, pero se puede parar y seguir donde iba"
 def __init__(s,acts,a,b):s.A=acts;s.F={a:()};s.G={b:()};s.qf=collections.deque([a]);s.qg=collections.deque([b]);s.pend=None;s.fin=() if a==b else None
 def corre(s,B):
  n=0
  if s.fin is not None:return s.fin,0
  while n<B:
   if s.pend is None:
    if not(s.qf or s.qg):break
    lado=bool(s.qf) and (len(s.F)<=len(s.G) or not s.qg);s.pend=(lado,(s.qf if lado else s.qg).popleft(),iter(s.A))
   lado,t,I=s.pend;M,otro,q=(s.F,s.G,s.qf) if lado else (s.G,s.F,s.qg);x=next(I,None)
   if x is None:s.pend=None;continue
   n+=1;seq,f,g=x;u=idx(f if lado else g,t)
   if u in M:continue
   M[u]=M[t]+seq if lado else seq+M[t]
   if u in otro:s.fin=s.F[u]+s.G[u];return s.fin,n
   q.append(u)
  return None,n
def casa(P,prim,xs,ys,B,barato=True):
 "1) una pieza o dos: |P| por delante y |P| por detras. 2) con una operacion suelta delante, en medio o detras"
 n=0;F={};G={ys:()}
 for q,f,g in P:
  if n>=B:return None,n
  n+=1;t=idx(f,xs)
  if t==ys:return q,n
  F.setdefault(t,q)
 for q,f,g in P:
  if n>=B:return None,n
  n+=1;t=idx(g,ys);G.setdefault(t,q)
  if t in F:return F[t]+q,n
 return None,n
def casa2(P,prim,xs,ys,B,modo):
 n=0;F={xs:()};G={ys:()}
 # las primeras vueltas |P| ya se pagaron en la etapa 1 y se reutilizan
 for q,f,g in P:F.setdefault(idx(f,xs),q);G.setdefault(idx(g,ys),q)
 # pieza+pieza+op: retroceder una operacion y despues una pieza ; op en medio: avanzar pieza+op ; op delante: op y luego pieza
 if modo=='detras':
  for o,f,g in prim:
   if n>=B:return None,n
   n+=1;u=idx(g,ys)
   if u in F:return F[u]+o,n
   for q,f2,g2 in P:
    if n>=B:return None,n
    n+=1;t=idx(g2,u)
    if t in F:return F[t]+q+o,n
 else:
  L=[(o,f) for o,f,g in prim] if modo=='delante' else [(q,None) for q in P]
  for a,f in L:
   if modo=='delante':
    if n>=B:return None,n
    n+=1;u=idx(f,xs);sig=[(q,h) for q,h,_ in P];pre=a
   else:u=idx(a[1],xs);sig=[(o,h) for o,h,_ in prim];pre=a[0]
   for q,h in sig:
    if n>=B:return None,n
    n+=1;t=idx(h,u)
    if t in G:return pre+q+G[t],n
 return None,n
def piezas(dom,ops,seed,modo,fijas=None,B=B):
 prim=[((i,),o,inv(o)) for i,o in enumerate(ops)];mk=lambda q:(q,)+(lambda m:(m,inv(m)))(ex.program_map(q,ops))
 r=random.Random(50000+seed);P=collections.OrderedDict();uso=collections.Counter();res=[];fallos=0;orden=['detras','medio','delante'];r.shuffle(orden);gano=collections.Counter()
 if fijas:P.update((q,mk(q)) for q in fijas)
 for ph,_,tg,ob,va in ex.make_tasks(ops,seed):
  xs=ob+va;ys=tuple(tg[x] for x in xs);w=0;L=list(P.values());b=Bidi(prim,xs,ys)
  # 1) dos piezas (barato) 2) un poco de busqueda sin memoria 3) dos piezas y una operacion 4) el resto, sin memoria, siguiendo donde iba
  seq,n=casa(L,prim,xs,ys,B,True) if L else (None,0);hecho=seq is not None
  if not hecho:seq,k=b.corre(min(B-n,64));n+=k
  if seq is None and len(L)>=4 and fallos<4:
   for m in sorted(orden,key=lambda m:-gano[m]):
    seq,k=casa2(L,prim,xs,ys,B-n,m);n+=k
    if seq is not None:gano[m]+=1;hecho=True;break
   fallos=0 if hecho else fallos+1
  elif hecho:fallos=0
  if seq is None:seq,k=b.corre(B-n);n+=k
  ok=0
  if seq is not None:
   p=ex.program_map(seq,ops);ok=int(all(p[x]==tg[x] for x in range(len(tg)) if x not in xs))
   if hecho:
    for q in P:uso[q]+=any(seq[i:i+len(q)]==q for i in range(len(seq)))
   elif not fijas and len(seq)>1:
    q=tuple(r.randrange(8) for _ in seq) if modo=='azar' else seq
    if q not in P:
     P[q]=mk(q);w=len(q)
     if len(P)>16:del P[min(P,key=lambda z:(uso[z],-len(z)) if z!=q else (1e9,0))]
  res.append((ph,ok,int(seq is not None and not ok),n+w))
 return res,list(P)
M=('bidi','mixto','piezas','piezas_azar','piezas_ajenas');g=[];T=collections.defaultdict(lambda:[0,0,0,0])
for dom,ops in ex.domains().items():
 for seed in range(S0,S0+NS):
  R={'bidi':mundo(dom,ops,seed,'bidi'),'mixto':mundo(dom,ops,seed,'mixto'),'piezas':piezas(dom,ops,seed,'')[0],'piezas_azar':piezas(dom,ops,seed,'azar')[0]}
  R['piezas_ajenas']=piezas(dom,ops,seed,'',piezas(dom,ops,seed+100000,'')[1])[0]
  f={}
  for m,x in R.items():
   f[m]=[sum(a[1] for a in x if a[0]==p) for p in('transfer','novel')]
   for p,o,e,n in x:t=T[m,p];t[0]+=1;t[1]+=o;t[2]+=e;t[3]+=n
  g.append(f)
rng=random.Random(7)
def dif(a,b,k=(0,1)):
 v=[sum(x[a][i]-x[b][i] for i in k)/(48 if len(k)==2 else (32,16)[k[0]])*100 for x in g];n=len(v);bs=sorted(sum(rng.choices(v,k=n))/n for _ in range(10000));return [round(z,2) for z in(sum(v)/n,bs[250],bs[9749])]
R=dict(B=B,semillas=[S0,S0+NS-1],tabla={m:{p:[round(100*T[m,p][1]/T[m,p][0],1),T[m,p][2],round(T[m,p][3]/T[m,p][0],1)] for p in('acquisition','transfer','novel','retention')} for m in M},
 principal=dif('piezas','bidi'),contra_azar=dif('piezas','piezas_azar'),contra_ajenas=dif('piezas','piezas_ajenas'),contra_mixto=dif('piezas','mixto'),transfer=dif('piezas','bidi',(0,)),novel=dif('piezas','bidi',(1,)),mixto_bidi=dif('mixto','bidi'))
json.dump(R,open(OUT,'w'),indent=1)
print('B',B);[print(' ',m,R['tabla'][m]) for m in M];print({k:v for k,v in R.items() if k not in('B','tabla')})
