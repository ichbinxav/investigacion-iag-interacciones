"""El reparto 3/2 bits de combinado_05B cae entero sobre filas NO vistas: decide el identificador, no la frecuencia.
Aqui: mismo numero de filas a 6, 4, 3 y 2 bits (mismos bytes), pero las no vistas se ordenan por masa esperada por fila
segun su escritura (Good-Turing: apariciones unicas de la clase / filas no vistas de la clase), solo con la calibracion."""
import json, pickle, unicodedata, numpy as np, importlib.util
from pathlib import Path
from tokenizers import Tokenizer
R = Path(__file__).resolve().parents[2]; C = R/'combinado_05B'; V = 151936; LS = ('en','es','zh')
T = Tokenizer.from_file('/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/work/mac_campaign/model/tokenizer.json')
def clase(i):
    s = T.decode([i], skip_special_tokens=False) if i < T.get_vocab_size() else ''
    if '\ufffd' in s: return 'trozo_utf8'
    for c in s:
        if c.isalpha():
            n = unicodedata.name(c, '?').split()[0]
            return 'latina' if n == 'LATIN' else 'han' if n == 'CJK' else n.lower()
    return 'sin_letras' if s else 'vacia'
K = np.array([clase(i) for i in range(V)])
cc = {l: np.zeros(V) for l in LS}
for l in LS:
    for x in pickle.load(open(C/f'calib.{l}.pkl','rb')): np.add.at(cc[l], x['ids'], 1)
print('fichas de calibracion', {l: int(c.sum()) for l,c in cc.items()})
fr = sum(c/c.sum() for c in cc.values()); novista = fr == 0; est = np.zeros(V)
for k in np.unique(K):
    s = K == k; h = (s & novista).sum()
    if h: est[s & novista] = sum(((cc[l]==1) & s).sum()/cc[l].sum() for l in LS)/h
viejo = np.argsort(-fr, kind='stable'); orden = np.lexsort((np.arange(V), -est, -fr))
def bits(o): b = np.full(V,2); b[o[:8192]] = 6; b[o[8192:40273]] = 4; b[o[40273:92880]] = 3; return b
rng = np.random.default_rng(35); az = np.lexsort((rng.random(V), -fr))
B = {'publicado (id)': bits(viejo), 'azar': bits(az), 'por escritura': bits(orden)}
assert len({tuple(np.bincount(b)) for b in B.values()}) == 1
for f in ('examen','noticias'):
    for l in LS:
        X = np.array([x['ids'] for x in pickle.load(open(C/f'{f}.{l}.pkl','rb'))])
        print(f, l, '% de fichas en filas a 2 bits:', {n: round(100*float((b[X[:,1:]]==2).mean()),2) for n,b in B.items()})
print('% de filas no vistas a 2 bits por clase')
for k in sorted(np.unique(K), key=lambda k: -(K==k).sum())[:14]: s = (K==k) & novista; print(f'  {k:12s} filas {(K==k).sum():6d} no vistas {s.sum():6d}', {n: round(100*float((b[s]==2).mean())) for n,b in B.items()} if s.any() else '')
# ida y vuelta del codec con filas reales: los bytes declarados bastan para reconstruir
def mod(n,p): s = importlib.util.spec_from_file_location(n,p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
q = mod('codec35', C/'lib/codec.py'); L = mod('lector35', C/'lib/lector.py'); st = L.ST(L.BASE); W = np.ascontiguousarray(st.get('model.embed_tokens.weight')[::1187]).astype('f')
for b in (2,3,4,5,6):
    y, o = q.encode(W.reshape(-1), b, True, 3); d = q.decode(o, b).reshape(-1); print('codec', b, 'bits: bytes', o.nbytes == W.size//128*(16*b+2), 'error max descodificado-devuelto', float(abs(d-y).max()), 'error relativo', round(float(np.linalg.norm(y-W.reshape(-1))/np.linalg.norm(W)),4))
