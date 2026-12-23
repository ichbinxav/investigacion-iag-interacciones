"""Una serie de tiempos. uso: mide.py cpu|gpu serie rondas   -> tiempos.jsonl (una linea por llamada)
Los formatos conviven en memoria privada; cada ronda recorre todos, con orden rotado y sentido alterno."""
import os,sys,json,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from comun import *; GPU2=type('GPU2',(GPU,),dict(__init__=lambda s:(GPU.__init__(s),setattr(s,'L',s.t.mps.compile_shader(open(AQUI+'/nucleo2.metal').read())))[0]))
disp,serie,R=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); x=estados(); t=time.perf_counter; mix=np.fromfile(MIX,'u1'); S={k:compartida(k) for k in('q5','q6')}; Z={'mix':mix,**{k:np.ndarray(NM[k],'u1',s.buf) for k,s in S.items()}}; off=tabla(mascara(mix)); f=open(AQUI+'/tiempos_v2.jsonl','a')
if disp=='cpu':
    Z={k:v.copy() for k,v in Z.items()}; c=CPU(); K=[(k,m) for m in('f32','i8') for k in Z]; corre=lambda k,m,n:c(Z[k],k,x[:n],m,off)
else:
    import io; g=GPU2(); X=g.t.from_numpy(x).to('mps'); G={k:g.carga(io.BytesIO(v).read,NM[k],k) for k,v in Z.items()}; G['mix_rama']=(G['mix'][0],g.rama(G['mix'][2])); del mix,Z; K=[(k,'gpu2') for k in G]
    def corre(k,m,n): g(G[k],k,X[:n]); g.sinc()
for n in(1,16):
    for k in K: corre(*k,n)   # calentamiento
for r in range(R):
    for n in(1,16):
        o=K[r%len(K):]+K[:r%len(K)]; o=o[::-1] if r//len(K)%2 else o
        for p,(k,m) in enumerate(o):
            if disp=='gpu': g.sinc()
            u=uso(); c0=time.process_time(); a=t(); corre(k,m,n); d=t()-a; c1=time.process_time(); w=uso()
            f.write(json.dumps(dict(disp=disp,serie=serie,ronda=r,pos=p,n=n,fmt=k,modo=m,ms=round(1e3*d,4),cpu_ms=round(1e3*(c1-c0),3),Minstr=round((w['instr']-u['instr'])/1e6,1),Mciclos=round((w['ciclos']-u['ciclos'])/1e6,1),carga=round(os.getloadavg()[0],1)))+'\n')
f.close(); print(disp,'serie',serie,'hecha, carga',os.getloadavg(),flush=True); os._exit(0)
