"""Recalcula con codigo propio cifras de IAG_TODO_LO_UTIL.md e INVENTARIO_MATEMATICAS.md. Uso: recalcula.py RAIZ"""
import sys,json,re,math,csv,glob,random
from itertools import combinations,permutations,product
from collections import Counter
import numpy as np
R=sys.argv[1]
def t(x):print('\n== '+x)
t('IAG l.99: dos estimulos separan las 2.632 leyes')
x=[2,7,23,39,52,61,66,68,75,82,83,96,111,113,120,125];y=[124,120,117,113,110,107,104,88,68,61,43,39,35,29,25,10]
f=set();n=0
for d in range(-3,4):
    c=lambda v:max(0,min(127,v+d))
    for i in range(16):f.add((c(x[i]),c(y[i])));n+=1
    for i,j in combinations(range(16),2):
        for g in (min,max,lambda a,b:abs(a-b)):f.add((c(g(x[i],x[j])),c(g(y[i],y[j]))));n+=1
print('leyes',n,'firmas distintas',len(f))
t('IAG l.46 y l.33: puerta doble con n=4 (afecta a p=1/16 de los estados)')
for k in (4,8,16,32,48,64):print(k,'lecturas: se escapa 1 accion defectuosa %.1f %%; las 4 de un mundo a la vez %.1f %%'%(100*(15/16)**k,100*(15/16)**(4*k)))
print('minimo para <5 %:',math.ceil(math.log(.05)/math.log(15/16)),' 3/p =',48)
t('IAG l.33: 16 lecturas y 5 %');print('p minima %.1f %%'%(100*(1-.05**(1/16))))
t('IAG l.85: 168 matrices de 3 bits, Gauss')
def mul(a,ops):return a
def gauss(M,orden,jordan):
    r=list(M);c=0;pend=[0,1,2]
    if jordan:
        fil=[0,1,2]
        for p,col in enumerate(orden):
            if not r[p]>>col&1:
                q=next((q for q in range(p+1,3) if r[q]>>col&1),None)
                if q is None:return 99
                r[p]^=r[q];c+=1
            for q in range(3):
                if q!=p and r[q]>>col&1:r[q]^=r[p];c+=1
    else:
        for p,col in enumerate(orden):
            if not r[p]>>col&1:
                q=next((q for q in range(p+1,3) if r[q]>>col&1),None)
                if q is None:return 99
                r[p]^=r[q];c+=1
            for q in range(p+1,3):
                if r[q]>>col&1:r[q]^=r[p];c+=1
        for p in (2,1,0):
            for q in range(p):
                if r[q]>>orden[p]&1:r[q]^=r[p];c+=1
    return c,tuple(r)
ident=(1,2,4);dist={ident:0};fr=[ident]
while fr:
    nx=[]
    for m in fr:
        for i,j in permutations(range(3),2):
            q=list(m);q[i]^=q[j];q=tuple(q)
            if q not in dist:dist[q]=dist[m]+1;nx.append(q)
    fr=nx
# se elimina con filas renumeradas (el pivote de la columna p en la fila p): conjugar por la permutacion
def conj(M,s):
    return tuple(sum(((M[s[i]]>>s[j])&1)<<j for j in range(3)) for i in range(3))
def coste(M,jo,seis):
    b=99
    for s in (permutations(range(3)) if seis else [(0,1,2)]):
        g=gauss(conj(M,s),(0,1,2),jo)
        if g!=99:assert g[1]==ident;b=min(b,g[0])
    return b
print('matrices',len(dist),'optimo',sum(dist.values()))
for nm,jo in (('dos pasadas',0),('Jordan',1)):print(nm,'un orden',sum(coste(M,jo,0) for M in dist),'| seis ordenes',sum(coste(M,jo,1) for M in dist))
print('dos pasadas o Jordan, seis ordenes',sum(min(coste(M,0,1),coste(M,1,1)) for M in dist))
t('IAG l.130: reparar 64 coeficientes con 7 preguntas (SECDED)')
col=[c for c in range(128) if bin(c).count('1')%2][:64]
s1=set(col);s2=[a^b for a,b in combinations(col,2)]
print('columnas',len(s1),'| un cambio: sindromes distintos',len(s1),'| dos cambios',len(s2),'confundidos con 0 o 1 cambio:',sum(s==0 or s in s1 for s in s2),'| minimo log2(65) ->',math.ceil(math.log2(65)))
s3=random.Random(1);k=[col[a]^col[b]^col[c] for a,b,c in (s3.sample(range(64),3) for _ in range(20000))]
print('tres cambios confundidos con uno: %.0f %%'%(100*sum(s in s1 for s in k)/len(k)),'(por eso las 5 de comprobacion)')
t('INV l.24-29: 26-2raiz57')
best={}
for a in range(9):
    for b in range(9-a):
        c=8-a-b;G=np.ones((8,8));p=0
        for z in (a,b,c):G[p:p+z,p:p+z]=0;p+=z
        best[tuple(sorted((a,b,c)))]=np.linalg.eigvalsh(G)[-1]
