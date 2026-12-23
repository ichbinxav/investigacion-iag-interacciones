"Tres matrices reales con Hessianas ya capturadas. No ejecuta el modelo. uso: matrices.py bits matriz brazos..."
import sys;sys.dont_write_bytecode=True;import pathlib,time,json,struct;A=pathlib.Path(__file__).resolve().parent;sys.path[:0]=[str(A)]
import numpy as np,scipy.linalg as sl,lib as B
np.seterr(all='ignore')
S='/private/tmp/claude-501/s/042050857586/scratchpad/compensacion/capt/'
BASE='/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/work/mac_campaign/model/model.safetensors'
MAT={'q12':(12,'self_attn.q_proj'),'up6':(6,'mlp.up_proj'),'o0':(0,'self_attn.o_proj')};NF=int(__import__('os').environ.get('NF',256));SG=np.random.default_rng(19).choice([-1,1],128).astype('f8')
def peso(k):
 with open(BASE,'rb') as f:n=struct.unpack('<Q',f.read(8))[0];h=json.loads(f.read(n))
 e=h[k];a,z=e['data_offsets'];return (np.memmap(BASE,'<u2','r')[(8+n+a)//2:(8+n+z)//2].astype('u4')<<16).view('f4').reshape(e['shape']) if (8+n+a)%2==0 else (np.frombuffer(open(BASE,'rb').read()[8+n+a:8+n+z],'<u2').astype('u4')<<16).view('f4').reshape(e['shape'])
b=int(sys.argv[1]);mk=sys.argv[2];brazos=sys.argv[3:];i,mn=MAT[mk];W0=peso(f'model.layers.{i}.{mn}.weight');mt,n=W0.shape;W=np.array(W0[:NF],'f8')
Hc,Hr=[np.load(f'{S}{i}_{mn}_{t}.npy').astype('f8') for t in('cal','res')];G=n//128;TB={k:v for f in(B.E64/'tablas64.npz',A/f'tablas_b{b}.npz') if pathlib.Path(f).exists() for k,v in np.load(f).items()}
def err(Y):e=W-Y;return float(((e@Hr)*e).sum()/((W@Hr)*W).sum())
R=(B.HD*SG[None,:]).T                                     # sin normalizar, como comps
rot=lambda X:(X.reshape(-1,128)@R).reshape(X.shape);des=lambda Z:(Z.reshape(-1,128)@R.T/128).reshape(Z.shape)
def rotH(H):RR=R/128**.5;H=(H.reshape(n,G,128)@RR).reshape(n,n);return (H.T.reshape(n,G,128)@RR).reshape(n,n)
Hz=rotH(Hc);Z=rot(W);assert np.isfinite(Hz).all()
FP=b+16/128;UN=b+16/n+16*G/(mt*n)
def comps(v=6,modo='grupo',pasadas=0,q=4,paso=.08,am=.01):
 """modo grupo: FP16 por grupo (comps). fila: escala = fila*bloque, sin bits por grupo. indice: lo anterior mas q bits por grupo.
 pasadas: vueltas extra que recodifican cada bloque con los demas ya fijados (descenso por bloques)."""
 T=B.f4(TB[f'b{b}_v{v}']);U,D=B.ldl(Hz,am);Hd=Hz+np.eye(n)*am*np.diag(Hz).mean();E=np.zeros_like(Z);Y=np.zeros_like(Z)
 c0=np.sqrt(np.square(Z).reshape(NF,G,128).mean((0,2)));r=np.sqrt((np.square(Z).reshape(NF,G,128).mean(2)/c0**2).mean(1)).astype('f2').astype('f8');cs=c0.copy()
 def bloque(g,X,Ug,Dg):
  Dg=Dg/Dg.mean()
  if modo=='grupo':return B.cod(X,b,v,1,T,Ug,Dg)[0]
  mj=(np.inf,None);c=cs[g]
  for k in range(3):                                        # escala del bloque: minimos cuadrados con todas las filas
   y,_,_,_,ta=B.cod(X,b,v,1,T,Ug,Dg,esc=r*c,modo=0,ref=0);e=np.square((X-y)@Ug)@Dg
   if e.sum()<mj[0]:mj=(e.sum(),y,c)
   c=float(np.float16((r*ta[:,0]).sum()/(r*r*ta[:,1]).sum()))
  cs[g]=mj[2]
  if modo=='fila':return mj[1]
  return B.cod(X,b,v,1,T,Ug,Dg,esc=r*mj[2],modo=2,ref=3,paso=paso,K=1<<(q-1))[0]
 for g in range(G):
  a,z=g*128,g*128+128;X=Z[:,a:z]
  if g:X=X+E[:,:a]@sl.solve_triangular(U[a:z,a:z].T,U[:a,a:z].T,lower=True,unit_diagonal=True).T
  Y[:,a:z]=bloque(g,X,U[a:z,a:z],D[a:z]);E[:,a:z]=Z[:,a:z]-Y[:,a:z]
 sal=[err(des(Y))]
 for p in range(pasadas):
  for g in range(G):
   a,z=g*128,g*128+128;Hgg=Hd[a:z,a:z];Ug,Dg=B.ldl(Hgg,0);F=np.delete(np.arange(n),np.s_[a:z]);X=Z[:,a:z]+E[:,F]@np.linalg.solve(Hgg,Hd[a:z][:,F]).T
   y=bloque(g,X,Ug,Dg);co=lambda y:np.square((X-y)@Ug)@Dg;k=co(y)<co(Y[:,a:z]);Y[k,a:z]=y[k] if modo!='fila' else y[k]   # solo si no empeora
   E[:,a:z]=Z[:,a:z]-Y[:,a:z]
  sal.append(err(des(Y)))
 return sal
def exl3(am=.025):
 "Rival al estilo EXL3 v0.0.38: Hadamard doble, teselas 16x16 circulares, ventana 16, error solo entre bloques de 16 columnas."
 g=np.random.default_rng(5);T=B.mcg();sv=np.sqrt(np.square(W).mean(1));sv=(sv/sv.mean()*g.choice([-1,1],NF)).astype('f2').astype('f8');h=B.HD/128**.5
 X=W/sv[:,None];X=np.einsum('ij,gjn->gin',h,X.reshape(-1,128,n)).reshape(NF,n);su=np.sqrt(np.square(X).mean(0))*g.choice([-1,1],n);X=X/su;X=(X.reshape(-1,128)@h).reshape(NF,n)
 H=Hc*su[None]*su[:,None];H=(H.reshape(n,G,128)@h).reshape(n,n);H=(H.T.reshape(n,G,128)@h).reshape(n,n);U,_=B.ldl(H,am)
 k=lambda X,s:B.cod(X,b,16-b,b,T,esc=np.full(len(X),s),fb=False,modo=0,ref=0,cola=1)[0]
 M=np.stack([X[(j%(NF//16))*16:(j%(NF//16))*16+16,(j%(n//16))*16:(j%(n//16))*16+16].ravel() for j in range(12)]);s=min(np.arange(.62,.98,.03),key=lambda s:np.square(M-k(M,s)).sum())
 E=np.zeros_like(X);Y=np.zeros_like(X)
 for a in range(0,n,16):
  z=a+16;t=X[:,a:z]
  if a:t=t+E[:,:a]@sl.solve_triangular(U[a:z,a:z].T,U[:a,a:z].T,lower=True,unit_diagonal=True).T
  Y[:,a:z]=k(t.reshape(-1,256),s).reshape(NF,16);E[:,a:z]=X[:,a:z]-Y[:,a:z]
 su2=np.float16(su).astype('f8');Y=(Y.reshape(-1,128)@h).reshape(NF,n)*su2;Y=np.einsum('ij,gjn->gin',h,Y.reshape(-1,128,n)).reshape(NF,n)*sv[:,None];return [err(Y)]
def mcg(am=.01,vueltas=2,ancho=True,cola=2,orden=1,ind=1):
 "Mejora 2: escala fila*bloque, codigo de ventana 16 (el de EXL3), estado encadenado entre grupos y error arrastrado por cada camino dentro del grupo de 128."
 T,v,rr_,f=(B.mcg(),16-b,b,.8) if ancho else (B.f4(TB[f'b{b}_v6']),6,1,1.);U,D=B.ldl(Hz,am);E=np.zeros_like(Z);Y=np.zeros_like(Z);c0=np.sqrt(np.square(Z).reshape(NF,G,128).mean((0,2)));r=np.sqrt((np.square(Z).reshape(NF,G,128).mean(2)/c0**2).mean(1)).astype('f2').astype('f8');st=np.zeros(NF,'i4')
 for g in range(G):
  a,z=g*128,g*128+128;X=Z[:,a:z];Ug=U[a:z,a:z];Dg=D[a:z]/D[a:z].mean()
  if g:X=X+E[:,:a]@sl.solve_triangular(Ug.T,U[:a,a:z].T,lower=True,unit_diagonal=True).T
  J=(np.inf,);c=np.sqrt(np.square(X/r[:,None]).mean())*f
  if g==0:                                                 # ajuste inicial de escala con el primer grupo
   for k in range(2):ta=B.cod(X,b,v,rr_,T,Ug,Dg,esc=r*c,ini=st,modo=0,ref=0,cola=0)[4];c2=(r*ta[:,0]).sum()/(r*r*ta[:,1]).sum();f*=c2/c;c=c2
  for k in range(vueltas):
   y,_,_,(_,s1),ta=B.cod(X,b,v,rr_,T,Ug,Dg,esc=r*c,ini=st,modo=0,ref=0,cola=cola);e=(np.square((X-y)@Ug)@Dg).sum()
   if e<J[0]:J=(e,y,c,s1)
   c=float(np.float16((r*ta[:,0]).sum()/(r*r*ta[:,1]).sum()))
  Y[:,a:z]=J[1];E[:,a:z]=Z[:,a:z]-J[1];st=J[3]
 return [err(des(Y))]
DEF={'mcg_cadena':(lambda:mcg(cola=0,vueltas=1),[UN]),'mcg_circ':(lambda:mcg(vueltas=1),[UN]),'fila_circ64':(lambda:mcg(ancho=False,vueltas=3),[UN]),'comps':(lambda:comps(),[FP]),'comps+2':(lambda:comps(pasadas=2),[FP]*3),'fila+2':(lambda:comps(modo='fila',pasadas=2),[UN]*3),'indice4+2':(lambda:comps(modo='indice',pasadas=2),[UN+4/128]*3),'indice2':(lambda:comps(modo='indice',q=2,paso=.16),[UN+2/128]),
 'fila256+2':(lambda:comps(8,'fila',2),[UN]*3),'fila1024':(lambda:comps(10,'fila'),[UN]),'comps256':(lambda:comps(8),[FP]),'comps1024':(lambda:comps(10),[FP]),'exl3':(exl3,[b+16/n+16/mt]),'comps_am025':(lambda:comps(am=.025),[FP])}
def ordena(signo,pasadas=2,v=6,modo='fila'):
 "Columnas ordenadas por diag(H) antes de agrupar: grupos de energia parecida. signo -1 = primero las de mas energia."
 global Hc,Hr,W,Z,Hz
 g=(Hc,Hr,W,Z,Hz);o=np.argsort(signo*np.diag(Hc),kind='stable');W=W[:,o];Hc=Hc[np.ix_(o,o)];Hr=Hr[np.ix_(o,o)];Z=rot(W);Hz=rotH(Hc);e=comps(v,modo,pasadas);Hc,Hr,W,Z,Hz=g;return e
def doble(f):
 "Rota tambien las filas (bloques de 128, signos al azar). Ortonormal: no cambia la medida de error por filas."
 global W,Z
 g=(W,Z);sg=np.random.default_rng(5).choice([-1,1],NF);W=np.einsum('ij,gjn->gin',B.HD/128**.5,(W*sg[:,None]).reshape(-1,128,n)).reshape(NF,n);Z=rot(W);e=f();W,Z=g;return e
def columna(regla,f):
 "Escala por columna antes de rotar (FP16 por columna)."
 global W,Hc,Hr,Z,Hz
 g=(W,Hc,Hr,Z,Hz);w2=np.square(W).mean(0)+1e-20;s=w2**-.5 if regla=='w' else (np.diag(Hc)/w2)**.25;s=(s/np.median(s)).astype('f2').astype('f8');W=W*s;Hc=Hc/s/s[:,None];Hr=Hr/s/s[:,None];Z=rot(W);Hz=rotH(Hc);e=f();W,Hc,Hr,Z,Hz=g;return e
UP=UN+16/mt
DEF.update({f'{d}{r}{e}+2':(lambda r=r,v=v,d=d:(columna(r,lambda:doble(lambda:comps(v,'fila',2))) if d else columna(r,lambda:comps(v,'fila',2))),[UP]*3) for r in('w','quip') for v,e in((6,'_64'),(8,'_256')) for d in('','doble_')})
DEF['w_mcg_circ']=(lambda:columna('w',lambda:mcg(vueltas=1)),[UP]);DEF['quip_mcg_circ']=(lambda:columna('quip',lambda:mcg(vueltas=1)),[UP])
DEF.update({'doble64+2':(lambda:doble(lambda:comps(modo='fila',pasadas=2)),[UN]*3),'doble256+2':(lambda:doble(lambda:comps(8,'fila',2)),[UN]*3),'doble_mcg_circ':(lambda:doble(lambda:mcg(vueltas=1)),[UN])})
DEF.update({'orden_desc+2':(lambda:ordena(-1),[UP]*3),'orden_asc+2':(lambda:ordena(1),[UP]*3),'comps_desc':(lambda:ordena(-1,0,modo='grupo'),[FP+16/mt]),'comps_asc':(lambda:ordena(1,0,modo='grupo'),[FP+16/mt])})
for q in brazos:
 t=time.time();f,bp=DEF[q];e=f()
 for p,(x,y) in enumerate(zip(e,bp)):
  d=dict(b=b,mat=mk,filas=NF,brazo=q.split('+')[0]+(f' +{p}' if '+' in q else ''),err=x,bpw=y,En=x*4**(y-b),s=round(time.time()-t,1));print(json.dumps(d),flush=True);open(A/'matrices.jsonl','a').write(json.dumps(d)+'\n')
