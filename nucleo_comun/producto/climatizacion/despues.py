"""Diagnóstico POSTERIOR al examen: no estaba en el criterio."""
import json
from prueba import *
import ad_clima
R = json.load(open('resultados.json')); S = {}
# a) ventana abierta: fallos sin aviso y retraso del aviso
for ed in ED:
    p = ED[ed]; ep = sil = 0; ret = []
    for A, G, x in mundo(ed, 60, 3, 3, True):
        lo = hi = x; u = 1; abierto = None
        for k in range(len(A)):
            if k:
                lo = paso(p, lo, u, p['a'][0], 0.); hi = paso(p, hi, u, p['a'][1], p['g'])
            if k == 0 or (hi > H + .5 if u else lo < L - .5):
                if not (lo - 1e-9 <= x <= hi + 1e-9) and abierto is not None: ret.append(k - abierto); abierto = None
                elif abierto is not None: sil += 1; abierto = None
                lo = hi = x; u = 1 if x < L else 0 if x > H else u
            if ((u and x > H + .5) or (not u and x < L - .5)) and abierto is None: ep += 1; abierto = k
            x = paso(p, x, u, A[k], G[k])
    S[ed + '_ventana'] = dict(episodios_de_fallo=ep, sin_aviso=sil, retraso_mediano_min=float(np.median(ret)), retraso_max_min=max(ret))
# b) mismo resultado pasando por el núcleo congelado
for ed in ED:
    p = ED[ed]; tot = mal = 0; dias = 0
    for A, G, x in mundo(ed, 4, 1, 9):
        a, b, u, dias = -99., 99., 1, dias + 1
        for k in range(len(A)):
            n = ad_clima.POL.corre(ad_clima.AD, ad_clima.nucleo.Nodo(ad_clima.AD, ad_clima.AD.inicio((a, b, u, x)), 0, 0.))
            a, b = n.e[0], n.e[1]; tot += n.g; v = ad_clima.orden(a, u); mal += v != ad_clima.orden(x, u); u = v
            x = paso(p, x, u, A[k], G[k]); a = paso(p, a, u, p['a'][0], 0.); b = paso(p, b, u, p['a'][1], p['g'])
    ref = np.mean([corre(ed, c, None, 0., True)[0] for c in mundo(ed, 4, 1, 9)])
    S[ed + '_nucleo'] = dict(lect_dia=tot / dias, directo=float(ref), decisiones_distintas=mal)
# c) batería, con la tabla publicada para LoRa (mJ): (radio, activo, reposo de 15 min). 0,5 mJ por despertar sin emitir = supuesto
for nom, (tx, act, rep) in dict(SF7=(4.36, .5, 160.38), SF12=(380.73, 12.25, 160.22)).items():
    for ed in ED:
        r, x = R[ed + '_delta0.5'], R[ed + '_delta0.0']; e = lambda lec, env: rep * 96 + (lec - env) * .5 + env * (tx + act)
        c, d = r['certificado'], x['cada_minuto']
        S[f'bateria_{nom}_{ed}'] = {k: round(v) for k, v in dict(cada_15_min=e(96, 96), fijo_ajustado=e(*[r['fijo_ajustado']['lect_dia']] * 2), certificado_envia_todo=e(*[c['lect_dia']] * 2), local_cada_min_envia_cambios=e(1440, d['cambios_dia']), certificado_local_envia_cambios=e(x['certificado']['lect_dia'], d['cambios_dia'])).items()}
# d) identidad de energía: diferencia de calor frente a diferencia de T media × 24 / tau
for ed in ED:
    r = R[ed + '_delta0.5']; f, c = r['fijo_ajustado'], r['certificado']
    S[ed + '_balance'] = dict(dif_calor=round(f['calor_grados_dia'] - c['calor_grados_dia'], 3), previsto=round((f['T_media'] - c['T_media']) * 24 / ED[ed]['tau'], 3))
json.dump(S, open('despues.json', 'w'), indent=1, ensure_ascii=False)
for k, v in S.items(): print(k, v)
