p='/private/tmp/claude-501/s/042050857586/scratchpad/compensacion/brazo.py';s=open(p).read()
def c(a,b,n=1):
 global s;assert s.count(a)==n,(a,s.count(a));s=s.replace(a,b)
c('import torch,numpy as np,modelo as M,comp;','import torch,numpy as np,modelo as M,comp,ligero as G;')
i=s.index('def embebe');j=s.index('cod=[];err');s=s[:i]+s[j:]
c("x=embebe(cal) if usa","x=G.embebe(p,cal) if usa")
c("w={k:v.to(dev) for k,v in p.capa(i).items()};C={}","w=G.capa(p.capa(i));C={}")
i=s.index("    H=torch.zeros(n,n,device=dev)");j=s.index("Hf=H if o.get('H')");s=s[:i]+"""    A=G.Gram(n,not o.get('H'))
    for j in range(NCAL):A.suma(entrada(x[j:j+1].to(dev)))
    H=A.saca(NCAL*512);"""+s[j:]
c("W=w[m].cpu().numpy()","W=p.mat(f'model.layers.{i}.{m}')")
c("w[m]=torch.from_numpy(Y).to(dev)","w[m]=G.sube(m,Y)")
i=s.index("  def avanza(f):");j=s.index("  cuantiza(M.MATS[:3]");s=s[:i]+"""  def avanza(f):
   if usa:G.recorre(x,f)
"""+s[j:]
c("avanza(lambda y:M.s_o(y,M.e_o(M.e_qkv(y,w),w),w))","avanza(lambda y:G.med(y,w))")
c("cuantiza(M.MATS[6:],lambda y:M.e_down(M.e_mlp(y,w),w),4864);avanza(lambda y:M.s_down(y,M.e_down(M.e_mlp(y,w),w),w))","cuantiza(M.MATS[6:],lambda y:G.e_down(M.e_mlp(y,w),w),4864);avanza(lambda y:G.mlp(y,w))")
c("x=embebe(ids[:,:-1])","x=G.embebe(p,ids[:,:-1])")
c("""  w={k:v.to(dev) for k,v in w.items()}
  for j in range(0,len(x),8):x[j:j+8]=M.paso(x[j:j+8].to(dev),w).cpu()""","""  w=G.capa(w);G.recorre(x,lambda y:G.mlp(G.med(y,w),w))""")
c("E=vocab();","E=G.vocab(p);")
c("nll(x[j:j+8].to(dev),ids[j:j+8,1:],E,n) for j in range(0,len(x),8)","G.nll(x[j:j+2].to(dev),ids[j:j+2,1:],E,n) for j in range(0,len(x),2)")
open(p,'w').write(s)
