"""PHI CORE ante la bolsa: con y sin el lenguaje 'deshacer'; experiencia al azar o montes 1..6. Auditoria: tras h veces 'mete', la maquina dice en que 'saca' queda vacia.
uso: python 27_experimento.py carpeta_con_nucleo_y_lenguajes con|sin azar|montes bolsa|bolsa3|parentesis [semillas]"""
import sys, os, time, importlib.util
def abre(n, r): s = importlib.util.spec_from_file_location(n, r); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
N = abre('nucleo', os.path.join(sys.argv[1], 'nucleo.py')); D = abre('deshacer', os.path.join(os.path.dirname(os.path.abspath(__file__)), '27_deshacer.py'))
class Mundo:
    "bolsa: 0 mete 1 saca. bolsa3: 2 mete 0 saca 1 nada. parentesis: 0,1 abren y 2,3 cierran cada uno el suyo; se ve solo vacia o no"
    def __init__(s, t): s.t = t; s.forma = dict(entrada=[(0, {'bolsa': 1, 'bolsa3': 2, 'parentesis': 3}[t], True)], salida=['entero'])
    def reset(s): s.z = ''; return (1,)
    def step(s, u):
        q = {'bolsa': 'Aa', 'bolsa3': 'a.A', 'parentesis': 'ABab'}[s.t][u[0]]
        if q.isupper(): s.z += q
        elif s.z[-1:] == q.upper() and s.z: s.z = s.z[:-1]
        return (int(not s.z),)
con, exp, tip = sys.argv[2:5]; w = Mundo(tip); mas, me = {'bolsa': (0, 1), 'bolsa3': (2, 0), 'parentesis': (0, 2)}[tip]
L = [l for x in N.carga('lenguajes', 'LENGUAJES') for l in x] + (D.LENGUAJES if con == 'con' else [])
for sem in [int(x) for x in (sys.argv[5:] or [0])]:
    t = time.time(); m = N.PhiCore(L, semilla=sem, seg=.5); m.nuevo(w.forma)
    if exp == 'azar': m.explora(w, 100)
    else:
        for k in range(1, 7):
            for _ in range(3): m.E.append([(None, w.reset())] + [((u,), w.step((u,))) for u in [mas] * k + [me] * k])
        m.piensa()
    p = m.predictor(); bien = []
    for h in range(1, 61):
        z = p.inicia((1,)); w.reset()
        for _ in range(h): z = p.avanza(z, (mas,), w.step((mas,)))
        r = None
        for i in range(1, h + 5):                       # sin mirar el mundo: cree su propia prediccion
            o = p.predice(z, (me,)); z = p.avanza(z, (me,), o)
            if o == (1,): r = i; break
        if r == h: bien.append(h)
    print(tip, con, exp, sem, '| pasos', sum(len(e) for e in m.E), '| acierta', len(bien), 'de 60, mayor seguida', next((h - 1 for h in range(1, 62) if h not in bien)), '|', m.estado, getattr(m.C[0][3], 'nombre', None), '|', p.texto()[:110].replace('\n', ' '), '|', round(time.time() - t, 1), 's', m.registro[-1:], flush=True)
