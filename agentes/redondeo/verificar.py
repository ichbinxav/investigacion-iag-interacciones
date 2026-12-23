"""Verificador aparte: solo biblioteca estandar y enteros; no importa nada de los demas programas.
Uso: verificar.py 5  (demostracion para 1..5 canales)   |   verificar.py 6  (clasificacion de 6 canales)"""
import sys,json,gzip,itertools as it
from math import gcd,comb,factorial
from collections import Counter
def lee(n):return [json.loads(l) for l in gzip.open(f'clases{n}.jsonl.gz')]
def exige(c,*m):
 if not c:raise AssertionError(m)
def ceil(a,b):return (a+b-1)//b
def cota(c,Q,n):
 "pesos t: toda pregunta aporta <= D, luego C_r >= r*sum(t)/D = r p/q"
 t=c['t'];exige(len(t)==n and min(t)>=0 and gcd(c['p'],c['q'])==1)
 exige(all(sum(t[i] for i in range(n) if a>>i&1)<=c['D'] for a in Q) and sum(t)*c['q']==c['p']*c['D'],'cota',Q)
def cubre(P,Q,n,r):return set(P)<=set(Q) and all(sum(a>>i&1 for a in P)>=r for i in range(n))
def positivo(c,n):
 "demuestra C_r=ceil(r p/q) para todo r"
 Q=c['Q'];cota(c,Q,n);exige(len(c['planes'])==c['q'])
 for j,P in enumerate(c['planes'],1):exige(len(P)==ceil(j*c['p'],c['q']) and cubre(P,Q,n,j),'plan',Q,j)
def orbita(Q,n):
 for p in it.permutations(range(n)):
  T={a:sum(1<<p[i] for i in range(n) if a>>i&1) for a in Q};yield frozenset(T.values())
# ---- inventario por induccion: separar las preguntas que llevan el ultimo canal
def monotonas(n):
 "familias cerradas hacia arriba de {0..n-1}, como mapas de bits de 2^n"
 if n==0:return [0,1]
 M=monotonas(n-1);h=1<<(n-1);return [f|g<<h for f in M for g in M if f&~g==0]
def minimos(f,n):
 S=[a for a in range(1<<n) if f>>a&1];return frozenset(a for a in S if not any(b!=a and a&b==b for b in S))
def inventario(n):
 R=[minimos(f,n) for f in monotonas(n)]
 return {Q for Q in R if Q and 0 not in Q and __import__('functools').reduce(int.__or__,Q)==(1<<n)-1}
def M_mas2(n):
 "numero de Dedekind M(n+2) = suma sobre pares de #[0,a&b] * #[a|b,1]"
 L=monotonas(n);ab={x:sum(y&~x==0 for y in L) for x in L};ar={x:sum(x&~y==0 for y in L) for x in L}
 return sum(ab[a&b]*ar[a|b] for a in L for b in L)
def exacto(Q,n,r):
 "C_r por anchura, sin podas ni pesos"
 V={(0,)*n};k=0
 while (r,)*n not in V:V={tuple(min(r,v+(a>>i&1)) for i,v in enumerate(s)) for s in V for a in Q};k+=1
 return k
if sys.argv[1]=='5':
 tot=pl=0
 for n in range(1,6):
  I=inventario(n);N=len(I);L=lee(n)
  for c in L:
   positivo(c,n);O=set(orbita(c['Q'],n));exige(O<=I,'repetida',c['Q']);I-=O;pl+=len(c['planes'])
  exige(not I,'faltan',len(I));tot+=N
  print(f'{n} canales: {N} familias, {len(L)} salvo renombrar; inventario vacio; q: {dict(sorted(Counter(c["q"] for c in L).items()))}')
 print('TOTAL',tot,'familias; planes comprobados',pl,'-> C_r=ceil(r rho) para todo r')
 n=0
 for c in lee(4)+lee(5):
  for r in(1,2,3):exige(exacto(c['Q'],c['n'],r)==ceil(r*c['p'],c['q']));n+=1
 print('contraste por anchura sin podas, r=1..3:',n,'valores iguales')
 # control: certificados estropeados
 rech=0
 for c in lee(5):
  for tipo in range(3):
   d=json.loads(json.dumps(c))
   if tipo==0:d['planes'][-1].pop()
   if tipo==1:d['p']+=d['q']
   if tipo==2:d['t'][max(range(5),key=lambda i:d['t'][i])]+=1
   try:positivo(d,5)
   except AssertionError:rech+=1
 print('certificados estropeados rechazados',rech,'de',3*180)
