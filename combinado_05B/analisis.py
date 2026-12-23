"""Analisis del protocolo. Escrito antes de tener resultados."""
import json, numpy as np
R = np.load('resultados.npz'); B = json.load(open('resumen.json'))['bytes']; L = ('en', 'es', 'zh'); ARM = list(B)
def ic(d, lang):
    r = np.random.default_rng(7); m, s = 0, 0
    for l in np.unique(lang): x = d[lang == l]; m += x.mean() / len(np.unique(lang)); s = s + x[r.integers(0, len(x), (20000, len(x)))].mean(1) / len(np.unique(lang))
    return [100 * (np.exp(z) - 1) for z in (m, *np.quantile(s, [.025, .975]))]
S = {}; f2 = lambda q: '%+.2f%% [%+.2f, %+.2f]' % tuple(q)
for f in ('examen', 'noticias'):
    lang = R[f + '.idioma']; P = {a: R[f'{f}.nll.{a}'].astype('d').mean(1) for a in ARM}; S[f] = {}
    for g in ('todos',) + L:
        k = np.ones(len(lang), bool) if g == 'todos' else lang == g; print(f'\n{f} / {g} ({k.sum()} documentos)')
        for a in ARM:
            q = ic(P[a][k] - P['original'][k], lang[k]); S[f][g + '.' + a] = q
            print(f"  {a:12s} {B[a]/1e6:7.1f} MB PPL {np.exp(np.mean([P[a][k & (lang == l)].mean() for l in np.unique(lang[k])])):9.3f} acierto {100*R[f'{f}.ok.{a}'][k].mean():.2f}%  frente al original {f2(q)}")
        for x, y in (('actual', 'uniforme'), ('vocab', 'actual'), ('capas', 'actual'), ('ambos', 'actual'), ('ambos', 'vocab'), ('ambos', 'capas'), ('ambos', 'uniforme'), ('vocab', 'vocab_en'), ('ambos', 'gptq'), ('ambos', 'awq'), ('ambos', 'gptq_tabla5')):
            q = ic(P[x][k] - P[y][k], lang[k]); S[f][f'{g}.{x}-{y}'] = q; print(f'    {x} frente a {y}: {f2(q)}')
        q = ic((P['ambos'] - P['vocab'] - P['capas'] + P['actual'])[k], lang[k]); S[f][g + '.interaccion'] = q; print('    interaccion (0 = se suman exactamente; positivo = se solapan):', f2(q))
    print('\n  daño por puesto de frecuencia de la palabra que toca predecir, en la calibracion de tres idiomas (ln de perdida frente al original; equivale a 6, 4 y 2-3 bits solo en vocab y ambos)')
    for l in L:
        k = lang == l; r = R[f + '.rango'][k]
        for n, lo, hi in (('1-8192', 0, 8192), ('8193-40273', 8192, 40273), ('resto', 40273, 10**9)):
            z = (r >= lo) & (r < hi); print(f'   {l} {n:9s} {100*z.mean():5.1f}% de casos', {a: round(float((R[f"{f}.nll.{a}"][k] - R[f"{f}.nll.original"][k])[z].mean()), 3) for a in ('actual', 'vocab', 'vocab_en', 'ambos')} if z.any() else '')
e = S['examen']; mejor = min(('gptq', 'awq'), key=lambda a: e['todos.' + a][0])
d = lambda q: 'no daña' if q[2] < 1 else 'daña' if q[1] > 0 else 'no concluyente'
i = e['todos.interaccion']; ln = lambda k: np.log(1 + e['todos.' + k][0] / 100)
print('\nCADA MEJORA APORTA SOBRE LA OTRA:', e['todos.ambos-vocab'][2] < 0 and e['todos.ambos-capas'][2] < 0, '| SOLAPAMIENTO:', 'se solapan' if i[1] > 0 else 'se refuerzan' if i[2] < 0 else 'no detectado', f2(i))
for x, y in (('capas', 'vocab'), ('vocab', 'capas')):
    if e[f'todos.{x}-actual'][2] < 0: print(f'  parte de la mejora de {x} que queda al añadirla sobre {y}: {100*ln("ambos-"+y)/ln(x+"-actual"):.0f} %')
print('DAÑO POR IDIOMA (4 frente a 1, margen +1 %):', {l: d(e[l + '.ambos-actual']) for l in L}, '| META <2 % frente a', mejor, ':', e['todos.ambos-' + mejor][2] < 2)
json.dump(S, open('analisis.json', 'w'), indent=1)
