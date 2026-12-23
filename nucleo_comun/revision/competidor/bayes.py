"""Votos: parar cuando la probabilidad a posteriori de que el líder no sea el ganador del panel baja de un umbral. Sin tope de votos."""
from comun import *
TB=40
class Bayes:
    def __init__(s,tipo='confusion',a=5.): s.tipo,s.a=tipo,a
    def fit(s,ad,tren):
        Cn=np.array([np.bincount(ad.v[i],minlength=10) for i in tren],float); w=Cn.argmax(1); s.pi=np.log(np.bincount(w,minlength=10)/len(w)); s.ad=ad
        M=np.stack([Cn[w==z].sum(0) for z in range(10)])+1; s.M=np.log(M/M.sum(1,keepdims=True)); m=np.exp(s.M)
        s.P=np.log((Cn+s.a*m[w])/(Cn.sum(1,keepdims=True)+s.a)); s.H=np.eye(10)[w]; return s
    def error(s,casos):                            # probabilidad de error y fallo real tras 1..TB votos
        n=len(casos); R=np.zeros((n,TB)); F=np.zeros((n,TB)); U=np.array([len(s.ad.v[i]) for i in casos]); C=np.zeros((n,10)); r=np.arange(n)
        V=np.array([np.pad(s.ad.v[i][:TB],(0,max(0,TB-len(s.ad.v[i]))),constant_values=0) for i in casos]); G=np.zeros((n,10),bool)
        for q,i in enumerate(casos): G[q,s.ad.gana[i]]=True
        for t in range(TB):
            C[r,V[:,t]]+=1; l=C.argmax(1)
            if s.tipo=='confusion': q=C@s.M.T+s.pi; q=np.exp(q-q.max(1,keepdims=True)); q/=q.sum(1,keepdims=True)
            else: z=C@s.P.T; z-=z.max(1,keepdims=True); z=np.exp(z); q=z@s.H; q/=q.sum(1,keepdims=True)
            R[:,t]=1-q[r,l]; F[:,t]=~G[r,l]
        return R,F,U
def para(E,tau):
    R,F,U=E; st=R<=tau; st[:,-1]=True; t=st.argmax(1); return t+1.,F[np.arange(len(t)),t]
