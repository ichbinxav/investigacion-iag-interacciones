"""Referencia exacta, pequeña y agnóstica de aplicación para Interacciones.

El adaptador proporciona mundos, salida, acciones y observaciones. Una acción
puede ser leer un sensor, consultar un dato o ejecutar un cálculo. Coste
unitario en esta referencia; el estado no contiene conocimiento del dominio.
"""
from functools import lru_cache
from itertools import product


def resolver(mundos, probabilidades, salidas, acciones):
    """acciones: nombre -> (coste positivo, observación por mundo)."""
    n = len(mundos)
    assert n == len(probabilidades) == len(salidas)
    assert abs(sum(probabilidades)-1) < 1e-9
    assert all(p > 0 for p in probabilidades)
    assert all(c > 0 and len(o)==n for c,o in acciones.values())
    full=(1<<n)-1
    def indices(s): return (i for i in range(n) if s>>i&1)
    @lru_cache(None)
    def dp(s):
        if len({salidas[i] for i in indices(s)})==1:return (0.,None)
        m=sum(probabilidades[i] for i in indices(s))
        best=(float('inf'),None)
        for nombre,(coste,obs) in acciones.items():
            partes={}
            for i in indices(s): partes[obs[i]]=partes.get(obs[i],0)|(1<<i)
            if len(partes)<2:continue
            esperado=coste+sum(sum(probabilidades[i] for i in indices(t))/m*dp(t)[0]
                              for t in partes.values())
            if esperado<best[0]-1e-12:best=(esperado,nombre)
        assert best[1] is not None, 'Las acciones no distinguen salidas incompatibles'
        return best
    @lru_cache(None)
    def certificado(i):
        enemigos=sum(1<<j for j in range(n) if salidas[j]!=salidas[i])
        @lru_cache(None)
        def cubrir(resto):
            if not resto:return 0.
            bit=resto&-resto
            disponibles=[]
            for coste,obs in acciones.values():
                separa=sum(1<<j for j in range(n) if obs[j]!=obs[i])
                if separa&bit:disponibles.append(coste+cubrir(resto&~separa))
            return min(disponibles)
        return cubrir(enemigos)
    media,primera=dp(full)
    oracle=sum(p*certificado(i) for i,p in enumerate(probabilidades))
    return dict(coste_esperado_optimo=round(media,6),
                certificado_retrospectivo=round(oracle,6),
                precio_de_descubrir=round(media-oracle,6),
                primera_accion=primera,estados=dp.cache_info().currsize)


def caso_sensores():
    mundos=list(product((0,1),repeat=3))
    p=[.1**sum(x)*.9**(3-sum(x)) for x in mundos]
    salida=[int(any(x)) for x in mundos]
    acciones={f'sensor_{j}':(1,tuple(x[j] for x in mundos)) for j in range(3)}
    acciones['grupo_012']=(1.5,tuple(int(any(x)) for x in mundos))
    return resolver(mundos,p,salida,acciones)


def caso_consulta():
    # Dos registros desconocidos; salida = si hay alguno pendiente.
    mundos=list(product((0,1),repeat=2));p=[.25]*4
    salida=[int(any(x)) for x in mundos]
    acciones={'leer_fila_0':(1,tuple(x[0] for x in mundos)),
              'leer_fila_1':(1,tuple(x[1] for x in mundos)),
              'consulta_existencia':(1.2,tuple(int(any(x)) for x in mundos))}
    return resolver(mundos,p,salida,acciones)


def caso_calculo():
    # Tres componentes de un cálculo; salida = paridad. Aquí no se puede
    # ahorrar ninguna evaluación individual sin una acción agregada.
    mundos=list(product((0,1),repeat=3));p=[.125]*8
    salida=[sum(x)%2 for x in mundos]
    acciones={f'calcular_{j}':(1,tuple(x[j] for x in mundos)) for j in range(3)}
    return resolver(mundos,p,salida,acciones)


if __name__=='__main__':
    for nombre,caso in [('sensores',caso_sensores),('base_de_datos',caso_consulta),('calculo',caso_calculo)]:
        print(nombre,caso())
