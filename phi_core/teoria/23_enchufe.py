from collections import Counter   # teoria 23. Coste = observaciones hasta saberse la ley; None = no llego con presupuesto B. Universos de menos a mas ajeno
def curva(maquina, universos, sabe, pasos):   # cuenta la primera marca desde la que ya no vuelve a fallar
    C = []
    for mundo in universos:
        maquina.nuevo(mundo.forma); c = None
        for n in pasos: maquina.explora(mundo, n - maquina.n); c = (c or n) if sabe(maquina, mundo) else None
        C.append(c)
    return C
def area(C, B, p=.5):   # (minimo, maximo) de la media de coste^-p: lo no resuelto vale entre 0 y B^-p
    return sum(c ** -p for c in C if c) / len(C), sum((c or B) ** -p for c in C) / len(C)
def gana(X, Y, B, k=1, p0=.1, p1=2., hondo=9):   # k universos por nivel
    "True: X no pierde con Y con ningun exponente de [p0,p1], ni peso por nivel que no baje con la ajenidad, ni presupuesto mayor que B"
    def cola(x, y, a, b, h):
        if sum(c ** -b for c in x) >= sum(c ** -a for c in y): return True      # cota segura en todo [a,b]
        m = (a + b) / 2; return h > 0 and sum(c ** -m for c in x) >= sum(c ** -m for c in y) and cola(x, y, a, m, h - 1) and cola(x, y, m, b, h - 1)
    def resta(j): x, y = Counter(c for c in X[j:] if c), Counter(c or B for c in Y[j:]); return list((x - y).elements()), list((y - x).elements())
    return X != Y and all(cola(*resta(j), p0, p1, hondo) for j in range(0, len(X), k))
