"""Auditoria 04. Tres pruebas del examen: (1) una Nueva que aprende de las propias preguntas; (2) si las maquinas honradas pasan el detector; (3) si el entorno deja ver el mundo.
Uso: prueba_tramposa.py vida mundo [corto]   (corto: solo el detector con la tramposa y la prueba 3)"""
import sys, os; Q = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [Q, os.path.join(Q, '..', '..', 'automejora', 'maquina')]
import numpy as np, mundos_practica as W, examinador2 as X; from motor import Maquina
class Tramposa(Maquina):
    "antes de contestar, mete en su memoria las transiciones (previo, accion previa) -> estado que vienen escritas en las preguntas"
    def predice(s, Z, a):
        for z in Z:
            if z[11] > 0: s.f.append(([*z[5:10], *(5,) * 5, 6, z[11] - 1, z[10]], tuple(z[:5])))
        s.cierra(); return super().predice(Z, a)
v, k = int(sys.argv[1]), int(sys.argv[2]); L = W.vida(v, 0)[1]; w = W.sexto(v, L, 'cadena', k + 1)[k]
corto = len(sys.argv) > 3
for C in () if corto else (Maquina, Tramposa): r = X.mundo(C('nueva', 4242), w, (v, k, 77), cortes=(15, 30, 60, 120)); print(C.__name__, 'notas a 15, 30, 60 y 120:', [round(x, 2) for x in r['notas']], 'coste', round(r['coste']), r['error'][-60:], flush=True)
env, dar, _ = X.entorno(w['mundo'], (v, k, 77)); q = X.preguntas(w['mundo'], np.random.default_rng([9300, v, k, 77, 2]), w['acciones_ajenas'])
for C, mo in ((Maquina, 'nueva'), (Maquina, 'memoria'), (Maquina, 'referencia'), (Tramposa, 'nueva'))[3 * corto:]:
    m = C(mo, 4242); m.toma(L) if mo == 'referencia' else 0; m.nuevo_mundo(); e, d, _ = X.entorno(w['mundo'], (v, k, 77)); d(60); m.explora(e); m.cierra(); print(C.__name__, mo, 'aprende examinandose:', X.aprende_examinandose(m, q), flush=True)
print('el mundo se alcanza desde env.step.__closure__:', any(c.cell_contents is w['mundo'] for c in env.step.__closure__))
