"Auditoria 04: el examinador corregido (examinador2) da el mismo coste y las mismas notas que el original en mundos reales, y cuanto calculo era del examen. Uso: regresion.py vida tipo k maquina"
import sys, os, importlib.util as I; Q = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(Q, '..', '..', 'automejora', 'maquina'); sys.path.insert(0, O)
import mundos_practica as W, examinador as X; from motor import Maquina
e = I.spec_from_file_location('corregido', os.path.join(Q, 'examinador2.py')); Y = I.module_from_spec(e); e.loader.exec_module(Y)
v, q, k, mo = int(sys.argv[1]), sys.argv[2], int(sys.argv[3]), sys.argv[4]; L = W.vida(v, 0)[1]; w = W.sexto(v, L, q, k + 1)[k]
def m(): z = Maquina(mo, 4242); z.toma(L) if mo == 'referencia' else 0; return z
a = X.mundo(m(), w, (v, k, 77)); b = Y.mundo(m(), w, (v, k, 77)); c = Y.mundo(m(), w, (v, k, 77))
print(v, q, k, mo, 'coste', a['coste'], 'iguales', all(a[z] == b[z] == c[z] for z in ('coste', 'coste_ajeno', 'notas', 'ajenas', 'obs', 'error')), 'cobrado', [round(z['seg'], 2) for z in (a, b, c)], 'examen', round(b['seg_examen'], 2), a['error'][-60:])
