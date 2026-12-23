"""Problema 28: careo barato con el nucleo real. 300 observaciones al azar, UNA sola llamada a piensa() (igual para todos), 10 paseos de 15.
uso: 28_careo.py modo k ini fin    modo: enteros (el lenguaje que hoy gana aqui) | cosas | juntos | todos (los 4 lenguajes de hoy; compila mucho)"""
import importlib.util, os, sys
A = os.path.dirname(os.path.abspath(__file__)); s = importlib.util.spec_from_file_location('e28', os.path.join(A, '28_enchufe.py')); X = importlib.util.module_from_spec(s); s.loader.exec_module(X)
modo, k, i, j = sys.argv[1], *map(int, sys.argv[2:5]); N = X.trae(os.path.join(A, '..', 'nucleo.py')); C = X.trae(os.path.join(A, '28_cosas.py')); L = []; S = []; G = []
if modo in ('enteros', 'juntos'): L = list(X.trae(os.path.join(A, '..', 'lenguajes', 'enteros.py')).LENGUAJES)
if modo == 'todos': L = [l for x in N.carga('lenguajes', 'LENGUAJES') for l in x]
if modo in ('cosas', 'juntos'): L.append(X.Cosas())
class Una(N.PhiCore):
    def explora(s, m, n): s.prox = 10 ** 9; super().explora(m, n)
for sem in range(i, j):
    r = N.examina(C.Mundo(1000 + sem, k=k), Una(L, semilla=sem, seg=.6), 300, paseos=10); S.append(r['acierto']); G.append(r['lenguaje'])
print(modo, 'k', k, 'media', round(sum(S) / len(S), 3), 'por mundo', [round(x, 2) for x in S], 'gana', {g: G.count(g) for g in set(G)}, flush=True)
