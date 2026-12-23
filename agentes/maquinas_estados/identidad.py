"""¿La lista de pruebas del certificado compacto es la de HSI? Codigo literal (agenda) contra HSI de libro escrito aparte:
V . A^{<=k+1} . H_q con k=N-m, incluidas las aristas del arbol; las letras son las llamadas (etiqueta,hueco)."""
import sys,pathlib,json
from itertools import combinations
A=pathlib.Path(__file__).parent;sys.path[:0]=[str(A),str(A/'original')]
import mundos
from comun import *
from inquire import access
from compact import agenda,suite,maximal
from estandar import banco
def hsi_libro(p,N,V,H):
    k=N-len(p);T=set()
    for q0,c in enumerate(V):
        capa={(tuple(a for a,_ in c),q0)}
        for d in range(k+2):
            sig=set()
            for u,q in capa:
                T|={u+h for h in H[q]}
                if d<=k:
                    for a,r in enumerate(p[q]):
                        ll=[ord(x)-65 for x in r if x!='x']
                        sig|={(u+(a,),b) for b in ll}
                        if not ll:T.add(u+(a,0))   # salida de una transicion sin destino
            capa=sig
    return T
ig=n=arm=0;tot=0
for fam in mundos.CFG:
    for p in mundos.lote(fam,900001,40):
        p=minimiza(p);reps,edges=access(p);extra=list(banco(p,[])[2].values());ids=[[tuple(w) for w in v] for v in suite(p,extra)];n+=1
        a=set(maximal(agenda(p,reps,edges,ids,7-len(p))));tot+=len(a)
        ig+=a==set(maximal(hsi_libro(p,7,reps,ids)))
        arm+=all(any(salida(p,w,a)!=salida(p,w,b) for w in set(ids[a])&set(ids[b])) for a,b in combinations(range(len(p)),2))
print(json.dumps(dict(modelos=n,listas_identicas=ig,identificadores_armonizados=arm,palabras=tot)))
