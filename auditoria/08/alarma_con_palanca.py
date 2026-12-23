"""Auditoria 08. PHI-152: el aviso original salta si |error| > 5 s. Lejos de lo ya visto, la propia ley es insegura y eso no es un cambio.
Aviso corregido: |error| > 5 s raiz(1 + h(x)), con h = palanca del punto nuevo en los datos de aprendizaje. Misma ley elegida (BIC), mismos mundos y semillas.
Uso: RUIDO=.. alarma_con_palanca.py INICIO CUANTOS"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from phi150_corregido import *
A = []
for i in range(int(sys.argv[1]), int(sys.argv[1])+int(sys.argv[2])):
    r, w = mundo(i); X, Y, h = observa(w, PASOS, ENT, r); r.uniform(-1, 1, PASOS); [r.normal() for _ in range(PASOS)]; X0, Y0, h0 = observa(w, 1000, ENT, r, h)
    m = ajusta(X, Y, 0)[0]; w2 = w.copy(); w2[r.integers(3)] *= r.choice([.7, 1.3]); X1, Y1, _ = observa(w2, 100, ENT, r, h0)
    D = ops(*np.array(X).T)[:, list(m[1])]/m[4]; s = np.sqrt(np.mean((np.array(Y)-predice(m, *np.array(X).T))**2)); fila = []
    for con in (0, 1):
        def z(XX, YY):
            XX = np.array(XX).T; e = np.abs(np.array(YY)-predice(m, *XX)); q = np.linalg.solve(m[2].T, (ops(*XX)[:, list(m[1])]/m[4]).T); return e/(s*np.sqrt(1+con*(q**2).sum(0)))
        f = np.flatnonzero(z(X1, Y1) > 5); fila += [int((z(X0, Y0) > 5).sum()), int(f[0]+1) if len(f) else 999]
    A.append(fila)
A = np.array(A); np.save(f'{AQUI}/datos/palanca_{RUIDO:g}_{sys.argv[1]}.npy', A)
