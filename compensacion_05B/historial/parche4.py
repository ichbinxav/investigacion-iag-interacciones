p='/private/tmp/claude-501/s/042050857586/scratchpad/compensacion/brazo.py';s=open(p).read()
def c(a,b,n=1):
 global s;assert s.count(a)==n,(a,s.count(a));s=s.replace(a,b)
c("def mem():return f'rss {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/2**20:.0f} MB, mps {torch.mps.driver_allocated_memory()/2**20:.0f} MB'",
'''import ctypes
_lp=ctypes.CDLL('/usr/lib/libproc.dylib')
def mem():
 "Huella fisica (actual y maxima de por vida) segun proc_pid_rusage v4; no cuenta paginas limpias del archivo del modelo."
 u=(ctypes.c_uint64*64)();_lp.proc_pid_rusage(os.getpid(),4,u);return f'huella {u[9]/2**20:.0f} MB, maxima {u[30]/2**20:.0f} MB'
def tokens(q):return np.load(R/f'ids_{q}.npy').astype('i8')''')
i=s.index('def embebe');j=s.index('def nll');s=s[:i]+'''def embebe(ids):
 "Lee del archivo solo las filas necesarias."
 e=p.st.h['model.embed_tokens.weight'];a,z=e['data_offsets'];T=p.st.mm[p.st.off+a:p.st.off+z].view('u2').reshape(e['shape']);x=torch.empty(*ids.shape,M.D)
 for k in range(0,len(ids),8):
  v=torch.from_numpy(np.array(T[ids[k:k+8]]).view('i2'));x[k:k+8]=v.view(torch.bfloat16 if e['dtype']=='BF16' else torch.float16).float()
 return x
def vocab():
 e=p.st.h['model.embed_tokens.weight'];a,z=e['data_offsets'];T=p.st.mm[p.st.off+a:p.st.off+z].view('i2').reshape(e['shape']);dt=torch.bfloat16 if e['dtype']=='BF16' else torch.float16;E=torch.empty(e['shape'],dtype=dt,device=dev)
 for k in range(0,len(T),8192):E[k:k+8192]=torch.from_numpy(np.array(T[k:k+8192])).view(dt).to(dev)
 return E
'''+s[j:]
c('tok=4096,filas=9496','tok=2048,filas=4748')
c("E=crudo('model.embed_tokens.weight').to(dev);","E=vocab();")
c("M.ids_de('cal',224,512)[:NCAL,:-1]","tokens('cal')[:NCAL,:-1]");c("M.ids_de('cal',224,512)[160:224]","tokens('cal')[160:224]");c("M.ids_de('cal',8,512)[:4,:257]","tokens('cal')[:4,:257]");c("M.ids_de('dev',0,256,todo=True)[152:]","tokens('examen')")
c("for j in range(0,NCAL,8):\n     e=entrada(x[j:j+8].to(dev))","for j in range(0,NCAL,4):\n     e=entrada(x[j:j+4].to(dev))")
c("for j in range(0,NCAL,8):x[j:j+8]=f(x[j:j+8].to(dev)).cpu()","for j in range(0,NCAL,4):x[j:j+4]=f(x[j:j+4].to(dev)).cpu()")
c("range(0,len(x),16):x[j:j+16]=M.paso(x[j:j+16].to(dev),w).cpu()","range(0,len(x),8):x[j:j+8]=M.paso(x[j:j+8].to(dev),w).cpu()")
c("nll(x[j:j+16].to(dev),ids[j:j+16,1:],E,n) for j in range(0,len(x),16)","nll(x[j:j+8].to(dev),ids[j:j+8,1:],E,n) for j in range(0,len(x),8)")
c("  cod.append(C);del w","  if i<2 and os.environ.get('SALIDA')=='humo':print('  fin cuantizar',mem())\n  cod.append(C);del w")
c("   for m in nombres:\n","   if i==0 and os.environ.get('SALIDA')=='humo':print('  H',nombres[0],mem())\n   for m in nombres:\n")
open(p,'w').write(s)
