"""34: pasar una pieza comprobada de un lenguaje a otro. f: pieza del maestro. propone(S): candidatos del alumno que cuadran con
los ejemplos S, del mas corto al mas largo. puntos: entradas acordadas. Devuelve (pieza del alumno o None, ejemplos usados)."""
import hashlib
def sello(g,puntos,sal=b'34'):
    try: return hashlib.blake2b(repr([g(x) for x in puntos]).encode(),digest_size=8,key=sal).digest()
    except Exception: return None
def transmite(f,propone,puntos,S=(),tope=40):
    s=sello(f,puntos); S={x:f(x) for x in S}
    for _ in range(tope):
        C=list(propone(S))
        for g in C:
            if sello(g,puntos)==s: return g,S            # el sello decide: no hace falta gastar un ejemplo por rival
        if not C: return None,S                          # el alumno no tiene con que escribirla, y lo sabe
        x=next((x for x in puntos if C[0](x)!=f(x)),None)
        if x is None: return None,S
        S[x]=f(x)
    return None,S
if __name__=='__main__':
    # alumno: a*x+b mod 16 con 0-2 parches, 8 candidatos como en CONTRATO.md; maestro: funciones de otro estilo
    X=range(16)
    def alumno(S):
        out=[]
        for a in X:
            for b in X:
                p={x:y for x,y in S.items() if (a*x+b)%16!=y}
                if len(p)<=2: out.append((8+8*len(p),a,b,p))
        return [(lambda x,a=a,b=b,p=p:p.get(x,(a*x+b)%16)) for _,a,b,p in sorted(out,key=lambda t:t[:3])[:8]]
    casos={'(x<<1)^1':lambda x:((x<<1)^1)&15,'~x':lambda x:~x&15,'x salvo en 5':lambda x:0 if x==5 else x,
           'x salvo en 5 y 9':lambda x:0 if x in(5,9) else x,'x^3':lambda x:x^3,'x*x':lambda x:x*x%16}
    for n,f in casos.items():
        g,S=transmite(f,alumno,X); print(f'{n:18s} ejemplos {len(S):2d}', 'aprendida, igual en todo: '+str(all(g(x)==f(x) for x in X)) if g else 'NO la puede escribir (avisa)')
