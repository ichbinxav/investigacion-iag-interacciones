"""Exploratorio (posterior al criterio): rama h82, vueltas + estados al azar hasta el MISMO gasto que el sondeo publicado."""
import sys;A=sys.argv;D=A[3];sys.argv=[A[0],A[1],'nada'];exec(open(D).read().split("parte=sys.argv[2]")[0])
N=int(A[2])
for n,d in ((7,3),(5,4)):
    S=list(product(range(n),repeat=d));O=(0,)*d;ej=[O]+[O[:i]+(v,)+O[i+1:] for i in range(d) for v in range(1,n)];g=len(ej)
    def mezcla(s):
        r=random.Random(s);M=matriz(n,d,r);q=g//n;L=[x for b in M[:q] for x in b];return L+r.sample([x for x in S if x not in L],g-len(L))
    for tipo in ('una puerta (x_j=b)','una puerta, tabla al azar','doble puerta sobre permutacion','doble puerta sobre identidad','suma de dos (x_j+x_k=b)','tabla de tres al azar','un solo estado distinto'):
        print(n,d,'estados por accion',g,tipo,' | '.join(f"{k} {wil(sum(silencio(lambda M:una(M,n,d,1,f(s)),S,VIOL(tipo,n,d,random.Random(12000000+s)))[0] for s in range(N)),N)}" for k,f in (('publicado',lambda s:ej),('vueltas',mezcla))))
