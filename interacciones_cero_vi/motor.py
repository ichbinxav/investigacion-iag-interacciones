"""Clave de ganador (valor,-índice). Dominio independiente por grupo."""
def plan(bounds,read):
    # (mínimo del máximo, máximo del máximo, identidad fija)
    order=sorted(range(len(bounds)),key=lambda i:bounds[i][1],reverse=True)
    opened={};best=None
    for j,g in enumerate(order):
        l,u,fixed=bounds[g]
        if best is not None and best>=u:break
        other=bounds[order[j+1]][1] if j+1<len(order) else None
        if fixed and (best is None or l>=best) and (other is None or l>=other):
            return -l[1],opened,True
        a=read(g)
        assert l<=a<=u
        opened[g]=a
        best=max(opened[g],best) if best is not None else a
    w=max(opened,key=opened.get)
    l,u,fixed=bounds[w]
    # Un rival ya leído supera el suelo o uno sin abrir lo amenaza.
    exact=(not fixed or any(i!=w and opened.get(i,b[1])>l for i,b in enumerate(bounds)))
    return -best[1],opened,exact

def oracle(bounds,actual):
    w=max(range(len(actual)),key=actual.__getitem__)
    l,u,fixed=bounds[w]
    A=1+sum(i!=w and b[1]>actual[w] for i,b in enumerate(bounds))
    if not fixed or any(i!=w and a>l for i,a in enumerate(actual)):return A
    B=sum(i!=w and b[1]>l for i,b in enumerate(bounds))
    return min(A,B)
