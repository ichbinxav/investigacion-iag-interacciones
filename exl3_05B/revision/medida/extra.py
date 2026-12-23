"""Capa 8, norma final, muestra del vocabulario y de lm_head (EXL3 4,0), y coste en KL de usar su lm_head de 8 bits."""
import sys,json,pathlib;sys.argv=['kl.py','nada'];exec(open(pathlib.Path(__file__).resolve().parent/'kl.py').read())
from concurrent.futures import ThreadPoolExecutor
R=sum([json.load(open(AQ/f'capas_{a}_{b}.json')) for a,b in((0,3),(3,13),(13,24))],[]);nc=[(r['capa'],k,v) for r in R for k,v in r.items() if k.startswith('nc ')]
print('tensores sin comprimir en capas',len(nc),'no identicos:',[z for z in nc if not z[2][1]]);print('dif max propio/ref_exl3.c en 168 matrices',max(r[m][1] for r in R for m in MATS),'err rel min/max',min(r[m][0] for r in R for m in MATS),max(r[m][0] for r in R for m in MATS))
e4=json.load(open(A/'resultados/exl3_4.json'))['err'];print('err capas 0,12,23 frente a exl3_4.json, dif max',max(abs(R[int(k.split('.',1)[0])][k.split('.',1)[1]][0]-v) for k,v in e4.items()),len(e4))
h,base=cabecera();lee=lambda k:tensor(rango(base+h[k]['data_offsets'][0],base+h[k]['data_offsets'][1]),h[k],h[k]['data_offsets'][0])
for k,(c,n,v) in enumerate([z for z in nc if not z[2][1]]):
 q=f'model.layers.{c}.'+n[3:];y=torch.from_numpy(np.array(lee(q),'f4'));o=orig(q);d=(y!=o).nonzero()[:,0];print(q,h[q]['dtype'],O.get_slice(q).get_dtype(),'distintos',len(d),'de',len(o),[(int(i),float(o[i]),float(y[i])) for i in d[:6]],'max|o|',float(o.abs().max()))
print('model.norm identica',bool(np.array_equal(np.array(lee('model.norm.weight')),orig('model.norm.weight').numpy())))
E=orig('model.embed_tokens.weight');a0=h['model.embed_tokens.weight']['data_offsets'][0];ini=np.linspace(0,151936-512,20).astype(int)
f=lambda s:np.frombuffer(rango(base+a0+s*1792,base+a0+(s+512)*1792),'<u2').reshape(512,896);print('vocabulario: 20 tramos de 512 filas (%.1f MB), identicos'%(20*512*1792/1e6),all(np.array_equal((v.astype('<u4')<<16).view('<f4'),E[s:s+512].numpy()) for s,v in zip(ini,ThreadPoolExecutor(3).map(f,ini))))
su,sv=lee('lm_head.suh'),lee('lm_head.svh');t0=h['lm_head.trellis']['data_offsets'][0];er=[]
for s in(0,300*8,900*8):   # 32 losetas = 512 fichas de salida
 g=lambda k:np.frombuffer(rango(base+t0+(k*9496+s)*256,base+t0+(k*9496+s+32)*256),'<u2').reshape(32,128)
 Y=dec(np.stack(list(ThreadPoolExecutor(3).map(g,range(56)))),su,sv[s*16:s*16+512]);o=E[s*16:s*16+512];er.append(float((Y-o).square().sum()/o.square().sum()));print('lm_head fichas',s*16,'error relativo %.2e'%er[-1],flush=True)
S=torch.load(TMP/'est24.pt');n=orig('model.norm.weight');gen=torch.Generator().manual_seed(1);Er=E+torch.randn(E.shape,generator=gen)*E.pow(2).mean(1,keepdim=True).sqrt()*max(er)**.5
lp=lambda x,V:torch.log_softmax((norma(x,n)@V.T).double(),-1);z=[]
for j in range(0,36,4):
 for c in(0,128):
  P=lp(S['o'][j,c:c+64],E);z.append([float((P.exp()*(P-lp(S['q'][j,c:c+64],V))).sum(1).mean()) for V in(E,Er)])
z=np.mean(z,0);print('KL con vocabulario original %.5f, con ruido del tamano del lm_head de 8 bits %.5f (razon %.4f)'%(*z,z[1]/z[0]))
print('parametros de las matrices',sum(int(np.prod(O.get_slice(k).get_shape())) for k in O.keys() if 'proj.weight' in k),round(time.time()-T0),'s')
