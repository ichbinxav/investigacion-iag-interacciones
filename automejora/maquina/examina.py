"""Examen de practica con copias: cada mundo empieza con la maquina tal como quedo al acabar su vida.
Uso: examina.py vida maquina(nueva|agente|memoria|compresor|inventora|otra|referencia) tipo(cerca|cadena|indice|decide) desde hasta carpeta"""
import sys, os, json, pickle, copy; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mundos_practica as W, examinador as X; from motor import Maquina
v, modo, q, i, j, D = int(sys.argv[1]), sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]), sys.argv[6]; N = int(open(f'{D}/n.txt').read()); T, L, vistas = W.vida(v, N); C = W.cerca(v, L, vistas) if q == 'cerca' else W.sexto(v, L, q); o = v
if modo == 'agente': from rival_agente import Agente; m0 = Agente(4242)
elif modo in ('nueva', 'referencia'):
    m0 = Maquina(modo, 4242)
    if modo == 'referencia': m0.toma(L)
else:
    if modo == 'otra': nv = [int(x) for x in open(f'{D}/vidas.txt').read().split()]; o = W.ajena_a(v, L, nv[nv.index(v) + 1:] + nv[:nv.index(v)], N)
    m0, hechos = pickle.load(open(f"{D}/maq_{o}_{'inventora' if modo == 'otra' else modo}_con.pkl", 'rb')); assert hechos == N, 'vida a medias'
S = f'{D}/ex_{v}_{modo}_{q}_{i}.jsonl'; R = []
for k in range(i, j): m = copy.deepcopy(m0); r = X.mundo(m, C[k], (v, k, 77)); r.update(v=v, maquina=modo, otra=o, q=q, k=k, eps=C[k]['mundo'].eps, fam=[h[0][1] for t, h in m.H.items() if t[0] in C[k]['acciones_ajenas']]); R.append(json.dumps(r) + '\n')
open(S + '.tmp', 'w').write(''.join(R)); os.replace(S + '.tmp', S)
