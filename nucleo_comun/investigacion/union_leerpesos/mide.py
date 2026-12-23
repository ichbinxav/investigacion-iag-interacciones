import os,sys,json,time,numpy as np,torch
from transformers import AutoModelForCausalLM,AutoTokenizer
t0=time.time(); D='mps'; REF=sys.argv[1]
MP='/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/work/mac_campaign/model'
P=["Explica en pocas frases por qué el cielo es azul.","Write a Python function that checks whether a number is prime.","Resume las causas de la Revolución Francesa.","What is the difference between a virus and a bacterium?","Dame una receta sencilla de tortilla de patatas.","Write a short email asking to move a meeting to Friday.",
"¿Cómo funciona una bomba de calor?","Write a SQL query that returns the ten customers with the highest total spending.","Cuenta una historia breve sobre un faro abandonado.","Explain how a transformer language model picks the next word.","Calcula paso a paso cuánto es 37 por 24.","List five tips for saving electricity at home."]
tok=AutoTokenizer.from_pretrained(MP); M=AutoModelForCausalLM.from_pretrained(MP,dtype=torch.float32).to(D).eval()
W0={n:p.detach().clone() for n,p in M.named_parameters() if p.dim()==2}
emb=W0['model.embed_tokens.weight']
def cod(w,b,g=32):                     # codigo encajado: el de b bits es prefijo del de b+1
    B=w.reshape(-1,g); s=B.abs().amax(1,keepdim=True).half().float()*1.002+1e-7; p=2*s/2**b
    return (torch.floor((B+s)/p).clamp(0,2**b-1).add(.5)*p-s).reshape(w.shape)
class Cab(torch.nn.Module):            # cabeza separada: la tabla de entrada solo lee una fila
    def __init__(s): super().__init__(); s.w=emb
    def forward(s,x): return x@s.w.T
cab=Cab(); M.lm_head=cab
def pon(b):
    for n,p in M.named_parameters():
        if p.dim()==2 and 'embed' not in n: p.data=W0[n] if b is None else cod(W0[n],b)
    cab.w=emb if b is None else cod(emb,b)
cap={}; M.model.norm.register_forward_pre_hook(lambda m,a:cap.__setitem__('h',a[0]))
b0=None if REF=='16' else int(REF); pon(b0)
tok.padding_side='left'
tx=[tok.apply_chat_template([dict(role='user',content=p)],tokenize=False,add_generation_prompt=True) for p in P]
e=tok(tx,return_tensors='pt',padding=True).to(D)
with torch.no_grad(): G=M.generate(**e,max_new_tokens=64,do_sample=False,repetition_penalty=1.0,temperature=None,top_p=None,top_k=None)
print('generado',time.time()-t0,flush=True)
seqs=[]
for i in range(len(P)):
    a=e.input_ids[i][e.attention_mask[i]==1].tolist(); g=G[i,e.input_ids.shape[1]:].tolist()
    if tok.eos_token_id in g: g=g[:g.index(tok.eos_token_id)+1]
    seqs.append((a,g))
def pasa(capas=False):
    r=[]
    for a,g in seqs:
        with torch.no_grad(): o=M(torch.tensor([a+g[:-1]],device=D),output_hidden_states=capas)
        r.append((o.logits[0,len(a)-1:],[h[0,len(a)-1:] for h in o.hidden_states[:-1]]+[cap['h'][0,len(a)-1:]] if capas else None))
    return r
R=pasa(True); top=[r[0].argmax(1) for r in R]; res=dict(ref=REF,n=[len(g) for _,g in seqs])
res['lote_vs_una_pasada_distintas']=sum(int((t.cpu()!=torch.tensor(g)).sum()) for t,(_,g) in zip(top,seqs))
mg=torch.cat([(lambda v:v[:,0]-v[:,1])(r[0].topk(2,1).values) for r in R]).cpu().numpy(); res['margen']=np.quantile(mg,[0,.01,.05,.5]).round(5).tolist()
# error de coma flotante: secuencial con cache frente a una pasada
a,g=seqs[0]
with torch.no_grad():
    o=M(torch.tensor([a],device=D),use_cache=True); L=[o.logits[0,-1]]
    for t in g[:20]: o=M(torch.tensor([[t]],device=D),past_key_values=o.past_key_values,use_cache=True); L.append(o.logits[0,-1])
