import sys,itertools as it,json,random,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from solver import *
def uno(m):return [(i,) for i in range(m)]
def Q(S,A,f,c,u=False):return minimax([tabla(S,q) for q in A],c,f,u)
def formula(c,f):
    c=sorted(c);return (f+1)*sum(c)+f*max(c[l]-sum(c[:l]) for l in range(len(c)))
res={}
def costes():
    for m,lista,fs in ((2,[(1,2),(2,3),(1,4)],(1,2,3)),(3,[(1,1,2),(1,2,2),(1,1,3),(1,2,4),(1,1,5),(2,3,4),(1,3,9)],(1,2))):
        U=list(it.product((0,1),repeat=m));n=mal=pasa=sin=0;ej=None
        for c in lista:
            for f in fs:
                F=formula(c,f)
                for k in range(1,1<<len(U)):
                    S=[u for i,u in enumerate(U) if k>>i&1];q=Q(S,uno(m),f,c);n+=1
                    e=estrella(S);pasa+=q>F;mal+=e and q!=F
                    if not e and q==F:sin+=1;ej=ej or (S,c,f,q)
        res[f'costes, S cualquiera m={m}']=dict(casos=n,superan=pasa,con_estrella_distintos=mal,sin_estrella_y_maximo=sin,ejemplo=ej)
    cam=[(0,0,0),(0,0,1),(0,1,1),(1,1,1),(1,1,0)]
    for K in (1,2,3,4,5,6):
        S=[p+(b,) for p in cam for b in (0,1)];c=(1,1,1,K)
        res[f'camino x bit, costes {c} f=1']=dict(estrella=estrella(S),Q=Q(S,uno(4),1,c),formula=formula(c,1))
    for alf,c,fs in (((3,3),(1,3),(1,2)),((3,3),(2,3),(1,2)),((3,2),(1,4),(1,2)),((3,3,2),(1,1,3),(1,))):
        S=list(it.product(*map(range,alf)))
        for f in fs:res[f'costes alfabetos {alf} c={c} f={f}']=dict(Q=Q(S,uno(len(alf)),f,c),formula=formula(c,f))
    S=[(1,0),(2,0),(0,1),(0,2)];res['rama fuera de S, 3 simbolos']=dict(necesarias=Q(S,uno(2),0,(1,1)),m_menos_1=1)
def grupos():
    rnd=random.Random(20261223);n=lo=hi=nin=0;ej=None;U=[q for k in (1,2,3) for q in it.combinations(range(3),k)]
    S=list(it.product((0,1),repeat=3))
    while n<400:
        A=rnd.sample(U,rnd.randint(2,5))
        if len(set().union(*A))<3:continue
        c=[rnd.randint(1,6) for _ in A];f=1;C=cobertura(3,[set(q) for q in A],c,f+1);q=Q(S,A,f,c);n+=1
        assert C+f*min(c)<=q<=C+f*max(c)
        lo+=q==C+f*min(c);hi+=q==C+f*max(c)
        if C+f*min(c)<q<C+f*max(c):nin+=1;ej=ej or (A,c,f,q,C)
    res['grupos con costes f=1 (semilla 20261223)']=dict(casos=n,igual_inferior=lo,igual_superior=hi,estrictamente_entre=nin,ejemplo=ej)
def persistente(m,f,maxq,quiero):
    U=[q for k in range(1,m+1) for q in it.combinations(range(m),k)];S=list(it.product((0,1),repeat=m));rnd=random.Random(7+m*10+f)
    n=mal=0;ej=[];vis=set()
    import time;t0=time.time()
    while n<quiero and time.time()-t0<85:
        k=rnd.randint(2*f+1,maxq);A=tuple(sorted(rnd.choice(U) for _ in range(k)))
        if A in vis or any(sum(i in a for a in A)<2*f+1 for i in range(m)):continue
        vis.add(A);D=cobertura(m,[set(a) for a in A],[1]*k,f+1,True)+f
        q=Q(S,A,f,[1]*k,True);n+=1;assert q>=D
        if q>D:mal+=1;ej.append((A,q,D))
    res[f'persistente al azar m={m} f={f} hasta {maxq} preguntas (semilla {7+m*10+f})']=dict(casos=n,D_mas_f_no_basta=mal,ejemplos=ej[:3])
def cancela():
    # verdad 0; el adversario elige en cada ronda decir la verdad o cualquier vector sobre {0,1,2,'x'}; 'x' = fuera del alfabeto
    from functools import lru_cache
    def plan(m,A,r):
        for L in range(1,99):
            for P in it.combinations_with_replacement(A,L):
                if all(sum(i in a for a in P)>=r for i in range(m)):return P
    for m,A,f in ((1,[(0,)],1),(1,[(0,)],2),(1,[(0,)],3),(2,[(0,1)],1),(2,[(0,1)],2),(2,[(0,),(1,)],1),(2,[(0,1),(0,),(1,)],2),(3,[(0,1),(1,2),(0,2)],1),(3,[(0,1),(1,2),(0,2)],2)):
        P=plan(m,A,f+1);hojas=0;peor=0;vistos=set()
        ops={a:[v for v in it.product((0,1,2,'x'),repeat=len(a))] for a in A}
        def cont(reg,pend,b,l,n):
            nonlocal hojas,peor
            reg=tuple(sorted(reg,key=repr));cl=(reg,pend,b,l,n)
            if cl in vistos:return
            vistos.add(cl)
            if pend:
                a=pend[0]
                for v in ops[a]:
                    mentira=any(v)
                    if mentira and l==0:continue
                    cont(reg+((a,v),),pend[1:],b,l-mentira,n+1)
                return
            # respuesta fuera del alfabeto: se retira sola y se repite
            for i,(a,v) in enumerate(reg):
                if 'x' in v:return cont(reg[:i]+reg[i+1:],(a,),b-1,l,n)
            pares=[(i,j) for i in range(len(reg)) for j in range(len(reg)) if i!=j and any(x==y and p!=q for x,p in zip(*reg[i]) for y,q in zip(*reg[j]))]
            if pares:
                for i,j in pares: # todas las elecciones de par y de cual se repite
                    cont(tuple(r for k,r in enumerate(reg) if k not in(i,j)),(reg[i][0],),b-1,l,n)
                return
            for c in range(m):
                vs=[p for a,v in reg for x,p in zip(a,v) if x==c];assert len(vs)>=b+1 and set(vs)=={0},(reg,b)
            hojas+=1;peor=max(peor,n);assert n<=len(P)+f
        cont((),P,f,f,0)
        res[f'cancelacion m={m} A={A} f={f}']=dict(finales_distintos=hojas,estados=len(vistos),peor=peor,cota=len(P)+f,errores=0)
x=sys.argv[1]
if x=='costes':costes()
if x=='grupos':grupos()
if x=='p32':persistente(3,2,8,400)
if x=='p23':persistente(2,3,10,200)
if x=='cancela':cancela()
for k,v in res.items():print(k,json.dumps(v))
json.dump(res,open(sys.argv[2],'w'),indent=1)
