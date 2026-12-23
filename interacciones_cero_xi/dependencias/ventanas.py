"""Reordenación sin aprendizaje y minimax del exceso para OR de grupos de cuatro."""
from pathlib import Path
import numpy as np
from electricidad import auditar
import sys,zipfile,io,json


def estructura(h):
    n=len(h)+1
    cero=np.zeros(n,bool)
    cero[:-1]|=~h; cero[1:]|=~h
    ancla=np.zeros(n,bool)
    ancla[:-1]|=cero[1:];ancla[1:]|=cero[:-1]
    ancla&=~cero
    libre=~(cero|ancla)
    cortes=np.diff(np.r_[False,libre,False].astype(int))
    largos=np.flatnonzero(cortes==-1)-np.flatnonzero(cortes==1)
    return cero,ancla,libre,int(ancla.sum()+(2*largos//3).sum())


def politica(h,read,modo):
    cero,ancla,libre,cota=estructura(h)
    n=len(cero);datos=bytearray(4*n)
    pendientes=set(np.flatnonzero(~cero).tolist())
    esta_cero=bytearray(cero.astype('u1').tobytes())
    coste=0
    def pedir(i):
        nonlocal coste
        datos[i]=read(i)
        coste+=1
    if modo!='cronologico':
        # Interiores primero, se dejan los extremos para poder inferirlos.
        for j in sorted(pendientes):
            pedir(4*j+1);pedir(4*j+2)
    def indicio(j,dir):
        k=j+dir
        if not 0<=k<n or esta_cero[k]:return 0
        if k not in pendientes:return 8*datos[4*k+(3 if dir<0 else 0)]
        a=datos[4*k+1];b=datos[4*k+2]
        return 2*int(ancla[k])+((a+4*b) if dir<0 else (4*a+b))
    def clave(j):
        a,b=indicio(j,-1),indicio(j,1)
        if modo=='central':
            return (int(ancla[j]),abs(a-b),max(a,b),j)
        if modo in ('soporte','simetrico'):
            return (0 if datos[4*j+1] or datos[4*j+2] else 1,int(ancla[j]),abs(a-b),max(a,b),j)
        return (j,)
    for j in sorted(pendientes,key=clave):
        v=4*j
        if modo=='cronologico':
            pedir(v);pedir(v+1);pedir(v+2);ultimo=v+3
        else:
            ultimo=v if indicio(j,-1)>indicio(j,1) or (modo=='simetrico' and indicio(j,-1)==indicio(j,1)) else v+3
            pedir(2*v+3-ultimo)
        obligado=(j>0 and esta_cero[j-1]) or (j+1<n and esta_cero[j+1])
        if obligado and not any(datos[v:v+4]):
            datos[ultimo]=1
        else:pedir(ultimo)
        esta_cero[j]=int(not any(datos[v:v+4]))
        pendientes.remove(j)
    return datos,coste,cota


if __name__=='__main__':
    ruta=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[2]/'archivo_historico/originales/Interacciones_IX.zip'
    with zipfile.ZipFile(ruta) as z:
        a=np.load(io.BytesIO(z.read('potencia.npy')))
    x=a[a>=0]>=3000
    entrada=x.astype('u1').tobytes()
    g=x.reshape(-1,4).any(1)
    h=g[:-1]|g[1:]
    opt=auditar(x,h)
    r={'minimo':opt}
    for modo in ['cronologico','extremos','central','soporte','simetrico']:
        v,c,mx=politica(h,entrada.__getitem__,modo)
        assert v==entrada and opt<=c<=opt+mx
        r[modo]=dict(consultas=c,exceso=c-opt,minimax=mx)
    print(r)
    Path(__file__).with_name('ventanas.json').write_text(json.dumps(r,indent=2)+'\n')
