"""Auditoria 08. Rival mas fuerte para el desacuerdo cuando el ruido esta en la medida: la secuencia fija se vuelve a elegir CON ese ruido
(la original se eligio sin ruido). 400 candidatas del mismo tipo, 150 universos de eleccion (base 600000), N=80, criterio: acierto medio en N=20,40,80.
Uso: secuencia_con_ruido.py -> guarda datos/secuencia_medida.json"""
import json, os, time, numpy as np
import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from desacuerdo_mejorado import ns, AQUI
if __name__ == '__main__':
    rr = np.random.default_rng(778); t0 = time.time(); C = []
    for q in range(400):
        sol = rr.choice([.2, .5, 1.]); z = np.empty(40); u = 0.
        for t in range(40):
            if t == 0 or rr.random() < sol: u = rr.choice([-1, 1])*(1-rr.choice([0, .4, 1.])*rr.random())
            z[t] = u
        C.append(z)
    viv = list(range(400)); P = np.zeros(400); n = 0; Hh = ns['HITOS']
    for M in (20, 60, 150, 400):                    # torneo: a la mejor cuarta parte se le dan mas universos
        for q in viv:
            ns['SEC'] = C[q]; P[q] = ns['tanda']('din', 7, 1., .05, 1, M=M, N=80, base=600000)[0][:, 1:4].mean()
        viv = sorted(viv, key=lambda q: -P[q])[:max(1, len(viv)//5)]; print(M, 'mejor', round(P[viv[0]], 3), 'quedan', len(viv), round(time.time()-t0, 1), 's', flush=True)
    json.dump([round(float(v), 4) for v in C[viv[0]]], open(os.path.join(AQUI, 'datos', 'secuencia_medida.json'), 'w'))
