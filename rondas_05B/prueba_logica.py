"""Prueba del algoritmo sin modelo: perdida sintetica aditiva con ruido. Comprueba topes, parada, y que reanudar desde disco da lo mismo."""
import sys, shutil; sys.path.insert(0, '/private/tmp/claude-501/s/042050857586/scratchpad/rondas')
import comun; from comun import *
D = W / 'cpu/logica'; shutil.rmtree(D, ignore_errors=True); D.mkdir()
class Falso(Banco):
    corte = None
    def __init__(s, plan, dbf, **k):
        s.P = plan; s.V = {'calibracion': np.zeros((128, 2))}; s.dbf = D / Path(dbf).name; s.db = {}; s.nuevas = 0; s.t0 = time.time(); s.limite = 1e9
        if s.dbf.exists():
            for l in open(s.dbf): x = json.loads(l); s.db[x['particion'], x['id']] = x
        r = np.random.default_rng(1); s.imp = {n: r.lognormal(0, 1) * (6 if 'attn' in n else 1) * 1e-1 for n in plan.tes}
    def lote(s, part, base, ps, ets):
        for p, e in zip(ps, ets):
            if s.tengo(part, p): continue
            if Falso.corte is not None and s.nuevas >= Falso.corte: raise SinTiempo
            n = dict(calibracion=64, validacion=256, viejas=152)[part]; r = np.random.default_rng(int(s.P.id(p), 16) % 2**32)
            v = 2.9 + sum(s.imp[k] * float((4. ** -(p[k] - 1.)).mean()) for k in s.imp) + np.random.default_rng(5).normal(0, .5, n) + r.normal(0, .02, n)
            x = dict(particion=part, id=s.P.id(p), etiqueta=e, bytes=s.P.bytes(p), nll=v.tolist()); s.db[part, x['id']] = x; s.nuevas += 1
            open(s.dbf, 'a').write(json.dumps(x) + '\n')
        return [s.nll(part, p) for p in ps]
src = (W / 'rondas.py').read_text().replace("W / 'mps'", "W / 'cpu'").replace('assert TOPE == 185250503 - 14336, TOPE', '').replace('open(W / nombre', "open(D / nombre")
src = src.split('from comun import *', 1)[1]
def corre(fase, corte=None):
    Falso.corte = corte; sys.argv = ['x', fase]; n = 0
    while True:
        n += 1
        try: exec(compile(src, 'rondas.py', 'exec'), dict(globals(), Banco=Falso, D=D, log=log if corte is None else (lambda *a: None)))
        except SystemExit as e: assert e.code == 75; continue
        return n
corre('rondas'); a = (D / 'final.json').read_text(); h = json.load(open(D / 'historia.json')); corre('controles')
(D / 'mediciones.jsonl').unlink(); n = corre('rondas', 37); assert (D / 'final.json').read_text() == a; print('reanudar en', n, 'trozos da el mismo final')
print([(x['ronda'], x['medidos'], x['frescos'], x['aceptada'], len(x['deriva'])) for x in h], json.loads(a)['motivo'])
