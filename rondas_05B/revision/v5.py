import json,sys,numpy as np,collections,importlib.util
from safetensors import safe_open
W="/Users/xavimartinezcontero/Library/Application Support/Claude/scratch-workspaces/ad246413-3b45-4d2e-a0b7-d16754450972/affbb7eb-a80a-41d0-b800-56ee458664fb/scratch-2026-12-22-bc9e4d/rondas_05B/"
M='/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/work/mac_campaign/'
H=json.load(open(W+'historia.json'));print('motivos deriva',[(h['ronda'],dict(collections.Counter(x['motivo'] for x in h['deriva']))) for h in H])
s=importlib.util.spec_from_file_location('c','/private/tmp/claude-501/s/042050857586/scratchpad/cabeza/lib/codec.py');c=importlib.util.module_from_spec(s);s.loader.exec_module(c)
f=safe_open(M+'model/model.safetensors',framework='pt');e=np.load(W+'mps/escalas.npz')
for n in('model.layers.12.self_attn.q_proj.weight','model.layers.1.mlp.up_proj.weight'):
    x=f.get_slice(n)[0:128].float().numpy()*e[n]
    for b in(2,3,4,5,6):
        y,o=c.encode(x,b,True,3);print(n[13:30],b,'bytes',o.nbytes,x.size//128*(16*b+2),'decodifica dif max',float(abs(c.decode(o,b).reshape(y.shape)-y).max()),'err rel',round(float(((x-y)**2).sum()/(x**2).sum()),5))
L=[json.loads(l)['text'] for l in open(M+'data/dev.jsonl') if l.strip()];print(len(L),[t[:60] for t in L[:6]])
