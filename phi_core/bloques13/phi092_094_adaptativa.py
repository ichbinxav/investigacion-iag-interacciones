"""PHI-92/94: certificacion adaptativa.
RECONSTRUCCION NUESTRA (dic-2026), NO es el programa original, que no existe.
Documento: 256 estrategias, 400 problemas; consultas 400/249/221 y actualizaciones 102.400/53.553/28.993 (exhaustivo/fijo/adaptativo).
Supuestos MIOS, fijados antes de ejecutar:
 S1 estrategias de umbral 16x16 (variante: matriz al azar). S2 d_k se lee con una consulta; |d_k|<=B_k conocida.
 S3 tres cotas: |d|=B (solo se ignora el signo), ajustada, 3 veces holgada. S4 se para cuando L_ij>0 para todas (o empate seguro).
 S5 adaptativo = leer el k con mayor B_k * (vivas que difieren de la que va ganando).
Rivales: orden al azar; orden FIJO por B; orden FIJO por B*n0*n1 calculado una vez (rival fuerte, sin adaptar nada);
 adaptativo por B*n0*n1 entre vivas (la formula U(k) del documento).
Techo: minimo de consultas de CUALQUIER metodo con certificado, por programacion lineal (demostrado en RESUMEN_B)."""
import numpy as np, sys
from scipy.optimize import linprog
import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from phi088_091_cotas import datos, usa
def cert(A,d,B,modo,g):
    K,n=A.shape; viva=np.arange(K); par=np.zeros(K); sin=np.ones(n,bool); act=0; n1=A.sum(0); j=0; hol=(A!=A[0])@B
    fijo={"azar":g.permutation(n),"B":np.argsort(-B),"B n0 n1":np.argsort(-B*n1*(K-n1))}.get(modo)
    for q in range(n):
        if fijo is not None: k=fijo[q]
        else:
            c1=A[viva].sum(0); w=np.where(A[j],len(viva)-c1,c1) if modo=="adapt lider" else c1*(len(viva)-c1); k=int(np.argmax(np.where(sin,w*B,-1)))
        c=A[viva,k]; par[viva[c]]+=d[k]; hol[viva[c!=A[j,k]]]-=B[k]; sin[k]=False; act+=len(viva); nj=viva[np.argmin(par[viva])]
        if nj!=j: j=nj; hol[viva]=(A[viva][:,sin]!=A[j,sin])@B[sin]
        viva=viva[~(par[viva]-par[j]-hol[viva]>1e-9)]
        if len(viva)==1 or hol[viva].max()<=1e-9: break
    return q+1,act,viva[np.argmin(par[viva])]
def techo(A,d,B):
    """min sum z, 0<=z<=1:  sum_k z_k(|D|B+D d) >= sum_k |D|B  para cada i, D=a_i-a_ganadora"""
    C=A@d; j=C.argmin(); D=A.astype(float)-A[j]; D=D[(D!=0).any(1)]; W=abs(D)*B+D*d
    r=linprog(np.ones(len(d)),A_ub=-W,b_ub=-(abs(D)@B)+1e-9,bounds=(0,1),method="highs"); assert r.status==0; return int(np.ceil(r.fun-1e-6))
if __name__=="__main__":
    print("documento: consultas 400/249/221; actualizaciones 102.400/53.553/28.993"); MOD=("azar","B","B n0 n1","adapt lider","adapt n0n1")
    for estr in ("umbral","al azar"):
        for h,nb in ((0,"|d|=B"),(1,"ajustada"),(3,"3x holgada")):
            R={k:[] for k in MOD}; T=[]
            for s in range(12):
                g=np.random.default_rng(920+s); x,y,d,B=datos(g,400); Bc=B*h if h else abs(d); A=usa(x,y) if estr=="umbral" else g.random((256,400))<.5; C=A@d
                for k in MOD: q,a,w=cert(A,d,Bc,k,np.random.default_rng(s)); assert C[w]<=C.min()+1e-6; R[k].append((q,a))
                T.append(techo(A,d,Bc))
            f=np.array(R["B n0 n1"])[:,0]; a=np.array(R["adapt lider"])[:,0]; print(f"{estr}, cota {nb}: techo de cualquier metodo certificado >= {np.mean(T):.0f} consultas; adaptativo gana al fijo fuerte en {(a<f).sum()} de 12, {100*(1-a.mean()/f.mean()):.1f} % menos")
            for k,v in R.items(): v=np.array(v); print(f"    {k:12s} consultas {v[:,0].mean():4.0f} [{v[:,0].min()}-{v[:,0].max()}]  actualizaciones {v[:,1].mean():7,.0f}",flush=True)
