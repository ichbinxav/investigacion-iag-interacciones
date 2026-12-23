# XXXV: mismos datos, mismo corte (primer tercio ajusta, resto examen). Anade los rivales que faltaban: Dorfman y division con tamano segun el ultimo bit.
import csv,itertools,sys
from pathlib import Path
D=Path(sys.argv[1]);solo=sys.argv[2].split(',') if len(sys.argv)>2 else None
def coste(x,met,p):     # p=(tamano si el ultimo bit fue 0, si fue 1); cuenta de lecturas identica a prueba.py
    n=len(x);S=[0]
    for v in x:S.append(S[-1]+v)
    i=c=u=0
    def split(a,b,sab):
        r=0
        if not sab:
            r=1
            if S[b]==S[a]:return r
        if b-a==1:return r
        m=(a+b)//2;r+=split(a,m,False);return r+split(m,b,S[m]==S[a])
    while i<n:
        j=min(n,i+p[u])
        if met=='split':c+=split(i,j,False);i=j;u=x[i-1];continue
        c+=1
        if S[j]==S[i]:i=j;u=0;continue
        if met=='dorf':
            if j-i>1:c+=j-i
            i=j;u=x[i-1];continue
        while j-i>1:
            m=(i+j)//2;c+=1
            if S[m]>S[i]:j=m
            else:i=m
        i+=1;u=1
    return c
out=[]
for f in sorted(D.glob('*.csv')):
    if solo and f.stem not in solo:continue
    a=[float(r[-1]) for r in list(csv.reader(f.open()))[1:]];t=len(a)//3;h=sorted(a[:t])[int(t*.95)];z=[int(v>h) for v in a];tr,x=z[:t],z[t:]
    fila=[f.stem,len(x)];aj=[]
    for met in('dorf','split','first'):
        b=min(range(1,17),key=lambda b:coste(tr,met,(b,b)));p=min(itertools.product(range(1,17),repeat=2),key=lambda p:coste(tr,met,p))
        fila+=[coste(x,met,(b,b)),coste(x,met,p)];aj+=[(coste(tr,met,(b,b)),fila[-2]),(coste(tr,met,p),fila[-1])]
    rival=[aj[i] for i in(0,1,2,3,4)]           # todo menos el metodo propuesto (first con dos tamanos)
    fila+=[min(rival)[1],min(r[1] for r in rival)];print(*fila,sep=',',flush=True)
