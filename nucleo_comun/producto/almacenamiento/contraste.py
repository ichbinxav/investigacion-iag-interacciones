# Contraste simulacion-exacto SIN reponer tras perder (hipotesis de exacto.py): cuenta entradas en perdida.
import re,json,math,prueba,exacto
src=open("prueba.py").read().split("def razon")[0]
src=src.replace("L=np.unique(idx//n); L=L[cnt[L]>=r]","L,c=np.unique(idx//n,return_counts=True); L=L[(cnt[L]>=r)&(cnt[L]-c<r)]").replace("M[L]=False; cnt[L]=0; m=t>=cal","m=t>=cal")
g={}; exec(src,g); out=[]
for nom,n,k,lam,P,ns in [("4+1",5,4,.03,30,3),("3 copias",3,1,.09,30,6),("4+2",6,4,.05,30,4),("10+4",14,10,.06,28,3)]:
    a=b=0
    for s in range(201,201+ns):
        a+=g["sim"](n,k,lam*28/P,"A",P,s)[0]; b+=g["sim"](n,k,lam*28/P,"B",P,s)[0]
    ex=exacto.tasa(n,k,lam,1,"B")/exacto.tasa(n,k,lam,1,"A"); esp=exacto.tasa(n,k,lam,1,"A")*60000*24*ns*28/P  # el simulador mide per*28 ranuras, no per*P
    o=dict(caso=nom,sim=prueba.razon(a,b),exacto=round(float(ex),4),A_sim=a,A_exacto=round(float(esp)),B_sim=b,B_exacto=round(float(esp*ex)));out.append(o);print(o,flush=True)
json.dump(out,open("contraste.json","w"))
