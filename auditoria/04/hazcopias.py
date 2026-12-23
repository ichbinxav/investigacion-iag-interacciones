"Escribe examinador.py y mundos_corregido.py a partir de los originales de automejora/maquina (que no se tocan). Falla si el original cambia."
import os
Q = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(Q, '..', '..', 'automejora', 'maquina')
def cambia(e, s, pares):
    t = open(os.path.join(O, e)).read()
    for a, b in pares: assert t.count(a) == 1, (e, a[:60], t.count(a)); t = t.replace(a, b)
    open(os.path.join(Q, s), 'w').write(t)
cambia('examinador.py', 'examinador.py', [
 ("def _salta(*_): raise Tope()\n", '''def _salta(*_): raise Tope()
class TopeExamen(Exception): pass
class Reloj:
    "auditoria 04: el tope de REGLAS solo cuenta lo que se cobra. Cada llamada a la maquina corre con lo que le queda; examinar lleva un seguro aparte"
    def __init__(s): s.queda = TOPE; s.ex = 0.
    def corre(s, f, gasta=True, examen=False):
        signal.setitimer(signal.ITIMER_PROF, 4 * TOPE if examen else max(s.queda, 1e-3)); t = time.process_time()
        try: r = f()
        except Tope:
            if examen: raise TopeExamen()
            raise
        finally: signal.setitimer(signal.ITIMER_PROF, 0); d = time.process_time() - t
        if examen: s.ex += d
        elif gasta: s.queda -= d
        return r, d
'''),
 ("signal.signal(signal.SIGPROF, _salta); signal.setitimer(signal.ITIMER_PROF, TOPE); c0 = time.process_time; ant = 0", "signal.signal(signal.SIGPROF, _salta); R = Reloj(); ant = 0"),
 ("t = c0(); mq.nuevo_mundo(); ent += c0() - t", "ent += R.corre(mq.nuevo_mundo)[1]"),
 ("t = c0(); mq.explora(env); seg += c0() - t; assert", "seg += R.corre(lambda: mq.explora(env))[1]; assert"),
 ("t = c0(); cp.cierra(); tc = c0() - t; x, j = nota(cp, Q)", "tc = R.corre(cp.cierra, gasta=False)[1]; (x, j), _ = R.corre(lambda: nota(cp, Q), examen=True)"),
 ("if vive: mq.cierra(); t = c0(); mq.fin_mundo(); ent += c0() - t", "if vive: R.corre(mq.cierra); ent += R.corre(mq.fin_mundo)[1]"),
 ("err = 'tope' if isinstance(e, Tope) else", "err = 'tope' if isinstance(e, Tope) else 'tope del examen' if isinstance(e, TopeExamen) else"),
 ("entre=ent, error=err)", "entre=ent, seg_examen=R.ex, error=err)")])
cambia('mundos_practica.py', 'mundos_corregido.py', [
 ('"la misma operacion salvo orden de variables, desplazamiento, signo o un disfraz que la Inventora sabe quitar"\n',
  '"la misma operacion salvo orden de variables, desplazamiento, signo o un disfraz. Auditoria 04: simetrica (antes igual(T-max, T) y igual(T, T-max) no coincidian)"\n    return _igual(S_, T) or _igual(T, S_)\ndef _igual(S_, T):\n'),
 ("    return lambda s, p, pa, t: int(T[tuple(valor(u, s) if q == k else s[j] for q, j in enumerate(v))] + c) % K\ndef pasado",
  "    f = lambda s, p, pa, t: int(T[tuple(valor(u, s) if q == k else s[j] for q, j in enumerate(v))] + c) % K; f.dentro = u[:3]; return f\ndef pasado"),
 ("(T, r); f = mete(f, r) if r.random() < .5 else f; z = huella(f)", "(T, r); de = getattr(f, 'dentro', None); f = mete(f, r) if r.random() < .5 else f; z = huella(f)"),
 ("                    if hasattr(f, 'par') and q != 'tirar': vistas.add((k, f.par))\n", "                    if hasattr(f, 'par') and q != 'tirar': vistas.add((k, f.par))\n                    if de and q != 'tirar': vistas.add((k, de))\n"),
 ("    r = np.random.default_rng([8200, v]); turno = it.count()\n    def hace(r):\n        k = next(turno) % 6\n", "    r = np.random.default_rng([8200, v]); turno = it.count(); base = [0]\n    def hace(r):\n        k = (base[0] + next(turno) % 2) % 6                                                        # un mundo rechazado repite sus dos operaciones\n"),
 ("    return [mundo_con(r, hace, 'cerca') for _ in range(n)]", "    o = []\n    for q in range(n): base[0] = 2 * q; o.append(mundo_con(r, hace, 'cerca'))\n    return o"),
 ("r = np.random.default_rng([8300, v]); turno = it.count(); return [mundo_con(r, lambda r: SEXTO[tipo](L[next(turno) % 6], r, L), 'sexto_' + tipo) for _ in range(n)]",
  "r = np.random.default_rng([8300, v]); turno = it.count(); return [mundo_con(r, lambda r, q=q: SEXTO[tipo](L[(2 * q + next(turno) % 2) % 6], r, L), 'sexto_' + tipo) for q in range(n)]")])
