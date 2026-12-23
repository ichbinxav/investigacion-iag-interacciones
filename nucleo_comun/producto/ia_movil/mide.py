import sys,json,time,ctypes as C,numpy as np
O=sys.argv[1]; T0=time.time(); z=np.load(O+'/d.npz'); D={k:z[k] for k in z.files}; lib=C.CDLL(O+'/n.so')
W,S,hs,Hi,meta,U,Q,al,r,Ai,cs=[np.ascontiguousarray(D[k]) for k in('Wi','S','hs','Hi','meta','U','Q','al','r','Ai','cs')]
S,al,r=S.astype('f4'),al.astype('f4'),r.astype('f4'); V=len(W); p=lambda a:a.ctypes.data_as(C.c_void_p); f=C.c_float
lib.completa.restype=C.c_int
doc=meta[:,1]; sel=np.where(doc<8)[0]; n=len(Hi); buf=np.empty(V*2,'f4')
def prep(k):
    h=Hi[k]*hs[k]; a=U.T@h; hr=h-U@a; q=np.abs(hr).max()/127; ac=a*cs; g=np.abs(ac).max()/32767
    return np.round(hr/q).astype('i1'),q,np.round(ac/g).astype('i2'),g,float(np.linalg.norm(hr))
def res(k,ap):
    hr,q,a,g,nh=prep(k); lib.resumen(V,p(Q),p(al),p(Ai),p(hr),f(q),p(a),f(g),p(ap)); return nh
def ruido(k,T): return (T*np.random.default_rng(10**6+k).gumbel(size=V)).astype('f4') if T else None
fase=sys.argv[2]
if fase=='pares':     # ganador exacto, tau que hizo falta y puesto en el resumen
    T=float(sys.argv[3]); G=[];ap=np.empty(V,'f4'); m=C.c_double()
    ks=sel if not T else sel[::20]
    for k in ks:
        ru=ruido(k,T); g=lib.completa(V,p(W),p(S),p(Hi[k]),f(hs[k]),p(ru) if T else None,C.byref(m)); nh=res(k,ap)
        s=m.value-(ru[g] if T else 0); v=ap+ru if T else ap
        G.append((k,g,(s-ap[g])/(r[g]*nh),int((v>v[g]).sum())))
    np.save(O+f'/pares{T}.npy',np.array(G)); print('pares',len(G),time.time()-T0)
else:
    T=float(sys.argv[3]); G=np.load(O+f'/pares{T}.npy'); ks=G[:,0].astype(int); aj=doc[ks]<4; ex=~aj
    tau=float(G[aj,2].max())*(1+1e-6); k0=1
    while (G[aj,3]>=k0).any(): k0*=2
    out=dict(T=T,tau=tau,k_fijo=k0,respuestas_ajuste=len(set(meta[ks[aj],0])),respuestas_examen=len(set(meta[ks[ex],0])),palabras_ajuste=int(aj.sum()),palabras_examen=int(ex.sum()))
    mal=ex&(G[:,2]>tau); out['fallos_examen_todas']=dict(palabras=int(mal.sum()),respuestas=len(set(meta[ks[mal],0]))); assert np.isfinite(G).all()
    ap=np.empty(V,'f4'); ab=C.c_int(); RES=224+64+8; tot=V*(896+4)
    for nom,t in(('tau_aprendido',tau),('tau_1',1.0)):
        A=[];bad=[]
        for i in np.where(ex)[0][::max(1,int(ex.sum())//(100 if nom=='tau_aprendido' else 40))]:
            k=ks[i]; ru=ruido(k,T); nh=res(k,ap); g=lib.abre(V,p(W),p(S),p(Hi[k]),f(hs[k]),p(ap),p(r),f(t*nh),p(ru) if T else None,p(buf),C.byref(ab)); A.append(ab.value)
            esp=t>=G[i,2]
            if esp: assert g==G[i,1]
            if g!=G[i,1]: bad.append(int(meta[k,0]))
        A=np.array(A); out[nom]=dict(palabras=len(A),fallos=len(bad),respuestas_con_fallo=len(set(bad)),abiertas_media=float(A.mean()),mediana=float(np.median(A)),p99=float(np.quantile(A,.99)),max=int(A.max()),bytes_rel=float((V*RES+A.mean()*900)/tot)); print(nom,out[nom],time.time()-T0,flush=True)
    b=G[ex,3]>=k0; out['k_fijo_res']=dict(fallos=int(b.sum()),respuestas_con_fallo=len(set(meta[ks[ex][b],0])),bytes_rel=(V*RES+k0*900)/tot)
    out['solo_resumen']=dict(iguales=float((G[ex,3]==0).mean()))
    if not T:           # tiempo: alternando el orden, 150 estados
        t={'completa':[],'resumen':[],'abrir':[]}; m=C.c_double()
        for j,i in enumerate(np.where(ex)[0][::max(1,ex.sum()//60)]):
            k=ks[i]
            def c():
                s=time.perf_counter(); lib.completa(V,p(W),p(S),p(Hi[k]),f(hs[k]),None,C.byref(m)); t['completa'].append(time.perf_counter()-s)
            def q():
                s=time.perf_counter(); nh=res(k,ap); u=time.perf_counter(); lib.abre(V,p(W),p(S),p(Hi[k]),f(hs[k]),p(ap),p(r),f(tau*nh),None,p(buf),C.byref(ab)); e=time.perf_counter(); t['resumen'].append(u-s); t['abrir'].append(e-u)
            (c(),q()) if j%2 else (q(),c())
        out['ms']={a:round(1e3*float(np.median(b)),3) for a,b in t.items()}; out['razon_tiempo']=float(np.median((np.array(t['resumen'])+np.array(t['abrir']))/np.array(t['completa'])))
    print(json.dumps(out,indent=1)); open('resultado.jsonl','a').write(json.dumps(out)+'\n')
print('s',time.time()-T0)
