import json,numpy as np
from simula import ronda,coste,L,H,T
r=np.random.default_rng(1); mal=0
# 1. bola: justo por dentro nunca cambia, justo por fuera existe un cambio
for _ in range(2000):
    V,d=5,4; W=r.normal(size=(V,d)); h=r.normal(size=d); s=W@h; i=s.argmax(); D=W[i]-W; n=np.linalg.norm(D,axis=1); n[i]=1; q=(D@h)/n; q[i]=np.inf; j=q.argmin(); R=q[j]
    u=r.normal(size=(200,d)); u*=R*.9999/np.linalg.norm(u,axis=1)[:,None]; mal+=int(((h+u)@W.T).argmax(1).tolist()!=[i]*200)
    mal+=int((W@(h-R*1.0001*D[j]/n[j])).argmax()==i)
print('bola, fallos en 2000 casos:',mal)
# 2. mejor cota posible sabiendo norma y casilla a la vez, frente a la cota de norma
ra=[]
for _ in range(300):
    g=256; h=np.abs(r.normal(size=g)); E=r.uniform(-.5,.5,g); e=np.linalg.norm(E); a,b=0,1e3
    for _ in range(80):
        m=(a+b)/2; a,b=(m,b) if np.linalg.norm(np.minimum(.5,m*h))<e else (a,m)
    ra.append((np.minimum(.5,a*h)@h)/(e*np.linalg.norm(h)))
print('cota optima / cota de norma: media %.4f, minimo %.4f'%(np.mean(ra),min(ra)))
# 3. umbral: con supervivencias decrecientes, compensa algun k si y solo si S1>c
mal=0
for _ in range(20000):
    S=np.sort(r.random(12))[::-1]; c=r.random(); k=np.arange(1,13); mal+=int(((1+k*c)/(1+S.cumsum())<1).any()!=(S[0]>c))
print('umbral, fallos en 20000:',mal)
# 4. eleccion completa (bits y k) solo con las 6 primeras
for ref in ('16','8','4'):
    d=json.load(open(f'medida_{ref}.json'))['aciertos']; B=16 if ref=='16' else int(ref)+.5
    C=lambda n:((int(n[5:])*L+H)/T) if n[0]=='c' else (int(n[4:])+.5)/B
    n,k=min(((n,k) for n in d if C(n)<1 for k in range(13)),key=lambda z:coste(d[z[0]][:6],z[1],C(z[0]))[0])
    c=C(n); e,p=coste(d[n][6:],k,c); rr=p/(k+1); f=lambda g:rr*(k+1+k*g)
    print('ref',ref,n,'k',k,'ahorro dev %.3f examen %.3f'%(1-coste(d[n][:6],k,c)[0],1-e),'calculo x%.2f a x%.2f'%(f(c),f(1)),'parte de memoria minima %.2f a %.2f'%tuple((f(g)-1)/(f(g)-e) if e<1 else np.nan for g in(c,1)))
for n,L_,kv,H_,l in(('0,5B',L,2*896*128,H,24),('7B',233046016,2*3584*512,152064*3584,28)): print(n,'techo de calculo evitable por palabra %.4f; peticion %.4f'%((L_-kv+H_)/(l*L_+H_),(L_-kv)/(l*L_)))
