"""Capas intermedias: error simple y ponderado (Hessiana de calibracion y de ensayo reservado, con y sin 1a ficha) de nuestro codec y del EXL3 emulado, ambos con la misma Hessiana (25 filas, modelo original)."""
import sys;sys.argv=[sys.argv[0],sys.argv[1],'q']+sys.argv[2:]
import pathlib;A=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(A));exec((A/'r2_exl3emu.py').read_text().split("if __name__")[0].replace('w=P.capa(0);',''))
b=int(sys.argv[1]);capas=sys.argv[3].split(',');ms=sys.argv[4];variantes='var' in sys.argv
JJ=J(f'exl3_{b}');JC=J(f'comps{b}');RZ={}
for i in capas:
 w=P.capa(int(i))
 for m in ms:
  g=dict(q='q',k='q',v='q',o='o',u='m',g='m')[m];n={'q':'self_attn.q_proj','k':'self_attn.k_proj','v':'self_attn.v_proj','o':'self_attn.o_proj','g':'mlp.gate_proj','u':'mlp.up_proj'}[m]
  Hc,He=[np.load(f'{TMP}H{i}_{g}_{c}.npy') for c in('cal','ens')];Pc,Pe=[np.load(f'{TMP}P{i}_{g}_{c}.npy') for c in('cal','ens')];Hc0=Hc-Pc.T@Pc/(25*2048);He0=He-Pe.T@Pe/(64*256)
  W=np.ascontiguousarray(w[n+'.weight'].numpy());f=lambda Y:np.array([s(W,Y),e(W,Y,Hc),e(W,Y,He),e(W,Y,He0)])
  x=f(X.convierte(W,Hc,b)[0]);o=f(K.cuantiza(W,b,H=Hc)[0]);nn=f(K.cuantiza(W,b)[0]);RZ[i,m]=o/x
  print(b,i,n,'simple EXL3 emu %.5f%s nuestro %.5f (json %.5f) sin comp %.5f | razon nuestro/EXL3: simple %.3f, pond. cal %.3f, ensayo %.3f, ensayo sin 1a ficha %.3f | compensar baja pond. ensayo a %.2f'%(x[0],' (publico %.5f)'%JJ[f'{i}.{n}'] if f'{i}.{n}' in JJ else '',o[0],JC[f'{i}.{n}'][0],nn[0],*(o/x),o[2]/nn[2]),round(time.time()-T0),flush=True)
  if variantes:
   v={}
   for a in(.001,.003,.025,.05):v[f'amort {a}']=f(K.cuantiza(W,b,H=Hc,amort=a)[0])/o
   v['H sin 1a ficha']=f(K.cuantiza(W,b,H=Hc0)[0])/o
   v['H cal+ensayo?']=None;del v['H cal+ensayo?']
   print('   frente a nuestro .01 (simple, cal, ensayo, ensayo sin 1a):',' ; '.join(k+' '+' '.join('%.3f'%z for z in q) for k,q in v.items()),round(time.time()-T0),flush=True)
print('media geometrica de razones [simple, cal, ensayo, ensayo sin 1a]:',np.round(np.exp(np.mean([np.log(v) for v in RZ.values()],0)),3))
