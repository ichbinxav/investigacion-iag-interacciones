import sys,itertools as it,json,random,time
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from solver import *
from functools import lru_cache
def sub(m):return [q for k in range(1,m+1) for q in it.combinations(range(m),k)]
def fams(m):
    U=sub(m)
    for k in range(1,len(U)+1):
        for A in it.combinations(U,k):
            if len(set().union(*A))==m:yield A
def solve(S,A,f,c=None):return minimax([tabla(S,q) for q in A],c or [1]*len(A),f)
def uno(m):return [(i,) for i in range(m)]
res={}
def nobin():
    for alf,fs in (((3,),(0,1,2,3)),((4,),(1,2)),((2,3),(0,1,2)),((3,3),(0,1,2)),((2,2,3),(1,))):
        m=len(alf);S=list(it.product(*map(range,alf)))
        for f in fs:
            n=mal=0
            for A in fams(m):
                n+=1;mal+=solve(S,A,f)!=cobertura(m,[set(q) for q in A],[1]*len(A),f+1)+f
            res[f'rondas alfabetos {alf} f={f}']=dict(casos=n,discrepancias=mal)
    for alf,fs in (((3,),(1,2,3)),((2,3),(1,2,3)),((3,3),(1,2)),((2,4),(1,2)),((2,2,3),(1,))):
        m=len(alf);U=list(it.product(*map(range,alf)))
        for f in fs:
            n=mal=0;B=(f+1)*m+f
            for k in range(1,1<<len(U)):
                S=[u for i,u in enumerate(U) if k>>i&1];q=solve(S,uno(m),f);n+=1
                mal+=q>B or (q==B)!=estrella(S)
            res[f'estrella alfabetos {alf} f={f}']=dict(casos=n,discrepancias=mal)
def grupos():
    # A2 y A3: S arbitrario, preguntas por grupos
    for m,f in ((2,1),(2,2),(3,1)):
        U=list(it.product((0,1),repeat=m));n=con=malcon=sin=igual_sin=0;ej=None;menor=apr=0;ejT=None
        for A in fams(m):
            if m==3 and any(set(a)<set(b) for a in A for b in A):continue
            C=cobertura(m,[set(q) for q in A],[1]*len(A),f+1)+f
            for k in range(1,1<<len(U)):
                S=[u for i,u in enumerate(U) if k>>i&1]
                if len(S)<2:continue
                tb=[tabla(S,q) for q in A];q=minimax(tb,[1]*len(A),f);n+=1
                assert q<=C
                if estrella(S):con+=1;malcon+=q!=C
                else:
                    sin+=1
                    if q==C:igual_sin+=1;ej=ej or (A,S,q)
                L=max(T(tb,[1]*len(A),x,f+1) for x in range(len(S)))+f
                assert q>=L,(A,S,q,L)
                apr+=q==L
                if q>L and not ejT:ejT=(A,S,q,L)
        res[f'grupos m={m} f={f}']=dict(casos=n,con_estrella=con,con_estrella_distintos=malcon,sin_estrella=sin,sin_estrella_y_coste_maximo=igual_sin,ejemplo=ej,cota_T_violada=0,cota_T_igual=apr,ejemplo_T_no_alcanza=ejT)
def fcero():
    for m in (1,2,3):
        U=list(it.product((0,1),repeat=m));c=0;ej=None
        for k in range(1,m*0+len(U)+1):
            for S in it.combinations(U,k):
                if (solve(S,uno(m),0)==m)!=estrella(S):c+=1;ej=ej or S
        res[f'f=0 estrella m={m}']=dict(contraejemplos=c,menor=ej)
def dup():
    n=mal=dif=0
    for f in (1,2):
        for m in (2,3):
            # el ultimo canal es copia del primero
            S=[u+(u[0],) for u in it.product((0,1),repeat=m-1)]
            for A in fams(m):
                q=solve(S,A,f);co=[{i%(m-1) for i in a} for a in A]
                n+=1;mal+=q!=cobertura(m-1,co,[1]*len(A),f+1)+f
                dif+=q<cobertura(m,[set(a) for a in A],[1]*len(A),f+1)+f
    res['duplicados']=dict(casos=n,discrepancias_cociente=mal,formula_sin_fundir_sobrestima=dif)
def persistente():
    # preguntas distintas; cada una se puede usar una sola vez (repetir una rota repite su respuesta)
    for m,f,maxq in ((1,1,4),(1,2,5),(2,1,6),(2,2,8),(3,1,6)):
        U=sub(m);S=list(it.product((0,1),repeat=m));n=mal=0;ej=None
        for k in range(1,maxq+1):
            for A in it.combinations_with_replacement(U,k):
                if any(sum(i in a for a in A)<2*f+1 for i in range(m)):continue
                D=cobertura(m,[set(a) for a in A],[1]*k,f+1,True)+f
                q=minimax([tabla(S,a) for a in A],[1]*k,f,True);n+=1
                assert q>=D
                if q>D:mal+=1;ej=ej or (A,q,D)
        res[f'averia persistente m={m} f={f} hasta {maxq} preguntas']=dict(casos=n,D_mas_f_no_basta=mal,ejemplo=ej)
{'nobin':nobin,'grupos':grupos,'fcero':fcero,'dup':dup,'persistente':persistente}[sys.argv[1]]()
for k,v in res.items():print(k,json.dumps(v))
json.dump(res,open(sys.argv[2],'w'),indent=1)
