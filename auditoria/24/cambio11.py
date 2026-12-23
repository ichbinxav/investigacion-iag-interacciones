"""Criterio 5 con votos reales: aviso de cambios y coste de auditar, versión 1 frente a 1.1. Uso: py.sh cambio11.py dev|examen v1|corta|variable|v1corta
Cada configuración usa la política «ventaja 3». Los votos auditados se cortan cuando el veredicto es seguro (salvo v1). Casos remuestreados con reposición: antes, todos; después, los difíciles (acuerdo < 0,9)."""
import sys, os, json, random, numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(AQ + '/../../nucleo_comun'); sys.path[:0] = [R, AQ]
import nucleo as N, nucleo11 as M, banco as B, ad_votos
class Votos(ad_votos.Votos):
    def veredicto(s, parada, e):
        """Solo mira los votos ya pedidos y cuántos quedan (el tamaño del panel se conoce de antemano)."""
        j = parada[2].index(max(parada[2])); d = max(x for i, x in enumerate(e[2]) if i != j) - e[2][j]; q = len(s.v[e[0]]) - e[1]
        return 0 if d <= -q else 1 if d > q else None
ad = Votos(R + '/datos/votos.npz'); D, E = B.reparto('votos', ad); I = D if sys.argv[1] == 'dev' else E; pol = N.Politica(tipo='regla', rasgo=0, signo=1, umbral=3., accion='voto')
if sys.argv[1] == 'comprueba':
    t = c = 0; mal = 0
    for i in D:
        n = pol.corre(ad, M.Nodo(ad, ad.inicio(i), 0, 0., False), False); m = n; f = ad.veredicto(n.e, m.e)
        while f is None: m = m.hijo(ad, 'voto', False); f = ad.veredicto(n.e, m.e)
        mal += f != ad.fallo(n.e); t += len(ad.v[i]) - n.g; c += m.g - n.g
    print('veredictos distintos', mal, 'de', len(D), '| votos extra por auditoría: entera %.2f, cortada %.2f' % (t / len(D), c / len(D))); sys.exit()
CF = dict(v1=lambda s: N.Ejecutor(sin, pol, .01, semilla=s), corta=lambda s: M.Ejecutor(ad, pol, .01, semilla=s), variable=lambda s: M.Ejecutor(ad, pol, .01, auditoria=.025, alta=.5, semilla=s), doble=lambda s: M.Ejecutor(ad, pol, .01, auditoria=.1, semilla=s))
sin = ad_votos.Votos(R + '/datos/votos.npz'); acu = [np.bincount(v, minlength=10).max() / len(v) for v in ad.v]; dif = [i for i in I if acu[i] < .9]
nom = sys.argv[2]; falsas = 0; gasto = base = 0; det = []; dan = []; previo = 0; ini, fin = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (0, 40)
co = {i: pol.corre(ad, M.Nodo(ad, ad.inicio(i), 0, 0., False), False).g for i in I}
for s in range(ini, fin):
    g = random.Random(s); m = CF[nom](5000 + s)
    for i in g.choices(I, k=len(I)): gasto += m.caso(i)[1]; base += co[i]
    if m.alarma: falsas += 1; continue
    n = e = 0
    while not m.alarma and n < 10000: x, _ = m.caso(g.choice(dif)); e += ad.fallo(x.e); n += 1
    det.append(n if m.alarma else np.inf); dan.append(e)
o = dict(mitad=sys.argv[1], config=nom, semillas=[ini, fin], retrasos=det, falsas_en_tramo_bueno=falsas, casos_tramo_bueno=len(I), avisa_antes_de_10000=float(np.mean(np.isfinite(det))), avisa_antes_de_5000=float(np.mean(np.array(det) <= 5000)), mediana=float(np.median(det)), p90=float(np.quantile(det, .9, method='higher')), fallos_antes=float(np.median(dan)), sobrecoste=gasto / base - 1, riesgo_despues=float(np.mean([ad.fallo(pol.corre(ad, M.Nodo(ad, ad.inicio(i), 0, 0., False), False).e) for i in dif])))
open(AQ + '/cambio11.jsonl', 'a').write(json.dumps(o) + '\n'); print(json.dumps(o))
