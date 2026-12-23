# Pasada hacia delante capa a capa (nunca hay mas de una capa en memoria). CPU, float32.
from comun import *; import torch, time
from safetensors import safe_open
from transformers import AutoConfig, AutoTokenizer
from transformers.models.qwen2 import modeling_qwen2 as Q
def pasa(quiero, hasta=23, n=96, log=print):
    """quiero: nombres de pesos cuya H completa se devuelve. Devuelve {(nombre,'fit'|'res'):H}, y la diagonal de todas."""
    torch.set_num_threads(3); torch.set_grad_enabled(False)
    cfg=AutoConfig.from_pretrained(MODELO,local_files_only=True); cfg._attn_implementation='sdpa'; ST=safe_open(str(MODELO/'model.safetensors'),framework='pt')
    tok=AutoTokenizer.from_pretrained(MODELO,local_files_only=True); X={}
    emb=ST.get_slice('model.embed_tokens.weight')
    for f,ini in (('fit',0),('res',2000)):
        ids,s=ventanas(tok,'cal',ini,n); log(f,'sha',s[:12]); u,inv=np.unique(ids[:,:-1],return_inverse=True)
        X[f]=torch.stack([emb[int(i)] for i in u]).float()[torch.tensor(inv.reshape(n,-1))]
    pos=torch.arange(256)[None]; cs=Q.Qwen2RotaryEmbedding(cfg)(X['fit'][:1],pos); mask=torch.full((256,256),float('-inf')).triu(1)[None,None]
    H={};D={};est={}
    for l in range(hasta+1):
        t=time.time()
        with torch.device('meta'): capa=Q.Qwen2DecoderLayer(cfg,l)
        pre=f'model.layers.{l}.'; capa.load_state_dict({k:ST.get_tensor(pre+k).float() for k in capa.state_dict()},assign=True); capa.eval()
        def gancho(nom):
            def g(mod,inp,out):
                x=inp[0].reshape(-1,inp[0].shape[-1]); k=(nom,est['f']); D[k]=D.get(k,0)+x.double().square().sum(0)
                if nom in quiero:
                    if k not in H: H[k]=torch.zeros(x.shape[1],x.shape[1])
                    H[k].addmm_(x.T,x)
            return g
        for m,mod in capa.named_modules():
            if isinstance(mod,torch.nn.Linear): mod.register_forward_hook(gancho(pre+m+'.weight'))
        for f in X:
            est['f']=f
            for i in range(0,n,4):
                o=capa(X[f][i:i+4],attention_mask=mask,position_embeddings=cs,position_ids=pos); X[f][i:i+4]=o[0] if isinstance(o,tuple) else o
        log('capa',l,round(time.time()-t,1),'s')
    N=n*256; return {k:(v/N).numpy() for k,v in H.items()},{k:(v/N).numpy().astype('f4') for k,v in D.items()},X
