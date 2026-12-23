"""Elecciones para el núcleo (tramo, separación entre casos, acciones), SOLO con el primer tercio. Uso: desarrollo_nucleo.py serie variante…"""
import sys, time, json, numpy as np
import examen as X, ad_sensores_desarrollo as A; X.Sensores = A.Sensores
S = A.Sensores; MITAD = A.N.Politica(tipo='regla', rasgo=0, signo=0, umbral=1, accion='mitad'); L0 = S.longitudes
V = {'32_solapa': (32, 0, None), '32_sep': (32, 32, None), '16_sep': (16, 16, None), '16_pocas': (16, 16, ('mitad', 'menos', 'mas')), '32_pocas': (32, 32, ('mitad', 'menos', 'mas')), '8_pocas': (8, 8, ('mitad', 'menos', 'mas')), '64_sep': (64, 64, None),
     '8_dos': (8, 8, ('mitad', 'una')), '32_dos': (32, 32, ('mitad', 'una')), '8_saltos': (8, 8, ('mitad', 'corta', 'larga')), '32_saltos': (32, 32, ('mitad', 'corta', 'larga'))}
serie = sys.argv[1]; b, t = X.bits(serie); b = b[:t]
for v in sys.argv[2:]:
    L, paso, acc = V[v]; S.__init__.__defaults__ = (L,)
    S.longitudes = L0 if not acc else (lambda s, e: {a: l for a, l in L0(s, e).items() if a in acc})
    r = []; t0 = time.time()
    for f, g in ((.5, .75), (.75, 1)):
        c = b[:int(f * t)]; ad = S(c, c, lambda i, j: bool(c[i:j].any())); ps = paso or max(1, len(c) // 400)
        pol = A.N.aprende(ad, range(0, len(c) - 1, ps), riesgo=.01)
        r += [(X.prueba(b[:int(g * t)], int(f * t), pol)[0], X.prueba(b[:int(g * t)], int(f * t), MITAD)[0], pol.d.get('accion', 'tabla'))]
    print(json.dumps(dict(serie=serie, v=v, r=r, seg=round(time.time() - t0, 1))), flush=True)
