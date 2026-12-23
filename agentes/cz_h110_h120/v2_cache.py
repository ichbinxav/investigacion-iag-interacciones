"""Carga original y réplicas de H118 V2 en esta máquina, con rivales nuevos. Uso: programa CARPETA_V2 RIVALES.so SALIDA CSV"""
import sys,os
V,so,sal,cs=map(os.path.abspath,sys.argv[1:5]);os.chdir(V);sys.path.insert(0,V)
from original import *
from math import comb
def main():
    with tempfile.TemporaryDirectory(dir=os.path.dirname(so)) as d:
        tmp=Path(d);lib=engine(tmp);test_native(lib);W=ct.c_void_p;z=ct.c_size_t;X2=ct.CDLL(so)
        for k in ('formula6','comun6'):getattr(X2,k).argtypes=[W,W,z,W];getattr(X2,k).restype=None
        lib.build6.argtypes=[W,W];lib.build6.restype=ct.c_int
        lib.read6.argtypes=lib.row6.argtypes=[W,W,z,W,z,ct.c_int];lib.compact6.argtypes=[W,W,z,W]
        lib.read6.restype=lib.row6.restype=lib.compact6.restype=None
        desc=np.array([v for m,a in H.FAMILIES.values() for v in (m,len(a),*a)],dtype=np.uint32)
        v=fast6(lib,desc,tmp/'p.bin');print('p,q',v[:,:2].tolist(),'avx512',lib.vectorized())
        K=40961;Rg=np.arange(K,dtype=np.uint32);hot=np.stack([(Rg*p+q-1)//q for p,q in v[:,:2]]);hotT=hot.T.copy()
        base=clients();orig=np.array([i for ids,n in base for i in ids],dtype=np.uint32);sizes=[(len(i),n) for i,n in base]
        cach=['tabla','anticipar','filas','filas_anticipar'];ms=cach+['nativo','instalado','formula','comun','formula_instalada'];out={};rows=[]
        for caso in ('original','nuevas'):
            S=[];rng=random.Random(9118300)
            for rep in range(-1,21):
                if caso=='original':x=orig
                else:
                    g=np.random.default_rng(9118400+rep);x=np.concatenate([np.append(g.integers(1,m+1,n-1,dtype=np.uint32),np.uint32(m)) for n,m in sizes])
                N=len(x);assert 6*N==7791678
                tg=hot[:,x].copy();tr=tg.T.copy();y=np.empty_like(tg);X,Y=ptr(x),ptr(y);rng.shuffle(ms);t={}
                for m in ms:
                    y.fill(0xffffffff);t0=time.perf_counter_ns()
                    if m in ('nativo','formula','comun'):a=fast6(lib,desc,tmp/'a.bin')
                    else:a=v
                    t1=time.perf_counter_ns()
                    if m in ('nativo','instalado'):lib.compact6(X,Y,N,ptr(a))
                    elif m.startswith('formula'):X2.formula6(X,Y,N,ptr(a))
                    elif m=='comun':X2.comun6(X,Y,N,ptr(a))
                    elif m.startswith('filas'):lib.row6(X,Y,N,ptr(hotT),K,int(m!='filas'))
                    else:lib.read6(X,Y,N,ptr(hot),K,{'tabla':0,'anticipar':2}[m])
                    t[m]=time.perf_counter_ns()-t0
                    por_filas=m.startswith('filas') or m=='comun'
                    assert np.array_equal(y.reshape(N,6),tr) if por_filas else np.array_equal(y,tg)
                    if rep>=0:rows.append([caso,rep,m,t[m],t1-t0])
                if rep>=0:S.append(t)
            r={'mediana_ms':{m:round(statistics.median(t[m] for t in S)/1e6,3) for m in sorted(ms)},'minimo_ms':{m:round(min(t[m] for t in S)/1e6,3) for m in sorted(ms)}}
            pub=cach
            for a,riv,nm in (('nativo',pub,'nativo contra caches del autor'),('formula',['nativo'],'formula contra nativo'),('comun',['nativo'],'comun contra nativo'),('formula',cach,'formula contra todas las caches')):
                g=[100*(1-t[a]/min(t[k] for k in riv)) for t in S];w=sum(u>0 for u in g);r[nm]=dict(gana=f'{w}/21',ahorro_mediano=round(statistics.median(g),2),min=round(min(g),2),max=round(max(g),2),p_signos=float(f'{sum(comb(21,i) for i in range(w,22))/2**21:.1e}'))
            r['preparacion_ms']=round(statistics.median(q[4] for q in rows if q[0]==caso and q[2]=='nativo')/1e6,3)
            out[caso]=r;print(caso,json.dumps(r,indent=0).replace('\n',' '),flush=True)
        json.dump(out,open(sal,'w'),indent=1)
        with open(cs,'w') as f:w=csv.writer(f);w.writerow('caso rep metodo ns prep_ns'.split());w.writerows(rows)
main()
