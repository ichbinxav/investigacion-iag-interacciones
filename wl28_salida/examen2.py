"""Examen v2: 240 articulos en los seis idiomas calibrados y 100 textos de fuera (frances, aleman, japones, ruso y codigo)."""
import json,pickle,numpy as np
us={(x['idioma'],x['pageid']) for x in json.load(open('wl27_prueba/nuevos.json'))}; G=[]
for l,p,k in(('en','combinado_05B',40),('es','combinado_05B',40),('zh','combinado_05B',40),*((l,'wl28_salida',40) for l in('ko','ar','hi')),*((l,'wl28_salida',20) for l in('fr','de','ja','ru','codigo'))): G+=pickle.load(open(f'{p}/examen.{l}.pkl','rb'))[:k]
t=np.array([x['ids'][:513] for x in G]); assert t.shape==(340,513) and not any((x['idioma'],x['pageid']) in us for x in G) and len({(x['idioma'],x['sha256']) for x in G})==340 and len({tuple(r[1:]) for r in t})==340
# casi duplicados: parejas del mismo idioma que comparten mas del 20 % de sus secuencias de 8 palabras; cada grupo cuenta como un documento al remuestrear
S=[{tuple(r[i:i+8]) for i in range(506)} for r in t]; C=np.load('wl28_salida/calib.npy'); SC=set().union(*({tuple(r[i:i+8]) for i in range(506)} for r in C)); print('mayor parecido con calibracion %.2f'%max(len(s&SC)/len(s) for s in S)); g=list(range(340))
def r_(i):
    while g[i]!=i: i=g[i]
    return i
for i in range(340):
    for j in range(i):
        if G[i]['idioma']==G[j]['idioma'] and len(S[i]&S[j])>.2*min(len(S[i]),len(S[j])): g[r_(i)]=r_(j)
g=[r_(i) for i in range(340)]; print('grupos',len(set(g)),'de 340'); np.save('wl28_salida/examen.npy',t.astype('i8')); json.dump([dict(grupo=g[i],**{k:x[k] for k in('idioma','pageid','titulo','sha256')}) for i,x in enumerate(G)],open('wl28_salida/examen.json','w'),ensure_ascii=False)
