"""Ejecuta la cabecera congelada de intercambio.py (calibracion de escalas y plan b3-m15) y guarda plan y escalas."""
import sys, json, numpy as np
from pathlib import Path
W = Path(__file__).resolve().parent; SAL = Path(sys.argv[1]); disp = sys.argv[2] if len(sys.argv) > 2 else 'mps'
INT = Path('/Users/xavimartinezcontero/Library/Application Support/Claude/scratch-workspaces/ad246413-3b45-4d2e-a0b7-d16754450972/affbb7eb-a80a-41d0-b800-56ee458664fb/scratch-2026-12-22-bc9e4d/intercambios_05B')
src = (INT / 'intercambio.py').read_text(); corte = "log('cuantizando partida')"; assert src.count(corte) == 1
x = "DEV = 'mps' if torch.backends.mps.is_available() else 'cpu'"; assert src.count(x) == 1
src = src.split(corte)[0].replace(x, f"DEV = '{disp}'")
if disp == 'cpu':      # solo para probar el codigo: una ventana de calibracion en vez de 12; no se usa en ningun resultado
    for u, v in (('in cal[:4]:', 'in cal[:1]:'), ('for ids in cal:', 'for ids in cal[:1]:')): assert src.count(u) == 1; src = src.replace(u, v)
sys.path.insert(0, str(W)); from magro import carga, memoria
class Trozos:                                   # misma cuenta, pero sin una copia entera del tensor en float32
    def __init__(s, w): s.w = w
    def __getitem__(s, k): return s.w[k].float().cpu().numpy()
def cambia(u, v):
    global src; assert src.count(u) == 1, u; src = src.replace(u, v)
cambia('wc = w.float().cpu().numpy()', 'wc = Trozos(w)')
i = src.index('m = AutoModelForCausalLM.from_pretrained('); j = src.index('m.config.use_cache', i); src = src[:i] + 'm = carga(modelpath, DEV); ' + src[j:]
cambia("DEV = '" + disp + "'", "DEV = '" + disp + "'; VEN = np.load('" + str(W / 'ventanas.npz') + "')")
i = src.index('tok = AutoTokenizer'); j = src.index('\n', i); src = src[:i] + src[j:]
cambia("cal, ch = datos('cal', 12, 128)", "cal = torch.tensor(VEN['escalas'])"); cambia("todas, dh = datos('dev', 152, a.longitud)", "todas = torch.tensor(VEN['viejas']); dh = 'comprobado en datos.py'")
sys.argv = ['intercambio.py', '--previas', 'no-se-usa', '--out', str(SAL)]
exec(compile(src, 'intercambio.py', 'exec'))
np.savez(SAL / 'escalas.npz', **escalas)
json.dump(dict(plan={n: [list(map(int, t)) for t in v] for n, v in plan.items()}, bytes_base=int(bytes_base), parametros=N,
               grupos=grupos, dispositivo=disp, coste_plan={n: int(coste_plan(n, bits_base(n))) for n in plan}, fuera_del_plan=int(bytes_base - sum(coste_plan(n, bits_base(n)) for n in plan))), open(SAL / 'plan.json', 'w'))
log('memoria GB', round(memoria(), 2), 'bytes_base', bytes_base); assert disp == 'cpu' or bytes_base == 185250503
