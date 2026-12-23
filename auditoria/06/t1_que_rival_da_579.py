import sys, time
B=sys.argv[1]; sys.argv=[sys.argv[0],B,'x']; sys.path.insert(0,B)
from itertools import permutations
from b1_gauss import bfs, trans, inversa, gauss
D,_=bfs(3); opt=sum(D.values()); O=list(permutations(range(3)))
def forms(a,n):
    i=inversa(a,n); return (a,trans(a,n),i,trans(i,n))
def best(a,n,fs,ords,cuales=('primera','ligera'),formas=('dos',)):
    return min(gauss(z,n,'suma',c,f,o) for z in fs for o in ords for c in cuales for f in formas)
V={
 'solo A, 6 ordenes, primera, dos': lambda a: best(a,3,(a,),O,('primera',)),
 'solo A, 6 ordenes, primera+ligera, dos': lambda a: best(a,3,(a,),O),
 'solo A, 6 ordenes, primera+ligera, dos+jordan': lambda a: best(a,3,(a,),O,formas=('dos','jordan')),
 'A y traspuesta, 6 ordenes': lambda a: best(a,3,(a,trans(a,3)),O),
 '4 formas, orden fijo': lambda a: best(a,3,forms(a,3),[tuple(range(3))]),
 '4 formas x 6 ordenes (d1)': lambda a: best(a,3,forms(a,3),O),
 'swap3 (libro) 4 formas x 6 ordenes': lambda a: min(gauss(z,3,'swap3',c,'dos',o) for z in forms(a,3) for o in O for c in ('primera','ligera')),
}
print('GL(3,2) optimo',opt)
for k,f in V.items():
    v=[f(a) for a in D]; print(f'{k:45s} total {sum(v)} sobre optimo {100*(sum(v)/opt-1):+.1f} %  optimos {sum(x==D[a] for x,a in zip(v,D))}/168')
