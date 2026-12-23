"""Refutacion 20. El enchufe apunta la base de UNA ley hallada; T1 exige el minimo sobre todas las compatibles. Aqui la meta se sabe pero la ley no: se rompe la garantia."""
# leyes 0..3; meta: ¿h>=2? NO es lo que mira la base: la base mira casillas; b = (4,4,1,4) segun ley; la curiosidad (3 obs) da la meta y deja {2,3} sin separar
eps, F0 = .1, 24.
for nom, apunta in (('minimo sobre la casilla (T1)', 1), ('ley hallada = la otra compatible (enchufe)', 4)):
    F, T, B, peor = F0, 0, 0, 0
    for n in range(2000):
        coste = 3 if F >= 3 else 1        # siempre viene la ley 2, con b=1
        base = apunta if coste == 3 else 1
        T += coste; B += 1; F += (1 + eps) * base - coste; peor = max(peor, T - F0 - (1 + eps) * B)
    print(f'{nom:45s} gasto {T} base {B} exceso maximo sobre la garantia {peor:.1f} libro {F:.1f}')
# con ruido: cifras de la propia tabla, base sonada/real
for r, v, s in ((.2, 24, 22.6), (.4, 86.4, 120.3), (.5, 190.5, 160.2)): print('ruido', r, 'factor que permite de verdad el libro con eps=0.1:', round(1.1 * s / v, 2))
