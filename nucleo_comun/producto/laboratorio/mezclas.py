"""Mezclas de muestras: coste exacto por muestra, cota inferior y simulación. Sin error de ensayo."""
import json, math, random
def h(p): return -p*math.log2(p)-(1-p)*math.log2(1-p)
def cota(p,g): return max(h(p), p+(1-p)/g)
def dorf(p,g): return min([(1.,1)]+[(1/s+1-(1-p)**s,s) for s in range(2,g+1)])
def tres(p,g):
    q=1-p; m=(1.,1,1)
    for a in range(2,g+1):            # mezcla de a = k grupos de b
        for b in range(2,a):
            if a%b==0: m=min(m,(1/a+(1-q**a)/b+(1-q**b),a,b))
    return m
def encajado(p,g):
    """Óptimo entre los encajados: si una mezcla sale positiva, la siguiente es parte de ella."""
    q=1-p
    def valor(L):
        H=[0,-L]; X=[0,0]             # H[m]: coste relativo con una mezcla positiva de m
        for m in range(2,g+1):
            Pm=1-q**m; mej=None
            for x in range(1,m):
                p1=(1-q**x)/Pm
                v=1+(1-p1)*(H[m-x]-L*x)+p1*H[x]
                if mej is None or v<mej[0]: mej=(v,x)
            H.append(mej[0]); X.append(mej[1])
        f=min((1-q**s*L*s+(1-q**s)*H[s],s) for s in range(1,g+1))
        return f[0],f[1],X
    a,b=0.,1.0000001
    for _ in range(50):
        c=(a+b)/2
        if valor(c)[0]>0: a=c
        else: b=c
    _,s,X=valor(b); return b,s,X
def simula(p,s,X,n,seed):
    r=random.Random(seed); z=[r.random()<p for _ in range(n)]; res=[None]*n; T=0; i=0; bloques=[]
    while i<n:
        m=min(s,n-i); T+=1; t=1; j0=i
        if not any(z[i:i+m]):
            res[i:i+m]=[False]*m; i+=m
        else:
            while m>1:
                x=X[m]; T+=1; t+=1
                if any(z[i:i+x]): m=x
                else: res[i:i+x]=[False]*x; i+=x; m-=x
            res[i]=True; i+=1
        bloques.append((t,i-j0))
    k=len(bloques); L=T/n; ee=math.sqrt(sum((t-L*u)**2 for t,u in bloques))/n
    return L,ee,sum(a!=b for a,b in zip(res,z)),max(t for t,_ in bloques)
def certificado_min(z,g): return sum(z)+math.ceil((len(z)-sum(z))/g)
def fuerza_bruta():
    """Mínimo de ensayos que certifica cada caso, por búsqueda, para n<=4."""
    from itertools import combinations,product
    ok=0
    for n in range(1,5):
        for g in range(1,n+1):
            pools=[m for m in range(1,2**n) if bin(m).count('1')<=g]
            for z in range(2**n):
                for k in range(0,n+1):
                    if any(all(any(bool(m&z)!=bool(m&y) for m in c) for y in range(2**n) if y!=z) for c in combinations(pools,k)): break
                assert k==certificado_min([z>>i&1 for i in range(n)],g),(n,g,z,k); ok+=1
    return ok
if __name__=='__main__':
    sal={'casos_certificado_ok':fuerza_bruta(),'tabla':[],'p_mal_estimada':[]}
    for g in (8,16,32):
        for p in (.001,.005,.01,.02,.05,.1,.2,.3):
            d,t=dorf(p,g),tres(p,g); e,s,X=encajado(p,g); L=cota(p,g)
            f=dict(g=g,p=p,cota=L,dorfman=d,tres=t,encajado=e,tam=s)
            if g==16: f['sim']=simula(p,s,X,100000,7)
            sal['tabla'].append(f); print(g,p,*(round(v,4) for v in (L,d[0],t[0],e)),d[1],t[1:],s,'ahorro/mejor 1-2-3 fases %.1f%%'%(100*(1-e/min(d[0],t[0]))),'sobre cota %.1f%%'%(100*(e/L-1)),f.get('sim'))
    for pe in (.005,.01,.02):
        s=dorf(pe,32)[1]
        for pr in (.01,.05,.1,.2,.4):
            v=1/s+1-(1-pr)**s; sal['p_mal_estimada'].append((pe,s,pr,v)); print('estimada',pe,'tam',s,'real',pr,round(v,3))
    json.dump(sal,open('mezclas.json','w'),indent=1)
