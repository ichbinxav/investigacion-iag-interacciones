import sys; sys.argv=['x']; from libre import *
p=np.random.default_rng(0).permutation(len(X)); mod,pol,ex=p[:500],p[500:1400],p[1400:]; mo=A.Modelo(X[mod],y[mod]); ref=mo.puntua(X[mod],A.TODO).argmax(1)//mo.k; ad=A.Digitos(mo,X,A.orden_fijo(mo,X[mod],ref))
P=N.aprende(ad,pol.tolist(),.05,semilla=0); c=[];f=[]; ac={}
for i in ex:
    e=(int(i),0);k=0;g=0
    while True:
        a=P.decide(N.Nodo(ad,e,k,g,False))
        if a is None: break
        g+=dict(ad.acciones(e))[a]; e=ad.aplica(e,a); k+=1; ac[a]=ac.get(a,0)+1
    c.append(g); f.append(ad.fallo(e))
print('semilla 0',P.d['tipo'],np.mean(c),np.mean(f),ac)