res['dif_max_cache_vs_pasada']=float((torch.stack(L[:20])-R[0][0][:20]).abs().max())
# capas: acuerdo, radio necesario y norma verdadera de lo que falta
gn=M.model.norm.weight.detach(); WG=cab.w*gn; n2=(WG**2).sum(1); acc={}; cert={}; rad={}
apr=0
with torch.no_grad():
    for l in (range(24,11,-1) if b0 is None else []):
        ac=[];ce=[];ra=[]
        for r,t in zip(R,top):
            h=r[1][l]; s=h@WG.T; i=s.argmax(1); ac.append((i==t).cpu().numpy().astype(int).tolist())
            wi=WG[i]; d=(n2[i][:,None]+n2[None]-2*wi@WG.T).clamp_min(1e-9).sqrt(); q=(s.gather(1,i[:,None])-s)/d; q.scatter_(1,i[:,None],1e30); q=torch.nan_to_num(q,nan=1e30)
            q[d<1e-3]=1e30; x=q.min(1).values; f=(r[1][24]-h).norm(dim=1); ce+= (x>f).cpu().tolist(); ra+=(f/x).cpu().tolist()
        acc[l]=ac; cert[l]=float(np.mean(ce)); rad[l]=float(np.median(ra)) if l<24 else 0
    # radio previo de la ultima capa, solo con pesos
    y=M.model.layers[23]; sd=lambda A:float(torch.linalg.matrix_norm(A.cpu().double(),2)); rt=896**.5
    ga=y.input_layernorm.weight; gm=y.post_attention_layernorm.weight; V=(y.self_attn.v_proj.weight*ga); bv=y.self_attn.v_proj.bias
    vn=[sd(V[64*j:64*j+64])*rt+float(bv[64*j:64*j+64].norm()) for j in range(2)]; Ra=sd(y.self_attn.o_proj.weight)*(7*vn[0]**2+7*vn[1]**2)**.5
    Rm=sd(y.mlp.down_proj.weight)*sd(y.mlp.gate_proj.weight*gm)*rt*float((y.mlp.up_proj.weight*gm).norm(dim=1).max())*rt
    f=torch.cat([(r[1][24]-r[1][23]).norm(dim=1) for r in R]); need=[]
    res['radio_previo_ultima_capa']=[Ra,Rm]; res['norma_real_ultima_capa_mediana']=float(f.median())
res['acuerdo_capas']={l:float(np.mean(sum(a,[]))) for l,a in acc.items()}; res['cert_con_norma_real']=cert; res['norma_real_entre_radio_necesario_mediana']=rad
# deuda: apagar salida de atencion y MLP en posiciones pasadas de la ultima capa / de la penultima
def apaga(l):
    f=lambda m,a,o:(torch.cat([o[0][:,:-1]*0,o[0][:,-1:]],1),)+tuple(o[1:]) if isinstance(o,tuple) else torch.cat([o[:,:-1]*0,o[:,-1:]],1)
    y=M.model.layers[l]; hs=[y.mlp.register_forward_hook(f),y.self_attn.register_forward_hook(f)]
    a,g=seqs[0]
    with torch.no_grad(): x=M(torch.tensor([a+g[:-1]],device=D)).logits[0,-1]
    [h.remove() for h in hs]; return float((x-R[0][0][-1]).abs().max())
res['apagar_pasado_ultima_capa']=apaga(23); res['apagar_pasado_penultima']=apaga(22)
print(json.dumps(res),time.time()-t0,flush=True)
m={'capas%d'%l:acc[l] for l in acc}
for b in ([8,6,4,3,2] if b0 is None else [x for x in(6,5,4,3) if x<b0]):
    pon(b); m['bits%d'%b]=[(r[0].argmax(1)==t).cpu().numpy().astype(int).tolist() for r,t in zip(pasa(),top)]
    print(b,np.mean(sum(m['bits%d'%b],[])),time.time()-t0,flush=True)
res['aciertos']=m; res['seg']=time.time()-t0; json.dump(res,open('medida_%s.json'%REF,'w'))
