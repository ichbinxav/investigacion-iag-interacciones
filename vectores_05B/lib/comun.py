import json, hashlib, pathlib, numpy as np
CAMP=pathlib.Path('/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/work/mac_campaign')
V=pathlib.Path(__file__).resolve().parent.parent
MODELO=CAMP/'model'; DATOS=CAMP/'data'
FASE1=['model.layers.0.self_attn.q_proj.weight','model.layers.0.mlp.gate_proj.weight','model.layers.12.self_attn.v_proj.weight','model.layers.12.mlp.down_proj.weight','model.layers.23.self_attn.o_proj.weight','model.layers.23.mlp.up_proj.weight']
def corta(n): p=n.split('.'); return f'L{p[2]}.{p[4]}'
def lineas(split):
    with open(DATOS/(split+'.jsonl')) as h:
        for l in h:
            if l.strip(): yield json.loads(l)['text']
def ventanas(tok,split,ini,n,L=256):
    """Misma tokenizacion que intercambio.py: textos unidos con doble salto, ventanas de L+1."""
    obj=(ini+n)*(L+1); t=[]; ids=[]
    for x in lineas(split):
        t.append(x)
        if len(t)%64==0 and sum(map(len,t[-64:]))>=0 and len(t)%1024==0 or False:
            ids=tok('\n\n'.join(t),add_special_tokens=False)['input_ids']
            if len(ids)>obj+2048: break
    else: ids=tok('\n\n'.join(t),add_special_tokens=False)['input_ids']
    assert len(ids)>=obj,(len(ids),obj)
    a=np.array(ids[ini*(L+1):obj],dtype=np.int64).reshape(n,L+1)
    return a,hashlib.sha256(a.tobytes()).hexdigest()