m=max(best,key=best.get);print('peor reparto',m,'t',best[m],'(3+r57)/2',(3+57**.5)/2,'32-4t',32-4*best[m],'26-2r57',26-2*57**.5)
print('el signo no empeora: |autovalor| <= radio espectral del grafo sin signos (Perron-Frobenius)')
t('INV l.34: minimo P + suma techo(L/B), fuerza bruta (n<=7)')
bad=n=0
for nn in range(1,8):
    for B in range(1,5):
        iv=[(1<<b)-(1<<a) for a in range(nn) for b in range(a+1,min(nn,a+B)+1)]
        for v in range(1<<nn):
            # certificado: cada positivo solo-posible en una prueba=1 con el resto certificado cero; ceros cubiertos por pruebas 0
            P=bin(v).count('1');ceros=((1<<nn)-1)^v;form=P+sum(-(-len(z)//B) for z in re.findall('0+',format(v,f'0{nn}b')))
            z0=[q for q in iv if not q&v];z1=[q for q in iv if bin(q&v).count('1')==1]
            # estados compatibles unicos: buscar minimo por anchura sobre (ceros cubiertos, positivos probados)
            fr={(0,0)};k=0;seen=set(fr)
            while (ceros,v) not in fr:
                fr={(c|q,p) for c,p in fr for q in z0}|{(c,p|(q&v)) for c,p in fr for q in z1};fr-=seen;seen|=fr;k+=1
            n+=1;bad+=k!=form
print('casos',n,'fallos',bad)
t('INV l.37, 35, 80-84, 105');g=lambda n:math.prod(2**n-2**i for i in range(n))
print([g(n) for n in (3,4,5,6)],'19773/15398 +%.1f %%'%(100*(19773/15398-1)),'92,69: %.2f'%(100*(1-59975/820864)),'3,74: %.2f'%(100*(1-59975/62305)),'435/500: %.0f'%(100*(1-435/500)),[math.ceil(math.log(.05)/math.log(1-p)) for p in (.01,.001,.0001)])
t('INV l.22: G por programa propio frente a la formula (regla de la derecha)')
bad=n=0
for w in range(3,7):
    for k in range(2,w):
        for N in range(w,13):
            mx=0;mm=w-k+1
            for v in range(1<<N):
                X=[v>>i&1 for i in range(N)];L=set();T=set()
                for s in range(N-w+1):
                    W=range(s,s+w);o=sum(X[i] for i in W);val=1 if o>=k else 0;ne=k if val else mm
                    gan=sum(1 for i in W if i in L and X[i]==val);i=s+w-1
                    while gan<ne:
                        if i not in L:L.add(i);gan+=X[i]==val
                        i-=1
                    c=sum(1 for i in W if i in T and X[i]==val);i=s+w-1
                    while c<ne:
                        if X[i]==val and i not in T:T.add(i);c+=1
                        i-=1
                mx=max(mx,len(L)-len(T))
            d=max(k,mm)-1;q,r=divmod(N-w,w+1);n+=1;bad+=mx!=d*(1+q)+min(d,max(0,r-2))
print('casos',n,'fallos',bad)
t('IAG l.66-67: leyes nuevas, recuento de los jsonl')
F=[json.loads(l) for p in sorted(glob.glob(R+'/agentes/leyes_nuevas/examen/e_*.jsonl')) for l in open(p)]
print(len(F),list(F[0])[:12])
c={}
for r in F:c.setdefault(r['tipo'],Counter())[r['est']['certificado']]+=1
for k,v in c.items():print('  ',k,dict(v))
print('ocultas propuestas',sum(c[k]['oculta'] for k in ('oc_despl','oc_period','oc_leyes')),'de 810 | falsas alarmas',sum(sum(c[k].values())-c[k]['catalogo'] for k in ('cat','sinley','ruido_sesgado')),'de 810 | trampas detectadas',sum(sum(c[k].values())-c[k]['catalogo'] for k in ('trampa_suma4','trampa_retardo')),'de 540')
t('IAG l.55: H65 frente al indice fijo')
for n in (7,8,9):
    L=[json.loads(l) for l in open(R+f'/agentes/cz_h65_h66/datos/e1_{n}.jsonl')];q=[(x['todo_sr']['total'],x['fijo_sr']['total']) for x in L]
    print(n,'elementos: ahorro %.1f %%'%(100*(1-sum(a for a,_ in q)/sum(b for _,b in q))),'gana',sum(a<b for a,b in q),'de',len(q))
t('INV: filas citadas = fila de la hoja de calculo (cabecera=1)')
r=list(csv.reader(open(R+'/MATRIZ_INTERACCIONES.csv',encoding='utf-8-sig'),delimiter=';'))
for i in (252,255,306,308,312,315,328,333):print(i,r[i-1][0],r[i-1][3][:90])
c=Counter()
for l in open(R+'/INVENTARIO_MATEMATICAS.md').read().split('## 4.')[1].split('## 5.')[0].splitlines():
    m=re.match(r'\| ([\d, –]+) \|',l)
    for p in (m.group(1).split(',') if m else []):
        a=p.strip().split('–');c.update(range(int(a[0]),int(a[-1])+1))
print('formulas 1-70 presentes una vez:',all(c[i]==1 for i in range(1,71)))
