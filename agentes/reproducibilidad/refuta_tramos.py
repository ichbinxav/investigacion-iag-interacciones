"""refute_abcd.py no cabe en un tramo de 2 minutos: ejecuta su cabecera (funciones) y UNA de sus instrucciones finales por proceso, sin cambiar ninguna.
uso: refuta_tramos.py N"""
import ast, sys
from pathlib import Path
M = Path(__file__).resolve().parent; src = (M.parent.parent / 'tres_ideas/refute_abcd.py').read_text(); T = ast.parse(src).body
k = max(i for i, n in enumerate(T) if isinstance(n, ast.FunctionDef)) + 1; cab, fin = T[:k], T[k:]; tramos = []
for n in fin:
    if isinstance(n, ast.For) and 'run(' in ast.unparse(n.body[0]):   # bucle de sigma: un tramo por valor
        for v in n.iter.elts: m = ast.parse(ast.unparse(n)).body[0]; m.iter = ast.Tuple([v], ast.Load()); tramos.append([m])
    elif isinstance(n, ast.Expr) and ast.unparse(n).startswith('run('): tramos.append([n])
    elif tramos and not ast.unparse(tramos[-1][0]).startswith(('run(', 'for sig')): tramos[-1].append(n)
    else: tramos.append([n])
if len(sys.argv) < 2: [print(i, ' ; '.join(ast.unparse(x)[:70].replace('\n', ' ') for x in t)) for i, t in enumerate(tramos)]
else: exec(compile(ast.fix_missing_locations(ast.Module(cab + tramos[int(sys.argv[1])], [])), 'refute_abcd.py', 'exec'), {'__name__': '__main__'})
