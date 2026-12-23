"""Una maquina vive una vida de practica y luego se examina con copias. Uso: vida.py vida maquina n_mundos carpeta [con|sin]
Escribe una linea JSON por mundo (se puede mirar a medias) y guarda la maquina al final."""
import sys, os, json, pickle, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mundos_practica as W, examinador as X; from motor import Maquina
v, modo, n, D = int(sys.argv[1]), sys.argv[2], int(sys.argv[3]), sys.argv[4]; con = len(sys.argv) < 6 or sys.argv[5] == 'con'; T, L = W.vida(v, n, con)
m = Maquina(modo, v); os.makedirs(D, exist_ok=True); t0 = time.time()
if modo == 'referencia': m.toma(L)
with open(f'{D}/vida_{v}_{modo}_{"con" if con else "sin"}.jsonl', 'w') as f:
    for k, w in enumerate(T):
        r = X.mundo(m, w['mundo'], (v, k)); r.update(k=k, tipo=w['tipo'], eps=w['mundo'].eps, piezas=len(m.lib), fam=[h[0][1] for t, h in m.H.items() if t[0] in w['acciones_ajenas']], t=round(time.time() - t0)); f.write(json.dumps(r) + '\n'); f.flush()
        if (k + 1) % 10 == 0 or k + 1 == n: pickle.dump(m, open(f'{D}/maq_{v}_{modo}_{"con" if con else "sin"}.pkl', 'wb'))      # se guarda cada diez mundos
