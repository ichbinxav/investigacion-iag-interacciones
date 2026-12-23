"""Enchufe al nucleo sin tocarlo, y prueba en su bucle entero (elige, comprueba, vigila, repara). uso: 18_enchufe.py familia desde hasta"""
import sys, os, importlib.util
A = os.path.dirname(os.path.abspath(__file__))
def carga(n, r): s = importlib.util.spec_from_file_location(n, r); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
X = carga('exp18', os.path.join(A, '18_experimento.py')); N, C = X.N, X.C
def con_costura(**k):
    L = [l for x in N.carga('lenguajes', 'LENGUAJES') for l in x]
    return N.PhiCore(lenguajes=L + [C.Costura([l for l in L if l.nombre in ('automatas', 'programas')])], **k)
if __name__ == '__main__':
    for sem in range(int(sys.argv[2]), int(sys.argv[3])):
        for nom, f in (('nucleo', N.PhiCore), ('con costura', con_costura)):
            r = N.examina(X.Mundo(sys.argv[1], sem), f(seg=.6)); print(sys.argv[1], sem, nom, round(r['acierto'], 3), r['estado'], r['lenguaje'], 'avisos', r['avisos'], 'errores', r['errores'], 'seg', r['seg'], r['ley'][:90], flush=True)
