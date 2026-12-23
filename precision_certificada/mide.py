import sys,os,json,time,numpy as np,torch
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,R+'/wl28_salida'); os.chdir(R+'/wl28_salida')
import archivo2 as A
K=int(sys.argv[1]); n=int(sys.argv[2]); des=int(sys.argv[3]) if len(sys.argv)>3 else 100
V,N=152064,3584; NIV=[2,3,4,6,8]; g=256; D='mps'; t0=time.time(); torch.manual_seed(2026)
H=np.load('examen_estados.npy',mmap_mode='r'); ix=np.linspace(des,len(H)-des,n).astype(int); h=torch.from_numpy(np.array(H[ix]).astype('f4')).to(D)
if K:
    U=np.load(os.environ['DIRS']); P=torch.from_numpy(U[:,:K].copy()).to(D)
    hr=h-(h@P)@P.T; hr=hr-(hr@P)@P.T; a=h@P
else: hr=h; P=None
nb=hr.view(n,-1,g).norm(dim=2)                      # norma del estado por bloque
u=(torch.rand(N,device=D)-.5)                      # sorteo compartido por columna, en unidades del paso mas grueso
uh=(u*hr).view(n,-1,g).sum(2)
s=torch.empty(len(NIV),n,V); rA=torch.empty_like(s); rB=torch.empty_like(s); ref=torch.empty(n,V)
DEL=1e-3; hoef=float(np.sqrt(np.log(2*V*len(NIV)/DEL)/2)); M=A.Lector('mix_337.bin'); viol=0
for q in range(0,V,4096):
    e=min(V,q+4096); W=torch.from_numpy(M.filas(q,e)).to(D); m=e-q; ex=(W@P)@a.T if K else 0
    exacto=(W@hr.T+ex); ref[:,q:e]=exacto.T.cpu()
    B=W.view(m,-1,g); esc=B.abs().amax(2)*1.0001+1e-12; gr=2*esc/2**NIV[0]     # paso mas grueso por bloque
    lo=-esc-gr/2; w1=B+(u.view(1,-1,g)*gr[:,:,None])                            # rango [-esc-gr/2, esc+gr/2]: un nivel grueso de mas
    for k,b in enumerate(NIV):
        p=gr/2**(b-NIV[0]); c=torch.floor((w1-lo[:,:,None])/p[:,:,None]); rec=lo[:,:,None]+(c+.5)*p[:,:,None]
        E=(w1-rec).norm(dim=2)*1.00001                                          # error de cada bloque
        y=(rec.view(m,N)@hr.T)-(gr@uh.T)+ex
        ra=E@nb.T+2e-3; rb=hoef*torch.sqrt((p**2)@(nb**2).T)+2e-3
        d=(y-exacto).abs(); viol+=int((d>ra).sum())+int((d>rb).sum())
        s[k,:,q:e]=y.T.cpu(); rA[k,:,q:e]=ra.T.cpu(); rB[k,:,q:e]=rb.T.cpu()
top=ref.argmax(1); g2=ref.topk(2,1).values; margen=(g2[:,0]-g2[:,1]).numpy(); res=dict(K=K,n=n,violaciones=viol,margen_mediano=float(np.median(margen)))
extra=K*16/N; tab=lambda c:(16 if c=='B' else 16+8*len(NIV))/g   # escala f16; en A, ademas una norma de 8 bits por nivel y bloque
paso_real=[float(np.log2(2**b+2**(b-NIV[0]))) for b in NIV]        # bits de verdad: hay un nivel grueso de mas por el sorteo
def corre(r,c,ini):
    bits=np.zeros(n); mal=0; nocert=0; quedan=[]
    for i in range(n):
        viv=torch.arange(V); tot=V*(paso_real[ini]+extra+tab(c)); lst=[]
        for k in range(ini,len(NIV)):
            lo=(s[k,i,viv]-r[k,i,viv]).max(); viv2=viv[(s[k,i,viv]+r[k,i,viv])>=lo]; lst.append(len(viv2)); viv=viv2
            if len(viv)==1 or k==len(NIV)-1: break
            tot+=len(viv)*(paso_real[k+1]-paso_real[k])
        if len(viv)>1: tot+=len(viv)*16; nocert+=1; e=viv[ref[i,viv].argmax()]
        else: e=viv[0]
        mal+=int(e!=top[i]); bits[i]=tot/V; quedan.append((lst+[1]*5)[:5-ini])
    Q=np.array(quedan); return dict(bits_medios=round(float(bits.mean()),3),p90=round(float(np.quantile(bits,.9)),3),max=round(float(bits.max()),3),mal=mal,a16=nocert,quedan_mediana=np.median(Q,0).tolist(),quedan_media=Q.mean(0).round(1).tolist())
for c,r in(('A',rA),('B',rB)):
    for ini in range(4): res['%s_desde%d'%(c,NIV[ini])]=corre(r,c,ini)
for k,b in enumerate(NIV):
    T=s[k].topk(16,1).indices; res['fijo%d'%b]=dict(igual=int((s[k].argmax(1)==top).sum())); res['rival%d_top16'%b]=dict(igual=int((T==top[:,None]).any(1).sum()),bits=round(paso_real[k]+extra+16/g+16*16/V,3))
res['segundos']=round(time.time()-t0); print(json.dumps(res)); open(R+'/precision_certificada/medidas.jsonl','a').write(json.dumps(res)+'\n')
np.savez_compressed(R+'/precision_certificada/margen_K%d.npz'%K,margen=margen,top=top.numpy(),ix=ix)
