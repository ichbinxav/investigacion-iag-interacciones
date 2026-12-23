"""Salidas que nadie guardo: compara lo recalculado con las cifras escritas en los INFORME.md (redondeadas)."""
import re; from pathlib import Path
M = Path(__file__).resolve().parent; R = M.parent.parent; ok = n = 0
f = lambda s: float(s.replace('−', '-').replace(',', '.').replace('+', ''))
def ve(que, mio, pub):
    global ok, n; d = len(pub.split(',')[1]) if ',' in pub else 0; b = abs(mio - f(pub)) <= .5 * 10 ** -d * 1.001; ok += b; n += 1; print('BIEN ' if b else 'OJO  ', que, mio, pub)
rr = (M / 'salidas_rescate/rondas_resumen.txt').read_text(); I = (R / 'rondas_05B/INFORME.md').read_text()
for l in rr.splitlines():
    c = [x.strip() for x in l.split('|')[1:-1]]
    if len(c) == 9 and c[0] in '1235':
        p = [x.strip() for x in re.search(rf'^\| {c[0]}[ ,].*$', I, re.M).group().split('|')[1:-1]]; v = eval(c[6]); ve(f'ronda {c[0]} cambios', float(c[3]), p[1]); ve(f'ronda {c[0]} calibracion', float(c[5]), p[2].split(' ')[0]); q = re.findall(r'[−+]\d+,\d+', p[3])
        for a, b in zip(v, q): ve(f'ronda {c[0]} validacion', a, b)
for k, p in (('cambiado', '0,63'), ('contiguo', '0,996'), ('lejano', '0,999')): ve('deriva ' + k, float(re.search(k + r' n \d+ correlacion (\S+)', rr).group(1)), p); assert p in I
V = (R / 'vectores_05B/INFORME.md').read_text(); two, three = (M / 'salidas_rescate/vectores_fase1.txt').read_text().split('\nb 3 ')
g = lambda s, t: float(re.search(r'^' + re.escape(t) + r'\s.*?(\d\.\d{3}) \(n', s, re.M).group(1))
for t, p in (('rejilla 4 est. r=1 tabla aprendida + diag', '4 estados, tabla aprendida'), ('TCQ 64 est. tabla actual + diag', '64 estados, tabla del códec'), ('rejilla 16 est. r=1 tabla aprendida + diag', '16 estados, tabla aprendida'), ('rejilla 64 est. r=1 tabla aprendida + diag', '**64 estados, tabla aprendida**'), ('rejilla 256 est. r=1 tabla aprendida + diag', '256 estados, tabla aprendida'), ('E8P en contenedor del codec + diag', 'E8P en el contenedor del códec'), ('QuIP# E8P doble + diag', 'QuIP# (Hadamard')):
    c = [x.strip(' *') for x in re.search(r'^\| ' + re.escape(p) + r'.*$', V, re.M).group().split('|')[1:-1]]; ve('fase1 b2 ' + t, g(two, t), c[1]); ve('fase1 b3 ' + t, g(three, t), c[2])
A = (R / 'AUDITORIA_WEIGHTLAB.md').read_text(); s = (M / 'salidas_rescate/ideas_sintetico.txt').read_text(); a = list(map(int, re.search(r'individual (\d+) convexa redondeada (\d+)', s).groups())); ve('sintetico individual', a[0], '30'); ve('sintetico convexa', a[1], '77'); assert 'llega al óptimo en 77, frente a 30' in A
k = (M / 'salidas_rescate/cuatro_bits_potencia.txt').read_text()
for t, p in (('2.5-m15 / 4-m31  ', '276,69'), ('4-m31 vs BF16  ', '17,5'), ('4.25-m31 vs BF16', '12,0'), ('2.5-m15 vs BF16', '342,7')): ve('4 bits ' + t, float(re.search(re.escape(t.strip()) + r'.*?\s128\s+\S+\s+\S+\s+\S+\s+(\S+)', k).group(1)), p); assert p in A, p
print('CASAN', ok, 'de', n)
