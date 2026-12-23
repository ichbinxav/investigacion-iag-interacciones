import json
from fractions import Fraction as F
d={0:(F(0),F(1)),1:(F(0),F(2))};d1={}
for k in (2,3,4,5,6,7):
    j=json.load(open(f'juego_k{k}_g1.json'));d[k]=(F(j['N']),F(j['D']))
# maximizar (sum N)/(sum D -1) con sum(k+1)=129: Dinkelbach + mochila
lam=F(0)
for _ in range(20):
    best={0:(F(0),())}
    for m in range(1,130):
        best[m]=max(((best[m-k-1][0]+N-lam*D,best[m-k-1][1]+(k,)) for k,(N,D) in d.items() if m>=k+1),key=lambda t:t[0])
    b=best[129][1];new=sum(d[k][0] for k in b)/(sum(d[k][1] for k in b)-1)
    if new<=lam:break
    lam=new
print('bloques',{k:b.count(k) for k in set(b)},'A_128 >=',float(lam),lam>F(42,100))
for q in range(1,13):print('f',q-1,'sobrecoste minimo %',round(float(100*lam/q),3),'XLIV',round(100*2055/5301/q,3))
