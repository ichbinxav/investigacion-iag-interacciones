"Enchufe de 29.md: que habria pasado sin tocar, preguntado a un mundo que no deja estarse quieto."
import collections
def sin_tocar(mundo, prefijo, mandos, r, k=1):
    "cuesta len(mandos)*(1+len(prefijo)+k) observaciones. Devuelve, por cosa, los valores posibles si como mucho r mandos la alteran; uno solo = seguro; ninguno = r era falso"
    fin = []
    for a in mandos:
        mundo.reset()
        for u in prefijo: mundo.step(u)
        for _ in range(k): o = mundo.step(a)
        fin.append(o)
    return [[x for x, n in collections.Counter(c).items() if n >= len(mandos) - r] for c in zip(*fin)]
class Juguete:
    "tres cosas: contador oculto, su paridad vista un paso despues y otra visible; cada mando estropea una distinta"
    def reset(s): s.c, s.p, s.q = 0, 0, 1; return s.p, s.q
    def step(s, u):
        s.c, s.p, s.q = (s.c + 1) % 6, s.c % 2, (s.p + s.q) % 3
        if u[0] == 1: s.q = 2
        if u[0] == 2: s.c = 0
        if u[0] == 3: s.p = 1
        return s.p, s.q
if __name__ == '__main__':
    M = [(i,) for i in range(1, 6)]; mal = 0; m = Juguete() # 4 y 5 no hacen nada, y la maquina no lo sabe
    for k in (1, 2, 3, 4):
        for pre in ([], [(1,)], [(2,), (3,)], [(4,), (1,), (3,)]):
            m.reset(); [m.step(u) for u in pre]; v = [m.step((0,)) for _ in range(k)][-1]; s = sin_tocar(m, pre, M, 3, k)
            mal += any(b not in p for p, b in zip(s, v)); print(k, pre, 'verdad', v, 'posibles', s)
    print('la verdad falta en', mal, 'de 16')
