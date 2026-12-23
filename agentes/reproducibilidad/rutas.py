"""Extrae de los programas de cada prueba las rutas absolutas y direcciones que leen, y mira si estan en disco. Solo lectura."""
import re, json
from pathlib import Path
M = Path(__file__).resolve().parent; R = M.parent.parent
D = [p.name for p in sorted(R.iterdir()) if p.is_dir() and (p.name.endswith('_05B') or p.name in ('wl27_prueba', 'wl28_salida', 'votos_cifar10h', 'tres_ideas', 'campana_4bits', 'codec_contra_estandar', 'politicas_contexto'))]
pat = re.compile(r"(?:/private/tmp|/Users)/[^\"'\n;|><)}]*|https?://[^\"'\s)]+")
O = {}
for d in D:
    for f in sorted((R / d).rglob('*')):
        if f.suffix in ('.py', '.sh', '.zsh') and '__pycache__' not in str(f):
            for x in pat.findall(f.read_text(errors='replace')):
                x = x.rstrip(' ,:$`').split(' --')[0].split(' -I')[0]
                if x.startswith('/Users') and 'Application Support' not in x: x = x.split(' ')[0]
                if x.startswith('/private'): x = x.split(' ')[0]
                O.setdefault(d, {}).setdefault(x, []).append(str(f.relative_to(R / d)))
for d, v in O.items():
    print('\n##', d)
    for x, fs in sorted(v.items()): print('  ', 'WEB ' if x.startswith('http') else 'ESTA' if Path(x).exists() else 'NO  ', x[-120:].replace('/private/tmp/claude-501/s/042050857586/scratchpad', 'SCRATCH'), '<-', len(fs), fs[0])
