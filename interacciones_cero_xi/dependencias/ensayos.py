from capas import preparar, ejecutar, brecha
from itertools import product, combinations
from pathlib import Path
import random,json,time


def admisible(x, tablas, finales):
    p=0
    for bit,tabla in zip(x,tablas):
        p=tabla[p][bit]
        if p<0:
            return False
    return p in finales


def bruto(x, soporte):
    for k in range(len(x)+1):
        for s in combinations(range(len(x)),k):
            if all(y==x or any(y[i]!=x[i] for i in s) for y in soporte):
                return k


def comprobar(rng):
    casos=palabras=exactos=0
    while casos<250:
        n,w=rng.randint(2,8),rng.randint(2,5)
        tablas=[tuple((rng.randrange(-1,w),rng.randrange(-1,w)) for _ in range(w))
                for _ in range(n)]
        finales={i for i in range(w) if rng.getrandbits(1)}
        soporte=[x for x in product((0,1), repeat=n) if admisible(x,tablas,finales)]
        if len(soporte)<2:
            continue
        ok=preparar(tablas,finales)
        mx=0
        for x in soporte:
            out,c=ejecutar(tablas,ok,x.__getitem__)
            b=bruto(x,soporte)
            assert tuple(out)==x and c-b==brecha(tablas,ok,x)
            mx=max(mx,c-b)
        assert mx==brecha(tablas,ok)
        exactos+=int(mx==0)
        casos+=1; palabras+=len(soporte)
    return dict(tablas=casos,palabras=palabras,prefijo_siempre_optimo=exactos)


def medir(tablas,finales,x):
    t=time.perf_counter()
    ok=preparar(tablas,finales)
    t1=time.perf_counter()
    y,c=ejecutar(tablas,ok,x.__getitem__)
    t2=time.perf_counter()
    assert y==x
    d=brecha(tablas,ok,y)
    t3=time.perf_counter()
    g=brecha(tablas,ok)
    t4=time.perf_counter()
    assert 0<=d<=g
    return dict(n=len(x),consultas=c,minimo=c-d,exceso=d,exceso_maximo_prefijo=g,
                segundos=dict(preparar=t1-t,consultar=t2-t1,minimo=t3-t2,garantia=t4-t3))


if __name__=='__main__':
    rng=random.Random(2312)
    res={'bruto':comprobar(rng)}
    print(res,flush=True)
    # Paridad par de toda una secuencia. Conocer cualquier n-1 posiciones basta.
    n=2**20
    x=bytearray(rng.getrandbits(1) for _ in range(n-1));x.append(sum(x)%2)
    res['paridad_global']=medir([((0,1),(1,0))]*n,{0},x)
    assert res['paridad_global']['exceso_maximo_prefijo']==0
    print(res['paridad_global'],flush=True)
    # Paridad par y prohibición de dos unos seguidos.
    # Estado = 2 * paridad_del_prefijo + ultimo_bit.
    n=2**17
    x=bytearray(n)
    for i in range(n-2):
        x[i]=0 if x[i-1] else rng.getrandbits(1)
    x[-1]=sum(x)%2
    T=((0,3),(0,-1),(2,1),(2,-1))
    res['no_consecutivos_y_paridad']=medir([T]*n,{0,1},x)
    print(res['no_consecutivos_y_paridad'],flush=True)
    Path(__file__).with_name('ensayos.json').write_text(json.dumps(res,indent=2)+'\n')
    # Pares (dato, estado acumulado). El estado nuevo es el resto de
    # la suma de todos los datos hasta el par presente al dividir por dos.
    n=2**20
    x=bytearray(n)
    for i in range(0,n,2):
        x[i]=rng.getrandbits(1)
        x[i+1]=(x[i-1]+x[i])%2
    res['prefijo_conectado']=medir([((0,1),(1,0)),((0,-1),(-1,1))]*(n//2),{0,1},x)
    assert res['prefijo_conectado']['exceso_maximo_prefijo']==0
    print(res['prefijo_conectado'],flush=True)
    Path(__file__).with_name('ensayos.json').write_text(json.dumps(res,indent=2)+'\n')
