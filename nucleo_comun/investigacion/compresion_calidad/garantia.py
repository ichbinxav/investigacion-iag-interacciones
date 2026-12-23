"""Puerta de calidad por idioma. Piezas conocidas (apuestas, Clopper-Pearson, hipergeometrica).
Uso: garantia.py RAIZ   -> pruebas exactas + relectura descriptiva de datos ya abiertos."""
import sys,json,math,numpy as np
from math import comb,log,ceil
D=.05; M=log(1.02); U=.10; C=np.array([1,.5,.25,.12,.06,.03])   # riesgo, margen medio, tope por documento, apuestas: fijados antes de mirar por documento
def evalor(x,m,U=U):
    """E medio de H0: media(min(x,U))>=m. Solo necesita tope superior."""
    y=np.minimum(x,U); l=C/(U-m); 
    with np.errstate(divide='ignore',over='ignore'): return float(np.exp(np.log(np.maximum(1+l[:,None]*(m-y),0.)).sum(1)).mean())   # una apuesta total perdida vale 0
def cota(x,U=U):
    """Mayor m no rechazado: cota superior 1-D de la media recortada."""
    g=np.linspace(min(-U,np.minimum(x,U).mean()),U,2001)[:-1]; ok=[m for m in g if evalor(x,m,U)<1/D]; return max(ok) if ok else g[0]
def cp(k,n,d=D):
    """Clopper-Pearson superior."""
    if k>=n: return 1.
    a,b=k/n,1.
    for _ in range(60):
        p=(a+b)/2; s=sum(comb(n,i)*p**i*(1-p)**(n-i) for i in range(k+1)); a,b=(p,b) if s>d else (a,p)
    return b
R={}
def di(*a): print(*a,flush=True)
if __name__=='__main__':
    di('## 1. Minimos'); 
    for m in(.0198,.01,.005): di('margen',m,{u:ceil(log(1/D)/-log(1-m/u)) for u in(.1,.2,1.,21.1)})
    for p in(.10,.05,.02,.01):
        r=[]; n=1
        for k in range(4):
            while cp(k,n)>p: n+=1
            r.append(n)
        di('cola',p,'documentos con 0,1,2,3 fallos',r)
    di('## 2. Falso aprobado EXACTO de la apuesta: x en {0,U} o {-.05,U}, media justo M')
    for lo in(0.,-.05):
        q=(M-lo)/(U-lo); s=[]
        for n in(14,20,40,59,124,200):
            s.append((n,round(sum(comb(n,k)*q**k*(1-q)**(n-k) for k in range(n+1) if evalor(np.r_[np.full(k,U),np.full(n-k,lo)],M)>=1/D),4)))
        di(lo,s)
    di('## 3. Muestreo de idiomas: P(pasan todos | b malos de N), prueba por idioma con falso aprobado .05 (y perfecta)')
    for N in(29,100):
        for b in(1,2,3,5):
            f=lambda K,a:sum(comb(b,j)*comb(N-b,K-j)/comb(N,K)*a**j for j in range(min(b,K)+1) if K-j<=N-b)
            di(N,'malos',b,'idiomas a probar',next((K for K in range(1,N+1) if f(K,.05)<=D+1e-12),None),'perfecta',next((K for K in range(1,N+1) if f(K,0)<=D+1e-12),None))
    di('infinita: fraccion mala descartable con K=6,11,29,59',[round(min(1,(1-D**(1/K))/(1-D)),3) for K in(6,11,29,59)])
    root=sys.argv[1]
    def tabla(t,L,ref,met,gr=None,mm=M):
        di('\n##',t,'| idioma metodo n media sd cota_recortada peores>U cota_cola pasa_media')
        for k in met:
            for l in dict.fromkeys(L):
                i=np.flatnonzero(L==l)
                if gr is not None: i=i[np.unique(gr[i],return_index=True)[1]]
                x=(met[k][i].astype('d')-ref[i]).mean(1); e=int((x>U).sum()); di('%-7s %-8s %3d %+.4f %.4f  %+.4f  %2d  %.3f  %s'%(l,k,len(i),x.mean(),x.std(ddof=1),cota(x),e,cp(e,len(i)),'si' if evalor(x,mm)>=1/D else 'no'))
    Z=np.load(root+'/wl28_salida/resultados3.npz'); tabla('WL28 7B',Z['idioma'],Z['nll_orig'],{k:Z['nll_'+k] for k in('mix_337','q5im','q4im')},Z['grupo'])
    di('KL x1000 por idioma: media, max doc, n'); 
    for k in('mix_337','q5im'): di(k,{str(l):(round(1e3*Z['kl_'+k][Z['idioma']==l].mean(),2),round(1e3*Z['kl_'+k][Z['idioma']==l].mean(1).max(),2)) for l in dict.fromkeys(Z['idioma'])})
    di('fichas por documento -> sd entre documentos de la diferencia (mix_337 / q4im)')
    for T in(32,64,128,256): di(T,[round(float(np.mean([(Z['nll_'+k][Z['idioma']==l][:,:T].astype('d')-Z['nll_orig'][Z['idioma']==l][:,:T]).mean(1).std(ddof=1) for l in dict.fromkeys(Z['idioma'])])),4) for k in('mix_337','q4im')])
    W=np.load(root+'/wl27_prueba/resultados_nuevos.npz'); J=json.load(open(root+'/wl27_prueba/nuevos.json')); di(type(J),str(J[0])[:200] if isinstance(J,list) else list(J)[:5])
    LW=np.array([x['idioma'] for x in J]); tabla('WL27 7B',LW,W['nll_fp16'],{k:W['nll_'+k] for k in('wl27','int4','q5k')})
    Y=np.load(root+'/combinado_05B/resultados.npz'); tabla('0,5B Wikipedia',Y['examen.idioma'],Y['examen.nll.original'],{k:Y['examen.nll.'+k] for k in('gptq','ambos')})
    di('\n## Potencia descriptiva: P(pasa la media) remuestreando ingles de WL27'); g=np.random.default_rng(1)
    for k in('wl27','int4'):
        x=(W['nll_'+k].astype('d')-W['nll_fp16']).mean(1)[LW=='en']; di(k,{n:float(np.mean([evalor(g.choice(x,n),M)>=20 for _ in range(400)])) for n in(14,25,40,59,93,124,200)})
