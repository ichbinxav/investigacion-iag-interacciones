"""Pasa vidas enteras a un agente. Uso: python -I correr.py CARPETA modulo:Clase JSON_opciones CARPETA_GEN modulo_generador desde hasta salida.jsonl [presupuesto]
Mismas semillas de ruido, tareas y pruebas para todos los agentes."""
import sys, os, json, time, importlib, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from mundo import M, K, A, tarea
class Agotado(Exception): pass
def entorno(m, r, presupuesto):
    "solo expone reset, step, quedan. Cada reset y cada step cuestan 1"
    e = dict(s=None, h=None, q=presupuesto, n=0)
    class Entorno:
        __slots__ = ()
        def reset(self):
            if e['q'] <= 0: raise Agotado
            e['q'] -= 1; e['s'], e['h'] = m.inicio(r); return e['s']
        def step(self, a):
            if e['s'] is None: raise RuntimeError('falta reset')
            if e['q'] <= 0: raise Agotado
            e['q'] -= 1; e['n'] += 1; e['s'], e['h'], _ = m.paso(e['s'], int(a), e['h'], r); return e['s']
        def quedan(self): return e['q']
    return Entorno(), e
def examina(ag, it_, clave, presupuesto, n_pred=100, n_tar=8):
    m = it_['mundo']; R = lambda f: np.random.default_rng([9100, *clave, f]); f = dict(tipo=it_['tipo'], ajena=bool(it_['ajena']), acciones_ajenas=list(it_['acciones_ajenas']), eps=m.eps)
    t0 = time.process_time(); ag.nuevo_mundo(dict(M=M, K=K, A=A, presupuesto=presupuesto)); env, e = entorno(m, R(1), presupuesto)
    if getattr(ag, 'ES_ORACULO', False): ag.mundo = m                       # solo el techo; ningun competidor puede usarlo
    try: ag.explora(env)
    except Agotado: pass
    inf = ag.informe(); f['informe'] = {str(a): str(inf.get(a, {}).get('estado', 'no_se')) for a in range(A)}; f['detalle'] = {str(a): str(inf.get(a, {}).get('detalle', ''))[:160] for a in range(A)}
    f['usado'] = presupuesto - e['q']; f['cpu_aprender'] = time.process_time() - t0
    # prediccion: 5 paseos de 20 pasos al azar; cuentan solo las variables que la accion toca; verdad sin ruido
    r = R(2); bien = dicho = tot = 0; ba = da = ta = 0
    for _ in range(n_pred // 20):
        s, h = m.inicio(r); ag.nuevo_episodio(s)
        for _ in range(20):
            a = int(r.integers(A)); p = ag.predice(s, a); s2, h, limpio = m.paso(s, a, h, r)
            for i in m.tocadas(a):
                o = p[i] is not None; b = o and int(p[i]) == limpio[i]; tot += 1; dicho += o; bien += b
                if a in it_['acciones_ajenas']: ta += 1; da += o; ba += b
            ag.observa(s, a, s2); s = s2
    f.update(pred_bien=bien, pred_dicho=dicho, pred_tot=tot, pred_ajena=[ba, da, ta])
    # tareas: hasta 2*minimo+2 pasos, con ruido, replanificando si quiere
    r = R(3); T = []; Q = [tarea(m, r) for _ in range(n_tar)]                # se sortean todas antes: iguales para todos los agentes
    for n, q in enumerate(Q):
        r = R(100 + n)
        if q is None: continue
        s, h, obj, d = q; ag.nuevo_episodio(s); ag.__dict__.update(oculto=h) if getattr(ag, 'ES_ORACULO', False) else None; lim = 2 * d + 2; ok = False
        for k in range(lim):
            a = int(ag.actua(s, obj, lim - k)); s2, h, _ = m.paso(s, a, h, r); ag.observa(s, a, s2); s = s2
            if getattr(ag, 'ES_ORACULO', False): ag.oculto = h
            if all(s[i] == v for i, v in obj): ok = True; break
        T.append([d, int(ok), k + 1])
    f['tareas'] = T
    inf = ag.informe(); f['informe_final'] = {str(a): str(inf.get(a, {}).get('estado', 'no_se')) for a in range(A)}
    ag.fin_mundo(); f['cpu'] = time.process_time() - t0
    return f
def main():
    carp, cls, opc, cgen, gen, d, h, sal = sys.argv[1:9]; pres = int(sys.argv[9]) if len(sys.argv) > 9 else 300
    sys.path[:0] = [os.path.abspath(carp), os.path.abspath(cgen)]; mod, c = cls.split(':'); C = getattr(importlib.import_module(mod), c); G = importlib.import_module(gen)
    hechas = {json.loads(l)['vida'] for l in open(sal)} if os.path.exists(sal) else set()
    for v in range(int(d), int(h)):
        if v in hechas: continue
        ag = C(semilla=v, **json.loads(opc)); F = []
        for k, it_ in enumerate(G.vida(v)):
            try: F.append(dict(k=k, **examina(ag, it_, (v, k), pres)))
            except Exception: F.append(dict(k=k, tipo=it_['tipo'], ajena=bool(it_['ajena']), error=traceback.format_exc()[-600:]))
        with open(sal, 'a') as o: o.write(json.dumps(dict(vida=v, presupuesto=pres, mundos=F)) + '\n')
if __name__ == '__main__': main()
