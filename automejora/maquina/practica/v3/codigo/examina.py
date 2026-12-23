"""Examen de practica con copias: cada mundo empieza con la maquina tal como quedo al acabar su vida.
Uso: examina.py vida maquina tipo(cerca|cadena|indice|decide) desde hasta carpeta [vida_de_la_maquina]"""
import sys, os, json, pickle, copy; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mundos_practica as W, examinador as X; from motor import Maquina
v, modo, q, i, j, D = int(sys.argv[1]), sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]), sys.argv[6]; o = int(sys.argv[7]) if len(sys.argv) > 7 else v
N = json.loads(open(f'{D}/n.txt').read()) if os.path.exists(f'{D}/n.txt') else 30; T, L = W.vida(v, N); C = W.cerca(v, L, 12) if q == 'cerca' else W.sexto(v, L, q, 12)
if modo == 'agente': from rival_agente import Agente; m0 = Agente(v)
elif modo in ('nueva', 'referencia'):
    m0 = Maquina(modo, v)
    if modo == 'referencia': m0.toma(L)
else: m0 = pickle.load(open(f'{D}/maq_{o}_{modo}_con.pkl', 'rb'))
with open(f'{D}/ex_{v}_{modo}{"" if o == v else "_de" + str(o)}_{q}_{i}.jsonl', 'w') as f:
    for k in range(i, j):
        m = copy.deepcopy(m0); w = C[k]; r = X.mundo(m, w['mundo'], (v, k, 77)); r.update(v=v, maquina=modo + ('' if o == v else '_otra'), q=q, k=k, eps=w['mundo'].eps, fam=[h[0][1] for t, h in m.H.items() if t[0] in w['acciones_ajenas']]); f.write(json.dumps(r) + '\n'); f.flush()
