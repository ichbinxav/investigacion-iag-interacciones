"""Protección de secuencias de orígenes mediante cancelación de registros.

La simulación inyecta errores. La función decoder admite datos externos
y no requiere conocer la posición ni el número real de errores.
"""
from random import Random


def decoder(read, f=2):
    """Certificar cada palabra distinta con un único presupuesto global f."""
    if type(f) is not int or f < 0:
        raise ValueError('f debe ser un entero no negativo')
    left = f
    cache = {}
    stats = dict(calls=0, logical=0, repairs=0, fixed=0, injected=0)

    def physical(w):
        stats['calls'] += 1
        return tuple(read(w))

    def ask(w):
        nonlocal left
        w = tuple(w)
        if w in cache:
            return cache[w]
        stats['logical'] += 1
        stats['fixed'] += 2*f + 1
        records = [physical(w) for _ in range(left+1)]
        while True:
            # La igualdad se comprueba sobre la secuencia completa de orígenes.
            j = next((i for i in range(1,len(records))
                      if records[i] != records[0]), None)
            if j is None:
                cache[w] = records[0]
                return records[0]
            if left <= 0:
                raise ValueError('Presupuesto de errores agotado')
            records.pop(j)
            records.pop(0)
            left -= 1
            stats['repairs'] += 1
            records.append(physical(w))
    ask.stats = stats
    return ask


def wrap(query, f=2, seed=1):
    """Simular f errores efectivos si hay alguna consulta. Una tupla por lectura."""
    if type(f) is not int or f < 0:
        raise ValueError('f debe ser un entero no negativo')
    rng = Random(seed)
    # La k-ésima alteración llega antes de que pueda agotarse el primer
    # episodio de lectura. Todas las alteraciones de una palabra coinciden.
    damaged = set(rng.sample(range(2*f), f))
    seen = 0

    def read(w):
        nonlocal seen
        y = tuple(query(w))
        bad = seen in damaged
        seen += 1
        if bad:
            ask.stats['injected'] += 1
            if len(w) > 1 and y:
                return ((y[0]+1) % len(w),) + y[1:]
            return y + (0,)
        return y

    ask = decoder(read, f)
    return ask


def _verify():
    """Pruebas deterministas con múltiples ubicaciones y respuestas falsas."""
    from itertools import combinations, product
    from collections import Counter
    counts = Counter()

    def truth(w):
        return tuple(reversed(range(len(w))))

    for f in range(5):
        for seed in range(30):
            ask = wrap(truth, f, seed)
            for w in [(), (2,), (1,0,1), (2,), tuple(range(2048))]:
                assert ask(w) == truth(w)
            assert ask.stats == dict(calls=4+2*f, logical=4, injected=f,
                                     repairs=f, fixed=4*(2*f+1))
            counts['wrap_runs'] += 1

    # Tras cada palabra se elige la siguiente según la respuesta devuelta.
    # Los patrones que ubican un fallo tras la parada se omiten.
    for f in range(4):
        L = 3
        for k in range(f+1):
            for positions in combinations(range((f+1)*L + f), k):
                for types in product((0,1), repeat=k):
                    changes = dict(zip(positions,types))
                    log = []
                    def read(w):
                        x = truth(w)
                        fault = changes.get(len(log))
                        log.append(w)
                        return x if fault is None else (x[1:]+x[:1] if fault else x+(0,))
                    ask = decoder(read, f)
                    a=(1,2)
                    b=(0,)+ask(a)
                    c=(1,)+ask(b)
                    assert ask(c)==truth(c)
                    assert ask(a)==truth(a) and ask(b)==truth(b)
                    assert ask.stats['logical']==L
                    assert ask.stats['calls']==len(log)<=(f+1)*L+f
                    assert ask.stats['repairs']<=f
                    if positions and max(positions)>=len(log):
                        continue
                    counts['traces'] += 1
                    if any(log[p]!=a for p in positions):
                        counts['late_fault'] += 1
                    if any(p>=f+1 and log[p]==a for p in positions):
                        counts['first_word_repair_fault'] += 1
                    if len(log)==(f+1)*L+f:
                        counts['bound_attained'] += 1
    assert counts['first_word_repair_fault'] and counts['late_fault']
    return dict(counts)


if __name__ == '__main__':
    print(_verify())
