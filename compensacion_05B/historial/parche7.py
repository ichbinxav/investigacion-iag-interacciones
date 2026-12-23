p='/private/tmp/claude-501/s/042050857586/scratchpad/compensacion/fase1c.py';s=open(p).read()
i=s.index("p=M.Pesos();ids");j=s.index("Hc,Hr=Hs")
s=s[:i]+'''import ligero as G;p=M.Pesos();ids=np.load(R+'ids_cal.npy').astype('i8')[:160,:-1];x=G.embebe(p,ids)
for i in range(13):
 w=G.capa(p.capa(i))
 if i==12:break
 G.recorre(x,lambda y:G.mlp(G.med(y,w),w))
Hs=[]
for a,z in((0,128),(128,160)):
 A=G.Gram(4864)
 for j in range(a,z):y=G.med(x[j:j+1].to(dev),w);A.suma(G.e_down(M.e_mlp(y,w),w))
 Hs.append(A.saca((z-a)*512))
del x;'''+s[j:]
open(p,'w').write(s)
