# Reconstruye la regla que fija numero de grupos (m) y tamano de grupo (s) en la tabla interacciones33.csv.
# Usa las cuatro fuentes que se regeneran desde muestras publicas (receta en la matriz, filas XXIX).
import csv,os,math,json,numpy as np,sklearn,matplotlib
from PIL import Image
n=128;R='../../../interacciones_recuperadas/cf59c882c870_interacciones33.csv'
T={}
for r in csv.DictReader(open(R)):T.setdefault(r['source'],[]).append([int(r[k]) for k in('block','initial','DD_errors','SCOMP_errors','exact_calls','exact_volume')])
sk=os.path.dirname(sklearn.__file__)+'/datasets/images/';mp=matplotlib.get_data_path()+'/sample_data/'
def rojo(f):return np.asarray(Image.open(sk+f))[...,0].ravel()>=245
S={'china':rojo('china.jpg'),'flower':rojo('flower.jpg')}
z=np.load(mp+'jacksboro_fault_dem.npz');S['jacksboro_fault_dem']=z['elevation'].ravel()>=900
z=np.load(mp+'topobathy.npz');S['topobathy']=z['topo'].ravel()>=1000
def regla(cum,t):
    k=min((1+cum)/(1+t),.12*n)
    return max(8,math.ceil(1.5*k*math.log2(n/max(k,1)))),min(n,round(math.log(2)*n/k))
sal={}
if __name__=='__main__':
    for f,x in S.items():
        N=len(x)//n;P=x[:N*n].reshape(N,n).sum(1);t=T[f]
        cum=0;okm=oks=okv=0;mal=[]
        for i,r in enumerate(t):
            m,s=regla(cum,i);dv=r[5]-(r[4]-r[1])
            okm+=m==r[1];oks+=m*s==dv
            if (m!=r[1] or m*s!=dv) and len(mal)<4:mal.append((i,cum,m,s,r[1],dv/r[1]))
            cum+=int(P[i])
        sal[f]=dict(bloques_tabla=len(t),bloques_regenerados=N,positivos=int(P.sum()),aciertos_m=okm,aciertos_volumen=oks,ejemplos_mal=mal)
        print(f,sal[f],flush=True)
    json.dump(sal,open('xxxiii_regla.json','w'),indent=1)
