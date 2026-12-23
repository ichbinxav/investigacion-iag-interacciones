"""32 palabras certifican una regla local que puede ser DISTINTA en cada posicion (minimo exacto: cada palabra da un solo patron por posicion)."""
W=[]
for s in range(32):
    b=[s>>i&1 for i in range(5)]
    while len(b)<20:b.append(b[-5]^b[-3])   # x^5+x^2+1
    W.append(sum(v<<i for i,v in enumerate(b)))
print('palabras',len(set(W)),'cada una de las 16 posiciones ve los 32 patrones:',all(len({w>>i&31 for w in W})==32 for i in range(16)));print(W)
