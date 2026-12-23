"""Modelo, codificacion por teselas desde los pesos originales, bytes exactos y medidas guardadas en disco."""
import json, math, hashlib, os, sys, time, threading, importlib.util
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np, torch
from safetensors import safe_open
sys.path.insert(0, str(Path(__file__).resolve().parent)); from magro import Qwen2, memoria, suelta
W = Path(__file__).resolve().parent
CAMP = Path('/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/work/mac_campaign')
S = Path('/private/tmp/claude-501/s/042050857586/scratchpad')
INT = Path('/Users/xavimartinezcontero/Library/Application Support/Claude/scratch-workspaces/ad246413-3b45-4d2e-a0b7-d16754450972/affbb7eb-a80a-41d0-b800-56ee458664fb/scratch-2026-12-22-bc9e4d/intercambios_05B')
_s = importlib.util.spec_from_file_location('codec6', S / 'cabeza/lib/codec.py'); codec = importlib.util.module_from_spec(_s); _s.loader.exec_module(codec)
BMIN, BMAX = 2, 6
EMB = 'model.embed_tokens.weight'
torch.set_num_threads(2); torch.set_grad_enabled(False)
def log(*x): print(f'[{time.strftime("%H:%M:%S")}]', *x, flush=True)
class SinTiempo(Exception): pass

