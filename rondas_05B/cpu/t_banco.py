import sys; sys.path.insert(0,'/private/tmp/claude-501/s/042050857586/scratchpad/rondas')
from comun import *
P=Plan(W/'mps'); B=Banco.__new__(Banco); B.P=P; B.f=str(CAMP/'model/model.safetensors'); B.loc=threading.local(); B.pool=ThreadPoolExecutor(2); B.dev='cpu'; B.act=None
g=P.g['L05.attn']+['model.layers.5.mlp.down_proj.weight']; p={n:P.partida[n] for n in g}; B.w={n:torch.zeros(sum(P.R[n]),P.cols[n],dtype=torch.bfloat16) for n in g}
B.pon(p); ref={n:w.clone() for n,w in B.w.items()}
for n in g:
    for j,(i,R) in enumerate(P.tes[n]): assert torch.equal(ref[n][i:i+R],B.cod(n,i,R,int(p[n][j])))
q={n:np.clip(v+1,2,6).astype(np.int8) for n,v in p.items()}; B.pon(q); assert all(not torch.equal(ref[n],B.w[n]) for n in g); B.pon(p); assert all(torch.equal(ref[n],B.w[n]) for n in g)
print('escribir y restaurar: exacto;',round(memoria(),3),'GB')
