"""Fuerza bruta: ¿alguien puede leer menos veces que «espera d + D»? d = pasos que faltan para la alarma; baja <= 1 por paso; en 0 se queda.
Un plan A vale en la señal v si, en cada hueco, ninguna señal con las MISMAS LECTURAS PREVIAS cruza y se detecta tarde.
(1.ª versión, errónea: exigía las mismas lecturas también después del hueco, y una lectura futura «justificaba» el pasado: 243 desacuerdos de 533.)"""
import itertools
def comprueba(T, D, d0):
    cam = set()
    for v in itertools.product((-1, 0, 1), repeat=T - 1):
        d = [d0]
        for s in v: d.append(max(0, d[-1] - s) if d[-1] else 0)
        cam.add(tuple(d))
    cam = sorted(cam); cruce = {d: d.index(0) if 0 in d else 10 ** 6 for d in cam}; malos = {}
    def malo(t_leidos, sig):                      # prefijos de lecturas tras los que saltar hasta sig es un error
        k = (t_leidos, sig)
        if k not in malos: malos[k] = {tuple(d[i] for i in t_leidos) for d in cam if t_leidos[-1] < cruce[d] and cruce[d] + D < min(sig, T)}
        return malos[k]
    mal = menos = 0
    for d in cam:
        mejor = T + 1
        for k in range(1, T + 1):
            for A in itertools.combinations(range(1, T), k - 1):
                A = (0,) + A; B = A + (T,)
                if all(tuple(d[i] for i in A[:j + 1]) not in malo(A[:j + 1], B[j + 1]) for j in range(k)): mejor = k; break
            if mejor <= T: break
        t, n = 0, 1
        while d[t] and t + d[t] + D <= T - 1: t += d[t] + D; n += 1
        mal += n != mejor; menos += mejor < n
    print(f'T={T} D={D} inicio={d0}: señales {len(cam)}, desacuerdos {mal}, alguien lee menos {menos}', flush=True)
for a in ((6, 1, 2), (7, 1, 2), (7, 0, 1), (7, 2, 1), (7, 1, 1)): comprueba(*a)