class Plan:
    """Un reparto es un dict tensor -> vector int8 con la anchura de cada tesela de 128 filas."""
    def __init__(s, d):
        j = json.load(open(Path(d) / 'plan.json')); s.j = j; s.N = j['parametros']; s.fuera = j['fuera_del_plan']
        s.tes = {n: [(i, R) for i, R, b in v] for n, v in j['plan'].items()}
        s.partida = {n: np.array([b for i, R, b in v], np.int8) for n, v in j['plan'].items()}
        s.g = {k: v for k, v in j['grupos'].items() if k != 'embed'}      # vocabulario fijo
        z = np.load(Path(d) / 'escalas.npz'); s.esc = {n: z[n] for n in z.files}
        s.cols = {n: len(s.esc[n]) for n in s.tes}
        s.R = {n: np.array([R for i, R in v]) for n, v in s.tes.items()}
        s.cab = {n: sum(1 + 12 + len(f'weight:{n}:{i}'.encode()) for i, R in v) for n, v in s.tes.items()}
        assert s.bytes(s.partida) == j['bytes_base'], (s.bytes(s.partida), j['bytes_base'])
    def bt(s, n, b): return int((s.R[n] * (s.cols[n] // 128) * (16 * b.astype(int) + 2)).sum()) + s.cab[n]
    def bytes(s, p): return s.fuera + sum(s.bt(n, p[n]) for n in s.tes)
    def mueve(s, p, ch, grupos=None, tope=BMAX):
        g = grupos or s.g; q = dict(p)
        for k, d in ch.items():
            for n in g[k]: q[n] = np.clip(p[n].astype(int) + d, BMIN, tope).astype(np.int8)
        return q
    def id(s, p): return hashlib.sha256(b''.join(n.encode() + p[n].tobytes() for n in sorted(p))).hexdigest()[:16]
    def media(s, p, k, grupos=None):
        ns = (grupos or s.g)[k]; w = [s.R[n] * s.cols[n] for n in ns]
        return float(sum((a * p[n]).sum() for a, n in zip(w, ns)) / sum(a.sum() for a in w))

class Banco:
    def __init__(s, plan, dbf, disp='mps', limite=780, ventanas=None):
        s.t0 = time.time(); s.limite = limite; s.P = plan; s.dev = disp; s.dbf = Path(dbf); s.db = {}; s.nuevas = 0
        if s.dbf.exists():
            for l in open(s.dbf):
                x = json.loads(l); s.db[x['particion'], x['id']] = x
        s.V = ventanas or {k: v for k, v in np.load(W / 'ventanas.npz').items() if k != 'examen'}   # el examen no se carga aqui
        s.f = str(CAMP / 'model/model.safetensors'); s.loc = threading.local(); s.pool = ThreadPoolExecutor(2)
        s.m = Qwen2(CAMP / 'model', disp, torch.float32 if disp == 'cpu' else torch.bfloat16); s.w = s.m.w; s.act = None
    def cod(s, n, i, R, b):
        if not hasattr(s.loc, 'st'): s.loc.st = safe_open(s.f, framework='pt')
        x = s.loc.st.get_slice(n)[i:i + R].float().numpy(); e = s.P.esc[n]
        z, buf = codec.encode(np.ascontiguousarray(x * e), int(b), True, 3)
        assert buf.nbytes == R * (s.P.cols[n] // 128) * (16 * int(b) + 2)
        return torch.from_numpy(z / e).to(torch.bfloat16)
    def escribe(s, n, bits):
        """Codifica el tensor n entero desde el original, por tramos de 64 teselas, y lo copia de una vez."""
        T = s.P.tes[n]; C = s.P.cols[n]
        for a in range(0, len(T), 64):
            tr = T[a:a + 64]; i0 = tr[0][0]; i1 = tr[-1][0] + tr[-1][1]; z = torch.empty((i1 - i0, C), dtype=torch.bfloat16)
            def una(j): i, R = tr[j]; z[i - i0:i - i0 + R] = s.cod(n, i, R, int(bits[a + j]))
            for _ in s.pool.map(una, range(len(tr))): pass
            s.w[n][i0:i1].copy_(z)
            if s.dev == 'mps': torch.mps.synchronize()
    def pon(s, p):
        """Deja p en el modelo. Recodifica, siempre desde el original, los tensores cuyas anchuras cambian."""
        for n in p:
            if s.act is None or n not in s.act or (s.act[n] != p[n]).any(): s.escribe(n, p[n])
        suelta(); s.act = {**(s.act or {}), **{n: v.copy() for n, v in p.items()}}
    def eval(s, X, lote=4, F=1024):
        """Perdida media por ventana. Los logits se calculan por franjas de F filas del vocabulario: MPS necesita ~1,1 GB temporales si se hace de una vez."""
        r = []; E = s.w[EMB]
        for a in range(0, len(X), lote):
            x = torch.from_numpy(X[a:a + lote]).to(s.dev); h = s.m(x[:, :-1]); y = x[:, 1:].reshape(-1); h = h.reshape(len(y), -1)
            L = []; obj = torch.zeros(len(y), device=s.dev)
            for f in range(0, len(E), F):
                z = torch.nn.functional.linear(h, E[f:f + F]).float(); L.append(torch.logsumexp(z, 1)); d = (y >= f) & (y < f + F)
                obj += torch.where(d, z.gather(1, (y - f).clamp(0, z.shape[1] - 1)[:, None])[:, 0], 0.)
                if f // F % 32 == 31 and s.dev == 'mps': torch.mps.synchronize()
            r.append((torch.logsumexp(torch.stack(L), 0) - obj).reshape(len(x), -1).mean(1).cpu())
        r = torch.cat(r).numpy().astype(float); assert np.isfinite(r).all(); return r
    def vigila(s, tope=1.5):
        suelta(); q = memoria()
        if q > tope - .1 and s.dev == 'mps': torch.mps.empty_cache(); q = memoria()
        if q > tope: log('memoria', round(q, 2), 'GB: por encima del tope, paro'); sys.exit(3)
        return q
    def tengo(s, part, p): return (part, s.P.id(p)) in s.db
    def nll(s, part, p): return np.array(s.db[part, s.P.id(p)]['nll'])
    def lote(s, part, base, ps, etiquetas):
        """Mide cada reparto de ps en la particion. Lo ya medido se lee de disco."""
        for p, e in zip(ps, etiquetas):
            if s.tengo(part, p): continue
            if time.time() - s.t0 > s.limite: raise SinTiempo
            t = time.time(); s.pon(p); r = s.eval(s.V[part])
            x = dict(particion=part, id=s.P.id(p), base=s.P.id(base), etiqueta=e, bytes=s.P.bytes(p), nll=r.tolist(), hora=time.strftime('%H:%M:%S'), s=round(time.time() - t, 2))
            with open(s.dbf, 'a') as f: f.write(json.dumps(x) + '\n'); f.flush(); os.fsync(f.fileno())
            s.db[part, x['id']] = x; s.nuevas += 1
            mem = s.vigila(); log(part, e, 'PPL', round(math.exp(r.mean()), 4), 'bytes', x['bytes'], x['s'], 's', round(mem, 3), 'GB')
        return [s.nll(part, p) for p in ps]

def ic(d, seed=7, B=20000):
    d = np.asarray(d); rng = np.random.default_rng(seed); n = len(d)
    ms = np.concatenate([d[rng.integers(0, n, (1000, n))].mean(1) for _ in range(B // 1000)])
    return float(d.mean()), *map(float, np.quantile(ms, [.025, .975]))
pct = lambda z: 100 * (math.exp(z) - 1)

def mochila(op, tope):
    """op: grupo -> [(paso, d, bytes)]. Elige un paso (o ninguno) por grupo que minimiza la suma de d con suma de bytes <= tope. Exacta (unidad 2048 B)."""
    U = 2048; ks = sorted(op); O = {k: [(0, 0., 0)] + [(a, d, b) for a, d, b in op[k]] for k in ks}
    assert all(b % U == 0 for k in ks for _, _, b in O[k])
    mn = {k: min(b for _, _, b in O[k]) // U for k in ks}; cap = tope // U - sum(mn.values())
    mx = sum(max(b for _, _, b in O[k]) // U - mn[k] for k in ks); cap = min(cap, mx); assert cap >= 0
    f = np.zeros(cap + 1); el = []
    for k in ks:
        g = np.full(cap + 1, np.inf); c = np.zeros(cap + 1, np.int16)
        for j, (a, d, b) in enumerate(O[k]):
            q = b // U - mn[k]
            if q > cap: continue
            h = np.full(cap + 1, np.inf); h[q:] = f[:cap + 1 - q] + d; r = h < g - 1e-15; g[r] = h[r]; c[r] = j
        f = g; el.append(c)
    r = int(np.argmin(f)); val = float(f[r]); ch = {}
    for k, c in zip(reversed(ks), reversed(el)):
        j = c[r]; a, d, b = O[k][j]; r -= b // U - mn[k]
        if a: ch[k] = a
    return dict(sorted(ch.items())), val
