"""Memoria de un solo formato en un proceso limpio. Los bytes entran por una tuberia, igual para los tres.
uso: memoria.py cpu|gpu [formato]   (sin formato: lanza los seis casos)"""
import os,sys,json,subprocess; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from comun import *
disp=sys.argv[1]; MB=lambda v:round(v/1e6,1)
if len(sys.argv)==2:
    for rep in range(3):
        for k in('mix','q5','q6'):
            h=subprocess.Popen([sys.executable,'-I',AQUI+'/memoria.py',disp,k],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
            if k=='mix': b=memoryview(open(MIX,'rb').read())
            else: s=compartida(k); b=s.buf[:NM[k]]
            h.stdin.write(b); h.stdin.close(); l=h.stdout.read().decode().strip(); assert h.wait()==0; d=dict(json.loads(l),rep=rep,carga=round(os.getloadavg()[0],1)); print(json.dumps(d),flush=True); open(AQUI+'/memoria.jsonl','a').write(json.dumps(d)+'\n')
    os._exit(0)
k=sys.argv[2]; x=estados(); e=sys.stdin.buffer; n=NM[k]; r={}
if disp=='cpu':
    c=CPU(); u0=uso(); D=np.empty(n,'u1'); v=memoryview(D); a=0
    while a<n: a+=e.readinto(v[a:a+(16<<20)])
    off=tabla(mascara(D)) if k=='mix' else None; u1=uso()
    for b in(1,16): c(D,k,x[:b],'f32',off)
    u2=uso(); r=dict(tabla_MB=MB(off.nbytes) if k=='mix' else 0)
else:
    g=GPU(); M=g.t.mps; X=g.t.from_numpy(x).to('mps'); g.sinc(); m0,d0=M.current_allocated_memory(),M.driver_allocated_memory(); u0=uso(); Z=g.carga(e.read,n,k); Z=Z[:2]; g.sinc(); u1=uso(); m1,d1=M.current_allocated_memory(),M.driver_allocated_memory()
    M.empty_cache(); d1b=M.driver_allocated_memory()
    for b in(1,16): g(Z,k,X[:b]); g.sinc()
    u2=uso(); r=dict(tensores_MB=MB(m1-m0),controlador_tras_cargar_MB=MB(d1-d0),controlador_cache_vacia_MB=MB(d1b-d0),controlador_tras_usar_MB=MB(M.driver_allocated_memory()-d0),huella_antes_usar=None)
print(json.dumps(dict(disp=disp,fmt=k,archivo_MB=MB(n),base_MB=MB(u0['huella']),huella_carga_MB=MB(u1['huella']-u0['huella']),huella_uso_MB=MB(u2['huella']-u0['huella']),pico_MB=MB(uso()['pico']-u0['huella']),residente_MB=MB(u2['residente']-u0['residente']),**r)),flush=True); os._exit(0)
