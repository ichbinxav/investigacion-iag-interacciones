#!/usr/bin/env python3
"""Curva tasa-perplejidad, descomposicion del error irreducible y potencia."""
import json, math, sys
from pathlib import Path
import numpy as np

CAMP = Path('/Users/xavimartinezcontero/Documents/Codex/2026-12-22'
            '/quiero-que-ejecutes-la-campa-a/outputs/Benchmarks/Mac_Qwen/WeightLab_barrido')
MIO = Path(__file__).resolve().parents[2] / 'campana_4bits'


def cargar(stage):
    """Todas las corridas de un stage: campana (solo dev) + mias."""
    r = {}
    bases = [CAMP / stage] if stage == 'dev' else []
    bases.append(MIO / stage)
    for base in bases:
        if not base.is_dir():
            continue
        for d in sorted(base.iterdir()):
            f = d / 'result.json'
            if not f.is_file():
                continue
            j = json.loads(f.read_text())
            r[(d.name, base == MIO / stage)] = j
    return r


def ci(v, k=1.96):
    v = np.asarray(v, float); mu = v.mean(); ee = v.std(ddof=1) / math.sqrt(len(v))
    return math.exp(mu), math.exp(mu - k * ee), math.exp(mu + k * ee), mu, ee


def pareado(x, y, k=1.96):
    d = np.asarray(x, float) - np.asarray(y, float)
    mu = d.mean(); ee = d.std(ddof=1) / math.sqrt(len(d))
    return (100 * (math.exp(mu) - 1), 100 * (math.exp(mu - k * ee) - 1),
            100 * (math.exp(mu + k * ee) - 1), mu, ee, mu / ee)


dev = cargar('dev'); test = cargar('test')

# ---------------------------------------------------- 1. seleccion por presupuesto
print('=' * 100)
print('SELECCION (dev, raw_ppl minima; empate por mascara menor) -- regla de barrido.py')
print('=' * 100)
porb = {}
for (tag, mio), j in dev.items():
    if tag == 'bf16':
        continue
    porb.setdefault(j['target_bits'], []).append((j['raw_ppl'], j['mask'], mio))
plan_mascaras = {2.5: 32, 2.75: 32, 3.0: 32, 3.25: 32, 3.5: 32, 4.0: 3, 4.25: 3}
fuera_de_plan = {4.35}   # anadida despues: se muestra, pero no se elige ni entra en el plan
elegidas = {}
print(f"{'bits':>6s} {'masc. hechas':>13s} {'/plan':>6s} {'elegida':>8s} {'dev raw_ppl':>13s}  completo")
for b in sorted(porb):
    if b in fuera_de_plan:
        print(f'{b:6.2f}  fuera del plan: ' + ', '.join(f'm{m:02d} {p:.4f}' for p, m, _ in sorted(porb[b])))
        continue
    v = sorted(porb[b]); elegidas[b] = v[0][1]
    comp = len(porb[b]) == plan_mascaras[b]
    print(f'{b:6.2f} {len(porb[b]):13d} {plan_mascaras[b]:6d} {v[0][1]:8d} {v[0][0]:13.4f}  '
      f'{"SI" if comp else "NO -- seleccion no cerrada"}')

# ---------------------------------------------------- 2. numero preinscrito
print()
print('=' * 100)
print('NUMERO PREINSCRITO: relative_ppl_change_2_5_against_4_percent')
print('  barrido.py:41  ->  100*(tested[2.5]/tested[4]-1),  tested[b]=result.json["raw_ppl"] del stage test')
print('=' * 100)
t25 = test[('b2.5-m15', True)]; t4 = test[('b4-m31', True)]; t16 = test[('bf16', True)]
print(f'  tested[2.50] = {t25["raw_ppl"]!r}   (mascara {t25["mask"]}, {t25["payload_bytes"]} B, '
      f'{t25["effective_bits"]:.6f} bits/peso)')
print(f'  tested[4.00] = {t4["raw_ppl"]!r}   (mascara {t4["mask"]}, {t4["payload_bytes"]} B, '
      f'{t4["effective_bits"]:.6f} bits/peso)')
q = t25['raw_ppl'] / t4['raw_ppl']
print(f'  cociente     = {q!r}')
print(f'  -1           = {q-1!r}')
print(f'  x100         = {100*(q-1)!r}')
print(f'\n  >>> relative_ppl_change_2_5_against_4_percent = {100*(q-1):.4f} %')
r = pareado(t25['raw_window_nll'], t4['raw_window_nll'])
print(f'  IC95 pareado (128 ventanas): [{r[1]:+.2f} %, {r[2]:+.2f} %]   t = {r[5]:+.1f}')

# el analogo en dev, por si se quiere comparar
d25 = dev[('b2.5-m15', False)]; d4 = dev[('b4-m31', True)]
print(f'\n  (analogo en dev, 24 ventanas, NO es lo preinscrito: '
      f'{100*(d25["raw_ppl"]/d4["raw_ppl"]-1):.4f} %)')

