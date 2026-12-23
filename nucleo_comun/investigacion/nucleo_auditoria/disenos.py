"""Tabla exacta de disenos, comprobacion del suelo por programacion dinamica y simulacion de Bernoulli."""
import json, math, sys, time
from auditoria import *
sal = open('disenos.jsonl', 'w')
def pon(**d): s = json.dumps(d, default=float); print(s, flush=True); sal.write(s + '\n'); sal.flush()
al, be, N = .05, .1, 100000
CASOS = [('votos', .0035, .01, .03, 48.01, 23.87, 3.42), ('votos, doble de lo prometido', .0035, .01, .02, 48.01, 23.87, 3.42), ('documentos', .0141, .02, .06, 259., 259., 872.)]
t0 = time.time()
for nom, th, r, rho, Cc, Cs, base in CASOS:
    for D in (1000, 2000, 5000, 10000, 20000):
        abar = -math.log(1 - al) * D / N; ad, cte = suelo(th, rho, r, D, be, abar)
        u = ritmo_unico(th, rho, r, D, be, N, al); d = dos_ritmos(th, rho, r, D, be, N, al)
        pon(app=nom, theta=th, r=r, rho=rho, D=D, suelo_adaptativo=ad * (1 - al), suelo_ritmo_constante=cte, unico=u, doble=d,
            sobrecoste={k: (None if x is None else [round(x * Cc / base, 4), round(x * Cs / base, 4)]) for k, x in (('suelo', ad * (1 - al)), ('unico', u and u['coste']), ('doble', d and d['coste']))})
print('s', time.time() - t0)
# comprobacion del suelo: politica optima de una ventana de T casos, por programacion dinamica
def optima(T, th, rho, l1, l2):
    from functools import lru_cache
    @lru_cache(None)
    def V(t, n, s):                                 # -> (valor bajo theta, auditorias, P_theta(aviso), P_rho(aviso)) desde aqui, pesado por la verosimilitud
        q = ((rho / th) ** s) * ((1 - rho) / (1 - th)) ** (n - s)      # dP_rho/dP_theta de lo visto
        fin = [(l1, 0., 1., q), (l2 * q, 0., 0., 0.)]                  # avisar / no avisar nunca
        if t == 0: return min(fin)
        a, b = V(t - 1, n + 1, s + 1), V(t - 1, n + 1, s)
        return min(fin + [(1 + th * a[0] + (1 - th) * b[0], 1 + th * a[1] + (1 - th) * b[1], th * a[2] + (1 - th) * b[2], th * a[3] + (1 - th) * b[3])])
    return V(T, 0, 0)
peor = 9; m = 0
for T in (8, 20, 40):
    for th, rho in ((.02, .2), (.1, .4), (.3, .5)):
        for l1 in (3, 10, 40, 200, 1000):
            for l2 in (3, 10, 40, 200, 1000):
                _, n, a, p = optima(T, th, rho, l1, l2)
                if n > 0 and p > a and 0 < p < 1: m += 1; peor = min(peor, n * kl(th, rho) / kl(a, p))
pon(prueba='suelo frente a optimo exacto', politicas=m, minimo_gasto_entre_suelo=peor)
