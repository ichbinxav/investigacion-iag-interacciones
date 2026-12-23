"""A POSTERIORI. Rival en linea sencillo para el campo: tras el patron de 3 por cruz, leer siempre la celda
que toca mas cruces sin decidir (desempate: cruces a falta de un solo voto). Mismas semillas que cota_campo.py."""
import sys,csv
import numpy as np
sys.path.insert(0,sys.argv[1])
from field import world,plant,Policy
from spatial import grid,design,order_mask
L=24;w=grid(L);near=[1,3,4,5,7]
pol=Policy([plant(x,'local') for x in range(512)],186);mask=sorted(order_mask(L,design(L,pol)[-1]))
C=np.array([[v[i] for i in near] for v in w]);inv=[[] for _ in range(576)]
for r,c in enumerate(C):
    for k in c:inv[k].append(r)
res={}
for kind in('sparse','fair','dense','blocks'):
  for ini in('patron','vacio'):
    tot=0
    for seed in range(23000,23012):
        x=np.array(world(seed,kind));n1=np.zeros(576,int);n0=np.zeros(576,int);read=np.zeros(576,bool)
        def lee(k):
            read[k]=True
            for r in inv[k]:
                if x[k]:n1[r]+=1
                else:n0[r]+=1
        if ini=='patron':
            for k in mask:lee(k)
        while True:
            op=(n1<3)&(n0<3)
            if not op.any():break
            peso=op*(1+.5*((n1==2)|(n0==2)));sc=np.array([sum(peso[r] for r in inv[k]) if not read[k] else -1 for k in range(576)])
            lee(int(sc.argmax()))
        true=(x[C].sum(1)>=3);assert np.all((n1>=3)==true);tot+=read.sum()
    res[kind,ini]=int(tot);print(kind,ini,tot,f'ahorro {100*(1-tot/6912):.2f}%')
