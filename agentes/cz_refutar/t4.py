"""4: los 51 casos. salida_i = x_i xor c(estado tras el prefijo). Afin en toda longitud sii c(prefijo) es afin en los bits del prefijo.
Decision exacta: a) ANF hasta 14 bits; b) para cada longitud t se construye el espacio de funciones: c es afin para todo t sii para
todo estado alcanzable a la vez por prefijos u,v de igual longitud, el defecto c(u0)+c(u1) no depende de u (derivada por bit constante a cualquier distancia)."""
import json,sys
rows=json.load(open(sys.argv[1]+'/bijective.json'))['rows']
def anf_ok(m,T=14):
    f=[int(r['0'][1]) for r in m];nx=[(r['0'][0],r['1'][0]) for r in m]
    assert all(int(r['1'][1])==1-int(r['0'][1]) for r in m)
    s=[0]
    for t in range(1,T+1):
        s=[nx[a][b] for a in s for b in (0,1)] # indice: prefijo en binario, primer bit el mas alto
        v=[f[a] for a in s];c0=v[0];ba=[v[1<<k]^c0 for k in range(t)]
        w=[c0]
        for k in range(t):w+= [z^ba[k] for z in w]
        if w!=v:return t
    return None
def exacto(m):
    """derivada: para estados a,b alcanzables a la vez (misma longitud) y seguidos del MISMO sufijo w, D=(f(a0w)^f(a1w))^(f(b0w)^f(b1w)) debe ser 0.
    Basta comparar el estado inicial de cada longitud (prefijo de ceros) con cualquier otro. Se recorren tuplas (a0w,a1w,b0w,b1w)."""
    f=[int(r['0'][1]) for r in m];nx=[(r['0'][0],r['1'][0]) for r in m]
    par={(0,0)};pend=[(0,0)]
    while pend:
        a,b=pend.pop()
        for x in (0,1):
            t=(nx[a][0],nx[b][x])
            if t not in par:par.add(t);pend.append(t)
    vis={(nx[a][0],nx[a][1],nx[b][0],nx[b][1]) for a,b in par};pend=list(vis)
    while pend:
        t=pend.pop()
        if f[t[0]]^f[t[1]]^f[t[2]]^f[t[3]]:return False
        for x in (0,1):
            u=tuple(nx[z][x] for z in t)
            if u not in vis:vis.add(u);pend.append(u)
    return True
A=[r for r in rows if r['witness'] is None];import collections
c=collections.Counter();malos=[]
for r in rows:
    t=anf_ok(r['model']);e=exacto(r['model']);c[(t is None,e)]+=1
    if (t is None)!=e:malos.append(r['seed'])
print('filas',len(rows),'(sin defecto hasta 14 bits, afin exacto):',dict(c),'discrepan',malos)
af=[r for r in rows if exacto(r['model'])]
print('afines siempre',len(af),'estados de esos modelos',collections.Counter(len(r['model']) for r in af))
