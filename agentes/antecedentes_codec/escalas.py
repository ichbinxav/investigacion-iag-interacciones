"Control: ¿vale la escala fila*bloque en las 168 matrices? Sin Hessiana (error de pesos), 128 filas repartidas por matriz, 3 bits. Cuenta tambien los bytes del modelo entero."
import sys;sys.dont_write_bytecode=True;import pathlib,json,numpy as np;A=pathlib.Path(__file__).resolve().parent;sys.path[:0]=[str(A)];np.seterr(all='ignore')
sys.argv=['m','3','q12'];exec(open(A/'matrices.py').read().split('def comps(')[0].replace('__file__','str(A/"x")'))
T=B.f4(TB['b3_v6']);out=[];tb=tn=0
for l in range(24):
 for q in('self_attn.q_proj','self_attn.k_proj','self_attn.v_proj','self_attn.o_proj','mlp.gate_proj','mlp.up_proj','mlp.down_proj'):
  w=peso(f'model.layers.{l}.{q}.weight');m,n=w.shape;tb+=2*w.size//128;tn+=2*(m+n//128)
  X=np.array(w[np.linspace(0,m-1,128).astype(int)],'f8');Zz=rot(X).reshape(128,-1,128);E2=np.square(Zz).mean(2);c=np.sqrt(E2.mean(0));r=np.sqrt((E2/c**2).mean(1));s=(r[:,None]*c).reshape(-1)
  z=B.f4(Zz.reshape(-1,128));e1=np.square(z-B.cod(z,3,6,1,T,fb=False)[0]).sum();y,_,_,_,t=B.cod(z,3,6,1,T,esc=s,fb=False,modo=0,ref=0);k=(s*t[:,0]).sum()/(s*s*t[:,1]).sum();e2=min(np.square(z-y).sum(),np.square(z-B.cod(z,3,6,1,T,esc=s*k,fb=False,modo=0,ref=0)[0]).sum())
  out.append(dict(capa=l,mat=q,err_grupo=float(e1/np.square(z).sum()),razon_fila=float(e2/e1),disp=float(np.std(np.log2(np.sqrt(E2)/(r[:,None]*c))))))
R=np.array([o['razon_fila'] for o in out]);print('error fila*bloque / FP16 por grupo, 168 matrices: mediana %.3f, p95 %.3f, maximo %.3f; hasta 1,16 sale a cuenta por bytes (4^0,107)'%(np.median(R),np.percentile(R,95),R.max()))
for q in dict.fromkeys(o['mat'] for o in out):x=[o['razon_fila'] for o in out if o['mat']==q];print(f'{q:20s} mediana {np.median(x):.3f} max {max(x):.3f}')
print('peores',sorted(((round(o['razon_fila'],3),o['capa'],o['mat']) for o in out),reverse=True)[:6])
print('bytes de escalas: por grupo',tb,' fila*bloque',tn,' ahorro',tb-tn);print('internos: comps3 139776000 ->',139776000-tb+tn,'(EXL3 135285408); comps4 184504320 ->',184504320-tb+tn,'(EXL3 180013728)')
json.dump(out,open(A/'escalas.json','w'))
