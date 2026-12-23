"""Resumable, one layer at a time, first mini-batch validation rows only."""
from model import *
def batched(src,C,T,state):
    t=time.time();cfg=src.cfg;eps=cfg['rms_norm_eps'];w=len(C)
    x=src.resume_x if src.start else src.emb(np.vstack([C,T]).flatten())
    for i in range(src.start,cfg['num_hidden_layers']):
        s=f'model.layers.{i}.'
        for j in range(0,len(x),C.size):
            current=x[j:j+C.size]
            linear=src.linear if j==0 else lambda *args:Source.linear(src,*args)
            a=norm(current,src.get(s+'input_layernorm.weight'),eps)
            a=attention(*linear(s+'self_attn.',['q_proj','k_proj','v_proj'],a),cfg,len(current)//C.shape[1],C.shape[1])
            current+=linear(s+'self_attn.',['o_proj'],a)[0]
            a=norm(current,src.get(s+'post_attention_layernorm.weight'),eps)
            gate,up=linear(s+'mlp.',['gate_proj','up_proj'],a)
            gate*=expit(gate);gate*=up
            del up
            current+=linear(s+'mlp.',['down_proj'],gate)[0]
            del gate,a,current
        src.checkpoint(i,x)
        print('layer',i+1,round(time.time()-t,1),round(float(x.std()),3),flush=True)
    return norm(x,src.get('model.norm.weight'),eps)
