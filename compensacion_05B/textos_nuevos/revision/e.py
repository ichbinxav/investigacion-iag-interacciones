"""Hessianas propias (activaciones del modelo original) por calibracion y por idioma del examen; error ponderado por brazo."""
import sys,time,resource,json,numpy as np;T0=time.time()
B="/Users/xavimartinezcontero/Library/Application Support/Claude/scratch-workspaces/ad246413-3b45-4d2e-a0b7-d16754450972/affbb7eb-a80a-41d0-b800-56ee458664fb/scratch-2026-12-22-bc9e4d/compensacion_05B/"
sys.dont_write_bytecode=True
sys.path[:0]=['/private/tmp/claude-501/s/042050857586/scratchpad/verifica_nuevos',B+'estados64','/private/tmp/claude-501/s/042050857586/scratchpad/compensacion/lib','/private/tmp/claude-501/s/042050857586/scratchpad/codec']
import torch,modelo as M,q as Q,comp,comp64 as K,gptqf as F;torch.set_num_threads(3)
LY=int(sys.argv[1]);que=sys.argv[2];NC=int(sys.argv[3]);NT=int(sys.argv[4]);bits=[int(c) for c in sys.argv[5]]
p=M.Pesos();e=p.st.h['model.embed_tokens.weight'];a,z=e['data_offsets'];mm=p.st.mm[p.st.off+a:p.st.off+z].view('i2').reshape(e['shape'])
J=json.load(open(B+'textos_nuevos/textos.json'));ex=np.load(B+'textos_nuevos/ids_nuevos.npy').astype('i8');idx={l:[i for i,x in enumerate(J) if x['parte']=='examen' and x['idioma']==l][::60//NT][:NT] for l in('en','es','zh')}
cw=np.load(B+'ids_cal.npy').astype('i8');ct=np.load(B+'textos_nuevos/ids_cal.npy').astype('i8')
S={'wiki':cw[:NC,:-1],'tres':ct[:NC,:-1]}
if que=='down':S['ex']=np.concatenate([ex[idx[l],:-1] for l in idx])
else:
    for l in idx:S['ex_'+l]=ex[idx[l],:-1]
w=[p.capa(i) for i in range(LY+1)];n=4864 if que=='down' else 896;H={}
mats={'down':['mlp.down_proj'],'attn':['self_attn.q_proj','self_attn.v_proj'],'o':['self_attn.o_proj'],'mlp':['mlp.gate_proj','mlp.up_proj']}[que]
for k,ids in S.items():
    h=torch.zeros(n,n)
    for j in range(0,len(ids),4):
        x=torch.from_numpy(np.array(mm[ids[j:j+4]])).view(torch.bfloat16).float()
        for i in range(LY):x=M.paso(x,w[i])
        v=w[LY];y=M.e_qkv(x,v)
        if que!='attn':
            y=M.e_o(y,v)
            if que!='o':
                y=M.e_mlp(M.s_o(x,y,v),v)
                if que=='down':y=M.e_down(y,v)
        M.gram(y,h)
    H[k]=(h/(ids.size)).numpy();del h
del w,x,y
print('capa',LY,que,'H listas',round(time.time()-T0),'s; max/mediana diag',{k:float('%.3g'%(np.diag(h).max()/np.median(np.diag(h)))) for k,h in H.items()},flush=True)
for m in mats:
    W=np.ascontiguousarray(p.mat(f'model.layers.{LY}.{m}'),'f');W=W[np.linspace(0,len(W)-1,min(len(W),256 if que=='down' else 512)).astype(int)]
    for b in bits:
        ref=None
        for c in('wiki','tres'):
            Hc=H[c]
            def ftodo():return F.mejor(W,b,Hc)[0]
            A=[('gptqf (mejor de 3)',ftodo),('asim+orden g32',lambda:Q.gptq(W,Hc,b,g=32,asim=True,orden=True)),('Had+sim',lambda:Q.gptq(W,Hc,b,rot=True)),('Had+gauss',lambda:Q.gptq(W,Hc,b,rot=True,tabla=Q.gaussiana(b))),('compn',lambda:comp.cuantiza(W,b,H=Hc)[0]),('comps',lambda:K.cuantiza(W,b,Hc)[0])]
            if que=='down':A=[A[0],A[2],A[3],A[5]]
            for nom,f in A:
                Y=f();r={k:Q.err(W,Y,H[k]) for k in H if k.startswith('ex')};g=np.exp(np.mean(np.log(list(r.values()))))
                if ref is None:ref=g
                print(f'{m} {b}b cal={c:4s} {nom:18s} media {g:.6f} ({g/ref:.3f})',{k:float('%.4g'%v) for k,v in r.items()},'cal %.4g'%Q.err(W,Y,Hc),flush=True)
print('elegidos',F.CUENTA,'t',round(time.time()-T0),'MB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss>>20)
