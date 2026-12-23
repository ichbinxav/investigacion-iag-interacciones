"""Minimiza el número de acciones que eliminan cada conflicto de salida."""
from dataclasses import dataclass
from functools import cache
from itertools import combinations

@dataclass(frozen=True)
class Certificado:
    seleccion: tuple
    inferior: int
    alcance: str
    def __post_init__(self):
        if len(set(self.seleccion))!=self.inferior or len(self.seleccion)!=self.inferior:
            raise ValueError("No hay igualdad de cotas")

def minimo(problema):
    # La reducción debe preservar factibilidad y coste en ambos sentidos.
    if hasattr(problema,'especializado'):
        c=problema.especializado()
    else:
        c=clausulas(problema.reglas,problema.alcance)
    if not problema.verifica(c.seleccion):
        raise ValueError("Certificado inválido")
    return c

def clausulas(reglas,alcance):
    """Cada regla (A,B) significa A subconjunto S implica B intersección S no vacía."""
    rules=set((frozenset(a),frozenset(b)) for a,b in reglas)
    if any(not b for a,b in rules):raise ValueError("Falta una alternativa positiva")
    rules=sorted(rules,key=lambda r:(len(r[1]),tuple(sorted(r[1])),tuple(sorted(r[0]))))
    # Componentes disjuntos: el mínimo es aditivo.
    parent={}
    def root(i):
        parent.setdefault(i,i)
        while parent[i]!=i:
            parent[i]=parent[parent[i]]
            i=parent[i]
        return i
    for a,b in rules:
        u=root(min(b))
        for i in a|b:parent[root(i)]=u
    groups={}
    for a,b in rules:groups.setdefault(root(min(b)),[]).append((a,b))
    def solve(rs):
        @cache
        def visit(s):
            while True:
                b=next((b for a,b in rs if a<=s and b.isdisjoint(s)),None)
                if b is None:return tuple(sorted(s))
                if len(b)>1:break
                s=s|b
            return min((visit(s|{i}) for i in sorted(b)),key=lambda z:(len(z),z))
        return visit(frozenset())
    result=tuple(sorted(i for rs in groups.values() for i in solve(rs)))
    return Certificado(result,len(result),alcance)

class Reglas:
    def __init__(self,reglas,alcance):
        self.reglas=list(reglas)
        self.alcance=alcance
    def verifica(self,s):
        return all(not set(a)<=set(s) or not set(b).isdisjoint(s) for a,b in self.reglas)

def cobertura(canales,t=0):
    # V: cada fila debe tener al menos 2t+1 testigos disjuntos.
    if t<0:raise ValueError(t)
    for row in canales:
        row=sorted(set(row))
        if len(row)<=2*t:raise ValueError("Canales insuficientes")
        for group in combinations(row,len(row)-2*t):yield (),group

def refuerzo(bits,historial,B,f):
    """XXXVIII/XLIV. Solo para historia concordante y OR de intervalos."""
    if B<1 or f<0 or any(b not in (0,1) for b in bits):raise ValueError()
    debt=[f+1]*len(bits)
    for i,j,z in historial:
        if not (0<=i<j<=len(bits) and j-i<=B and z==int(any(bits[i:j]))):raise ValueError()
        if not z:
            for k in range(i,j):debt[k]-=1
        elif sum(bits[i:j])==1:debt[bits.index(1,i,j)]-=1
    extra=[];dp=[0]
    for i,b in enumerate(bits):
        if b:
            extra.extend([(i,i+1)]*max(0,debt[i]))
            dp=[0]
        else:
            val=max(dp[-1],max(0,debt[i])+dp[max(0,len(dp)-B)])
            j=i+1
            while j<min(len(bits),i+B) and not bits[j]:j+=1
            extra.extend([(i,j)]*(val-dp[-1]))
            dp.append(val)
    return extra

def cadena_cero(w):
    # VII: los monomios de signos libres son linealmente independientes.
    return sorted({j for i,v in enumerate(w,1) if v for j in (i-1,i) if j})

def umbral_cero(z,y,r):
    # XI: entradas con ambos tipos de etiqueta, lista compatible.
    if r<0 or len(z)!=len(y) or set(y)!={0,1}:raise ValueError()
    q=max(v for v,b in zip(z,y) if not b)
    p=min(v for v,b in zip(z,y) if b)
    if q-r>=p+r:raise ValueError("Regla incompatible")
    if r==0: # Extensión sin perturbación, un representante de cada extremo.
        return tuple(sorted((list(z).index(q),list(z).index(p))))
    return tuple(i for i,v in enumerate(z) if q-2*r<v<p+2*r)
