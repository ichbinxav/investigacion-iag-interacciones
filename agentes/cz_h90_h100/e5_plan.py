"""E5: H90 planificacion con dependencia triple no prevista. python e5.py RUTA_H90"""
import sys,random
sys.path.insert(0,sys.argv[1])
from agent import world,Meter,discover,apply
from itertools import product
print('consultas activas / cota inferior n^2 por accion')
for kind,n,d in [('ind',7,3),('ind',5,4),('pairs',4,4),('chain',4,4)]:
    q=f=0;lb=0;rb=0
    for s in range(710000,710030):
        st,_,m=world(s,n,d,kind);a=Meter(st);discover(a,n,d,m);b=Meter(st);discover(b,n,d,m,False);q+=len(a.log);f+=len(b.log);lb+=m*n*n
        c=Meter(st,1+s%(2*a.calls),True);discover(c,n,d,m);rb+=c.calls
    print(kind,n,d,'activo',q,'uno a uno',f,'cota',lb,'exceso sobre la cota %.1f %%'%(100*(q/lb-1)),'robusto',rb)
rng=random.Random(7700000);W=100;res={k:0 for k in (0,1,2,4,8,16)};err=0;wrong=[]
for s in range(W):
    n,d=4,4;st,_,m=world(7700000+s,n,d,'ind')
    gates=[]
    for _ in range(4):
        i,j,k=rng.sample(range(d),3);gates.append((i,j,k,rng.randrange(1,n),rng.randrange(1,n),rng.randrange(1,n)))
    def act(x,a):
        if a<m:return st(x,a)
        i,j,k,b,e,c=gates[a-m]
        return x[:i]+(c,)+x[i+1:] if x[j]==b and x[k]==e else x
    # puerta doble visible: accion con efecto base mas excepcion doble
    def act2(x,a):
        if a<m:return st(x,a)
        i,j,k,b,e,c=gates[a-m];y=(x[i]+1)%n
        if x[j]==b and x[k]==e:y=(x[i]+c+1)%n if c!=0 else y
        return x[:i]+(y,)+x[i+1:]
    try:r=discover(Meter(act2),n,d,m+4)
    except ValueError:err+=1;continue
    S=list(product(range(n),repeat=d));bad={(x,a) for a in range(m+4) for x in S if apply(r[a],x)!=act2(x,a)}
    if not bad:continue
    wrong.append(100*len(bad)/(len(S)*4))
    first=99
    for t in range(1,17):
        if any((rng.choice(S),a) in bad for a in range(m+4)):first=t;break
    for k in res:res[k]+=first>k
print('regla triple: mundos',W,'avisa por si solo',err,'falso en silencio segun estados extra por accion',res,'transiciones de las acciones afectadas mal predichas: media %.1f %%'%(sum(wrong)/max(1,len(wrong))))
