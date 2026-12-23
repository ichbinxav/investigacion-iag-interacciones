"""Comprueba T1-T3 en TODAS las maquinas de juegos pequenos con probabilidades racionales (sin redondeo en las desigualdades exactas).
Secreto r en {0,1,2} -> vida L en {0,1,2} -> estado S=g(L) en {0,1,2} ; examen: se ve o en {0,1}, se responde y en {0,1}."""
import itertools as it, math, random
from fractions import Fraction as F
random.seed(9)
def dist(n):
    a = [random.choice([0, 1, 1, 2, 5]) for _ in range(n)]
    if not sum(a): a[0] = 1
    return [F(x, sum(a)) for x in a]
tot = falso = igual = 0; viol = [0] * 4; peor = 0.; sab = 0
for juego in range(150):
    pr = dist(3); pl = [dist(3) for _ in range(3)]; pe = [dist(4) for _ in range(3)]        # P(r), P(L|r), P(o,y|r)
    mez = [sum(pr[r] * pe[r][k] for r in range(3)) for k in range(4)]
    V = sum(max(mez[2 * o], mez[2 * o + 1]) for o in range(2))                               # mejor sin saber nada del secreto
    for g in it.product(range(3), repeat=3):
        J1 = [[sum(pr[r] * pl[r][l] for l in range(3) if g[l] == s) for s in range(3)] for r in range(3)]   # P(r,S)
        ps = [sum(J1[r][s] for r in range(3)) for s in range(3)]
        I = sum(float(J1[r][s]) * math.log(float(J1[r][s] / (pr[r] * ps[s]))) for r in range(3) for s in range(3) if J1[r][s])
        J1o = [[[sum(J1[r][s] * pe[r][2 * o + y] for r in range(3)) for y in (0, 1)] for o in (0, 1)] for s in range(3)]
        jop = sum(max(J1o[s][o]) for s in range(3) for o in (0, 1))                          # nota maxima con ese estado
        for a in it.product((0, 1), repeat=6):
            prop = sum(J1o[s][o][a[2 * s + o]] for s in range(3) for o in (0, 1))
            ajena = sum(ps[s] * mez[2 * o + a[2 * s + o]] for s in range(3) for o in (0, 1))
            C, J = prop - V, prop - ajena; tot += 1
            viol[0] += C > J                                     # T2: C <= J
            viol[1] += float(J) > math.sqrt(max(I, 0) / 2) + 1e-12   # T2: J <= raiz(I/2)
            viol[2] += (len(set(g)) == 1 and C > 0)              # T1: sin informacion no hay C
            viol[3] += C > jop - V                               # T3: sabotear nunca sube C
            sab += J > jop - V                                   # J inflado por encima de lo que logra la honrada
            falso += J > 0 and C <= 0; igual += C > 0
            if I > 1e-12: peor = max(peor, float(J) / math.sqrt(I / 2))
print(f'maquinas {tot}; violaciones C<=J, J<=raiz(I/2), C<=0 sin informacion, C no sube al sabotear: {viol}')
print(f'C>0: {igual}; J>0 con C<=0: {falso}; J mayor que lo mejor que se puede lograr (inflado): {sab}; J/raiz(I/2) maximo {peor:.3f}')
