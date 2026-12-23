"""Pasa UN caso del examen a ciegas y lo guarda. Uso: examen_corre.py carpeta maquina familia(indice) semilla [n]
maquinas: phi | sin_memoria sin_elige sin_comprueba sin_vigila sin_repara | sin_L (L = nombre de un lenguaje) | bosque vecinos lineal ngramas campeon
No imprime nombres de familias: solo indices. Se salta lo hecho."""
import sys, os, json, time, importlib.util
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import nucleo
def modulo(f):
    sp = importlib.util.spec_from_file_location('ex_' + os.path.basename(f)[:-3], f); m = importlib.util.module_from_spec(sp); sys.modules[sp.name] = m; sp.loader.exec_module(m); return m
D, maq, fam, sem = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); n = int(sys.argv[5]) if len(sys.argv) > 5 else 300
sal = os.path.join(D, maq, f'{n}_{fam}_{sem}.json')
if os.path.exists(sal) and os.path.getsize(sal): sys.exit(0)
os.makedirs(os.path.dirname(sal), exist_ok=True)
U = modulo(os.path.join(AQUI, 'universos', 'examen.py')).UNIVERSOS; nombre = sorted(U)[fam]; mundo = U[nombre](sem)
L = [l for x in nucleo.carga('lenguajes', 'LENGUAJES') for l in x]
if maq == 'phi': M = nucleo.PhiCore(L, semilla=sem)
elif maq.startswith('sin_') and maq[4:] in ('memoria', 'elige', 'comprueba', 'vigila', 'repara'): M = nucleo.PhiCore(L, semilla=sem, **{maq[4:]: False})
elif maq.startswith('sin_'): assert any(l.nombre == maq[4:] for l in L), maq; M = nucleo.PhiCore([l for l in L if l.nombre != maq[4:]], semilla=sem)
else: M = modulo(os.path.join(AQUI, 'universos', 'rivales.py')).RIVALES[maq](semilla=sem)
t = time.time()
try: r = nucleo.examina(mundo, M, n=n, semilla=sem); r['error'] = ''
except Exception as e:
    import traceback; r = dict(acierto=0., liston=None, estado='error', avisos=[], error=traceback.format_exc()[-400:])   # un fallo de programa cuenta como 0
r.update(maquina=maq, familia=fam, semilla=sem, n=n, reloj=round(time.time() - t, 1)); r.pop('ley', None) if False else None
tmp = sal + '.tmp'; open(tmp, 'w').write(json.dumps(r, default=str)); os.replace(tmp, sal)
