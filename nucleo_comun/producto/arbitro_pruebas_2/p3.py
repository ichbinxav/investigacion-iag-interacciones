import json; exec(open('../redes/prueba.py').read().split("out = {}")[0]); out={}
for tipo in ('directa','rebotes','disperso'):
    rng=np.random.default_rng(100); A,_,pa=canales(rng,1500,tipo); C,_,pc=canales(rng,1500,tipo); X,_,px=canales(rng,3000,tipo); dat=[]
    for P,q in ((C,pc),(X,px)):
        o,pr=ordena(A,pa,q); p,m,s=camino(P,o); po=np.take_along_axis(pr,o,1); cp_=np.cumsum(po,1); esc=s/cp_; sg=np.c_[po[:,1:],np.full(len(P),1e-12)]; rest=np.maximum(po.sum(1,keepdims=True)-cp_,1e-12)
        E=P.sum(1,keepdims=True)
        dat.append(dict(malo=LAM*m<P.max(1,keepdims=True),publicado=m/sg,escala_siguiente=m/(sg*esc),resto=m/rest,escala_resto=m/(rest*esc),mezcla=m/(sg*np.sqrt(esc)),con_E=m/np.maximum(E-s,1e-12)))
    c,x=dat; n=len(C); r={}
    for k in c:
        if k=='malo': continue
        best=None
        for u in np.unique(np.quantile(c[k],np.linspace(0,1,200)))[::-1]:
            st=primero(c[k]>=u)
            if cp(int(c['malo'][np.arange(n),st-1].sum()),n)>.01: break
            best=u
        e=int(k=='con_E'); r[k]=dict(cal=float((primero(c[k]>=best) if best is not None else np.full(n,64)).mean())+e,examen=resumen(primero(x[k]>=best) if best is not None else np.full(3000,64),x['malo'],e))
    el=min((k for k in r if k!='con_E'),key=lambda k:r[k]['cal']); r['elegido']=el; r['ventaja_E_pct']=round(100*(1-r['con_E']['examen']['media']/r[el]['examen']['media']),1)
    out[tipo]=r; print(tipo,json.dumps(r),flush=True); json.dump(out,open('p3.json','w'),indent=1)