else:
 a=lambda k:M_mas2(k-2)-1 if k>=2 else [1,2][k]
 tot=sum((-1)**k*comb(6,k)*a(6-k) for k in range(7));print('familias que cubren 6 canales, por numeros de Dedekind:',tot)
 L=lee(6);vis=set();s=0;bien=0;malas=[]
 pr=[[sum(1<<p[i] for i in range(6) if x>>i&1) for x in range(64)] for p in it.permutations(range(6))]
 b=[[1<<v for v in T] for T in pr]
 for c in L:
  Q=c['Q'];exige(all(x&y not in(x,y) for x,y in it.combinations(Q,2)) and __import__('functools').reduce(int.__or__,Q)==63)
  K=[sum([T[x] for x in Q]) for T in b];m=min(K);exige(m not in vis);vis.add(m);s+=720//K.count(m)
  if c['falla']:malas.append(c)
  else:positivo(c,6);bien+=1
 exige(s==tot,s,tot);print(len(L),'clases no equivalentes, suman',s,': inventario completo; cumplen (demostrado para todo r):',bien)
 F={tuple(sorted(c['Q'])):c for c in json.load(open('certificados_fallos6.json'))};exige(len(F)==len(malas));cu=Counter();et=Counter();T=0
 for c in malas:
  f=F.pop(tuple(sorted(c['Q'])));Q=f['Q'];p,q,N=f['p'],f['q'],f['N'];cota(f,Q,6);cota(c,Q,6);exige((p,q)==(c['p'],c['q']))
  for r in f['malos']:exige(r*p%q==0 and exacto(Q,6,r)==r*p//q+1,'anchura',Q,r)
  for r,P in enumerate(f['planes'],1):exige(cubre(P,Q,6,r) and len(P)==ceil(r*p,q)+(r in f['malos']),'plan')
  if N==0:
   # q=1: falla r=1; C_2=2rho y C_3=3rho bastan para todo r>=2
   exige(q==1 and f['malos']==[1]);P2=f['planes'][1];P3=f['planes'][2] if len(f['planes'])>2 else None;exige(P3 and len(P2)==2*p and len(P3)==3*p)
  else:
   # con r*rho preguntas toda pregunta usada es ajustada (t(a)=D) y todo canal con t>0 queda cubierto justo r veces;
   # si y*(pregunta ajustada) es multiplo de den y t_i=0 => y_i=0, entonces r*sum(y) seria multiplo de den
   y,den=f['y'],f['den'];exige(len(f['planes'])==N and N not in f['malos'] and all(f['t'][i]>0 or y[i]==0 for i in range(6)))
   exige(N%q==0)
   for x in Q:
    if sum(f['t'][i] for i in range(6) if x>>i&1)==f['D']:exige(sum(y[i] for i in range(6) if x>>i&1)%den==0,'y',Q)
   exige(N*sum(y)%den==0 and all(r*sum(y)%den for r in f['malos']),'divis',Q)
  o=720//Counter(sum(T_[x] for x in Q) for T_ in b).most_common(1)[0][1];k=(f'{p}/{q}',N,tuple(f['malos']));cu[k]+=1;et[k]+=o;T+=o
 for k in cu:print('rho %s periodo %d falla en restos %s: %d clases, %d etiquetadas'%(*k,cu[k],et[k]))
 print('fallan',len(malas),'clases,',T,'familias etiquetadas de',tot)
 D=[3,5,6,24,40,48];print('dos triangulos C1..C4',[exacto(D,6,r) for r in(1,2,3,4)])
