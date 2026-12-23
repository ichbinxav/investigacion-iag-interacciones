from comun import *
for nom in ('selector','documentos'):
    ad=B.app(nom); D,E=B.reparto(nom,ad); n=len(D); print(nom,n,'tope todo',topes(n,.02),'tope 45%',topes(int(.45*n),.02),'45% y delta/3',topes(int(.45*n),.02,.05/3))
    if nom=='selector':
        P=[ad.pre(i) for i in D]; C=np.array([p[1] for p in P]); F=np.array([[not p[2]<=u for u in p[0]] for p in P])
        print('coste',C.mean(0).round(1)); print('fallos',F.sum(0)); k=(~F).argmax(1); print('oráculo tamaño',C[np.arange(n),k].mean())
        so=np.array([sum(ad.R[i]['ts'][j][q] for j,q in p[2])+sum(ad.R[i]['tt'][j] for j in {j for j,_ in p[2]}) for i,p in zip(D,P)]); print('solo evidencia',so.mean())
        print([ (np.diff(C,axis=1)[:,j]==0).mean().round(3) for j in range(6)])
    else:
        P=[ad.pre(i) for i in D]; print('solo evidencia (docs)',np.mean([sum(p[2][j] for j in p[3]) for p in P]),'n docs evid',np.bincount([len(p[3]) for p in P]))
        for a in ('enlace','siguiente'):
            c=[]
            for i in D:
                e=ad.inicio(i); t=0
                while ad.fallo(e): 
                    t+=dict(ad.acciones(e))[a]; e=ad.aplica(e,a)
                c.append(t)
            print('oráculo parar, orden',a,np.mean(c))
        pr=[ad.R[i]['prior'] for i in D]; print('prior docs',np.bincount([len(x) for x in pr]),'fallos',sum(not set(ad.R[i]['hace'])<=set(ad.R[i]['prior']) for i in D),'coste',np.mean([sum(ad.R[i]['tok'][j] for j in ad.R[i]['prior']) for i in D]))
