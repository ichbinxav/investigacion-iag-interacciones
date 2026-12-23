# Que propiedades locales se cumplen? (todas las cadenas) desperdicio por bloque de w+1 terminado en j segun el tipo de posicion
import sys,itertools
def corre(x,w,k):
    n=len(x);m=w-k+1;q=[0]*n;s1=[0]*n;t=[0]*n;ev=[]
    for s in range(n-w+1):
        u=sum(q[i] and x[i] for i in range(s,s+w));z=sum(q[i] and not x[i] for i in range(s,s+w));i=s+w-1;L=[]
        while u<k and z<m:
            if not q[i]:
                q[i]=1;t[i]=s;L.append(i)
                if x[i]:u+=1
                else:z+=1
            i-=1
        sg=int(sum(x[s:s+w])>=k);need=k if sg else m
        h=sum(1 for i in range(s,s+w) if s1[i] and x[i]==sg);new=[]
        for i in range(s+w-1,s-1,-1):
            if h>=need:break
            if not s1[i] and q[i] and x[i]==sg:s1[i]=1;h+=1;new.append(i)
        ev.append((s,sg,L,new))
    return q,s1,t,ev
if __name__=='__main__':
    w,k,n=map(int,sys.argv[1].split());m=w-k+1;d=max(k,m)-1
    # Prueba A: algun bloque de w+1 seguidas con mas de d desperdicios finales?
    from collections import Counter
    C=Counter();ej={}
    for x in itertools.product((0,1),repeat=n):
        q,s1,t,ev=corre(x,w,k);W=[q[i]-s1[i] for i in range(n)]
        for j in range(w,n):
            b=sum(W[j-w:j+1])
            if b>d:
                key=('W_j=%d W_ini=%d'%(W[j],W[j-w]),'exc%d'%(b-d));C[key]+=1
                ej.setdefault(key,(''.join(map(str,x)),''.join('.w'[W[i]] if q[i] else 'o' for i in range(n)),j))
    print(w,k,n,'d',d)
    for a,b in C.items():print('  ',a,b,ej[a])
