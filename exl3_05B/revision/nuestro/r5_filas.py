"""(a) down_proj de las capas 2 y 3: peso de la 1a ficha en la Hessiana. (b) capa 12: calibrar con y sin las filas al azar. Todo se puntua con las 64 ventanas de ensayo. Nuestro codec, 4 bits."""
import sys,time,pathlib;A=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(A));src=(A/'r2_exl3emu.py').read_text().split("if __name__")[0].replace("b=int(sys.argv[1]);ms=sys.argv[2].split(',');w=P.capa(0);",'');exec(src)
import torch;b=4;I=np.load(A.parents[1]/'ids_cal.npy').astype('i8');sel=np.arange(5,250,10);az=sel>=211;ens=np.load(A.parents[1]/'ids_ensayo.npy').astype('i8')[:,:256];E=P.T('model.embed_tokens.weight');X=dict(cal=E[torch.from_numpy(I[sel])],ens=E[torch.from_numpy(ens)]);del E
G=lambda v:(v.reshape(-1,v.shape[-1]).T@v.reshape(-1,v.shape[-1])).numpy()/(v.shape[0]*v.shape[1])
def prueba(n,W,Hs,ref):
 r={};k0=next(iter(Hs))
 for k,H in Hs.items():Y=K.cuantiza(W,b,H=H)[0];r[k]=np.array([s(W,Y)]+[e(W,Y,h) for h in ref])
 print(n,'| errores con',k0,' '.join('%.3e'%v for v in r[k0]),'|',' ; '.join(k+' '+' '.join('%.3f'%z for z in v/r[k0]) for k,v in r.items() if k!=k0),round(time.time()-T0),flush=True)
for i in range(13):
 w=P.capa(i);S={}
 for n in X:
  q=P.norma(X[n],w['input_layernorm.weight']);o=torch.cat([P.ent_o(z,w) for z in q.split(5)]);y=X[n]+o@w['self_attn.o_proj.weight'].T;m=P.norma(y,w['post_attention_layernorm.weight']);d=P.ent_down(m,w);X[n]=y+d@w['mlp.down_proj.weight'].T;S[n]=(q,o,m,d)
 if i in(2,3):
  c,h=S['cal'][3],S['ens'][3];prueba(f'{i}.down [simple, ensayo, ensayo sin 1a]',np.ascontiguousarray(w['mlp.down_proj.weight'].numpy()),{'todo':G(c),'sin 1a ficha':G(c[:,1:]),'amort .0005':None} if 0 else {'todo':G(c),'sin 1a ficha':G(c[:,1:])},[G(h),G(h[:,1:])])
 if i==12:
  for j,ns in((0,('q','k','v')),(1,('o',)),(2,('gate',))):
   c,h=S['cal'][j],S['ens'][j];H=dict(todo=G(c),sin_azar=G(c[~az]),solo_azar=G(c[az]))
   for z in ns:prueba(f'12.{z} [simple, ensayo]',np.ascontiguousarray(w[('mlp.' if z=='gate' else 'self_attn.')+z+'_proj.weight'].numpy()),H,[G(h)])
 del S
# o_proj de la capa 0: Hessiana con qkv ya cuantizado (nuestro orden) frente a la original (orden de EXL3), puntuada con la de qkv cuantizado
w=P.capa(0);W=np.ascontiguousarray(w['self_attn.o_proj.weight'].numpy());a,c=np.load(TMP+'H0_o_4.npy'),np.load(TMP+'H0_o_orig.npy');prueba('0.o [simple, pond.]',W,{'secuencial':a,'original':c},[a])
for bb in(3,4):
 g=np.random.default_rng(3).standard_normal((3000,256)).astype('f');v=min(float(np.square(X_.tes(g*q,bb)/q-g).mean()) for q in(1.,1.05,1.1,1.15)) if (X_:=sys.modules['emula']) else 0;z=np.random.default_rng(4).standard_normal((20000,128)).astype('f');u=s(z,K.cuantiza(z,bb)[0]);print('gaussiana',bb,'bits: EXL3 %.6f nuestro %.6f razon %.3f'%(v,u,u/v),round(time.time()-T0),flush=True)