# ---------------------------------------------------- 3. curva tasa-perplejidad
for stage, dd, ref in (('dev', dev, dev[('bf16', False)]), ('test', test, t16)):
    print()
    print('=' * 100)
    print(f'CURVA TASA-PERPLEJIDAD -- stage {stage} ({ref["scored_windows"]} ventanas x '
          f'{ref["window_token_count"]} tokens)')
    print('=' * 100)
    print(f"{'bits_obj':>8s} {'masc':>5s} {'bytes':>10s} {'MB':>8s} {'bits/peso':>10s} "
          f"{'raw_ppl':>10s} {'IC95':>20s} {'acc':>7s} {'vs bf16':>10s} {'IC95 pareado':>22s} {'fuente':>8s}")
    filas = []
    for (tag, mio), j in dd.items():
        if tag == 'bf16':
            continue
        if stage == 'dev' and j['mask'] != elegidas.get(j['target_bits']):
            continue
        filas.append((j['target_bits'], j, mio))
    for b, j, mio in sorted(filas):
        p, lo, hi, _, _ = ci(j['raw_window_nll'])
        g = pareado(j['raw_window_nll'], ref['raw_window_nll'])
        print(f'{b:8.2f} {j["mask"]:5d} {j["payload_bytes"]:10d} '
              f'{j["payload_bytes"]/2**20:8.2f} {j["effective_bits"]:10.6f} {p:10.4f} '
              f'[{lo:8.3f},{hi:8.3f}] {j["accuracy"]:7.4f} {g[0]:+9.2f}% '
              f'[{g[1]:+8.2f},{g[2]:+8.2f}] {"NUEVA" if mio else "campana":>8s}')
    p, lo, hi, _, _ = ci(ref['raw_window_nll'])
    print(f'{16.0:8.2f} {"-":>5s} {"-":>10s} {942.3:8.2f} {16.0:10.6f} {p:10.4f} '
          f'[{lo:8.3f},{hi:8.3f}] {ref["accuracy"]:7.4f} {0.0:+9.2f}% {"":>22s} {"campana" if stage=="dev" else "NUEVA":>8s}')

# ---------------------------------------------------- 4. error irreducible
print()
print('=' * 100)
print('ERROR IRREDUCIBLE DEL CODEC (4,25 bits ~ techo del formato) -- descomposicion en ln PPL')
print('=' * 100)
for stage, dd, ref, nv in (('dev', dev, dev[('bf16', False)], 24), ('test', test, t16, 128)):
    k425 = ('b4.25-m%02d' % elegidas[4.25], True)
    if k425 not in dd:
        print(f'  [{stage}] falta la corrida a 4,25 -> pendiente'); continue
    j425 = dd[k425]
    base = np.array(ref['raw_window_nll'])
    irr = np.array(j425['raw_window_nll']) - base
    mu_irr = irr.mean()
    print(f'\n  --- stage {stage} ({nv} ventanas) ---')
    print(f'  irreducible (4,25 vs BF16): dlnPPL = {mu_irr:+.5f}  '
          f'-> {100*(math.exp(mu_irr)-1):+.2f} % de PPL')
    for b in sorted([x for x in elegidas if x <= 4.0]):
        k = ('b%g-m%02d' % (b, elegidas[b]), None)
        cand = [kk for kk in dd if kk[0] == 'b%g-m%02d' % (b, elegidas[b])]
        if not cand:
            continue
        jj = dd[cand[0]]
        tot = np.array(jj['raw_window_nll']) - base
        mu_tot = tot.mean()
        if mu_tot <= 0:
            continue
        frac = mu_irr / mu_tot
        d = tot - irr; ee = d.std(ddof=1) / math.sqrt(len(d))
        print(f'  {b:5.2f} bits (m{elegidas[b]:02d}): total dlnPPL = {mu_tot:+.5f} '
              f'({100*(math.exp(mu_tot)-1):+8.2f} %)  | irreducible {100*frac:5.1f} %  '
              f'| falta de presupuesto {100*(1-frac):5.1f} % (dlnPPL {mu_tot-mu_irr:+.5f}, '
              f'ee {ee:.5f}, t {(mu_tot-mu_irr)/ee:+.1f})')

# ---------------------------------------------------- 5. reparto de bits a 4,25
print()
print('=' * 100)
print('REPARTO DE BITS DEL PLAN (de records.json; teselas de 128 filas, grupos de 128 pesos)')
print('=' * 100)
nuevas = json.loads((MIO / 'work' / 'nuevas.json').read_text())
print(f"{'corrida':22s} {'teselas b2':>10s} {'b3':>7s} {'b4':>7s} {'% teselas b4':>13s} "
      f"{'% grupos b4':>12s} {'% pesos b4':>11s}")
for f in nuevas:
    if 'hist' not in f:
        continue
    h = f['hist']; g = f['grupos_por_b']; w = f['pesos_por_b']
    tt = sum(h.values()); tg = sum(g.values()); tw = sum(w.values())
    print(f"{f['stage']+'/'+f['etiqueta']:22s} {h.get('2',h.get(2,0)):10d} "
          f"{h.get('3',h.get(3,0)):7d} {h.get('4',h.get(4,0)):7d} "
          f"{100*h.get('4',h.get(4,0))/tt:12.2f}% {100*g.get('4',g.get(4,0))/tg:11.2f}% "
          f"{100*w.get('4',w.get(4,0))/tw:10.2f}%")
