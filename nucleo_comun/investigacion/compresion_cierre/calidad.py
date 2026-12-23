import math,numpy as np,itertools
from scipy.stats import binom
from safetensors import safe_open
print('## potencia: n minimo y malos admitidos k para que apruebe con prob>=0,9')
def nk(k,d,p0=.05):
    n=k+1
    while binom.cdf(k,n,p0)>d:n+=1
    return n
for nom,d,m in(('un idioma, riesgo 5 %',.05,1),('lista de 29, cada idioma con prob .9',.05/29,1),('lista de 29, pasan los 29 a la vez',.05/29,29),('todo o nada, 29 a la vez',.05,29)):
    N=[nk(k,d) for k in range(31)]
    print(nom,'| n por k',N[:6],'|',{p:next(((N[k],k) for k in range(31) if binom.cdf(k,N[k],p)**m>=.9),None) for p in(.0025,.005,.01,.02)},flush=True)
print('0 malos de 236 -> cota 95 %',1-.05**(1/236))
print('## WaterSIC/QTIP: bits equivalentes con la pendiente de la propia tabla e intervalo por redondeo')
for a3,a4,q3,q4,o in [(10.57,9.92,11.17,10.12,9.76)]:
    v={'3 b':[], '4 b':[]}
    for e in itertools.product((-.005,0,.005),repeat=5):
        f=[math.log((x+t)/(o+e[4])) for x,t in zip((a3,a4,q3,q4),e)];sW=math.log(f[0]/f[1]);sQ=math.log(f[2]/f[3])
        for s in(sW,sQ):v['3 b'].append(math.log(f[2]/f[0])/s);v['4 b'].append(math.log(f[3]/f[1])/s)
    print({k:(round(min(x),2),round(max(x),2)) for k,x in v.items()})
print('## fila de entrada enorme: a que tiende la prediccion (tablas 0,5B, entrada y salida separadas)')
f=safe_open('/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/work/mac_campaign/model/model.safetensors',framework='pt')
W=f.get_tensor('model.embed_tokens.weight').float().numpy();g=f.get_tensor('model.norm.weight').float().numpy();d=W.shape[1];rng=np.random.default_rng(1);y=rng.integers(0,151643,4000)
for a in rng.integers(0,151643,6):
    r=g*W[a];r/=np.linalg.norm(r);l=(W@(g*r*d**.5)).astype('d');L=np.logaddexp.reduce(l)-l[y];print('ficha',int(a),'perdida en 4000 continuaciones al azar: min %.1f p1 %.1f p5 %.1f mediana %.1f'%(L.min(),*np.quantile(L,[.01,.05,.5])),flush=True)
print('## juguete: bloque pre-norma con atencion y MLP; la salida en v tiende al limite')
n=16;V=12;E_=rng.normal(size=(V,n));O=rng.normal(size=(V,n));Q,K,Va,U1,U2=[rng.normal(size=(n,n)) for _ in range(5)];N=lambda x:x/np.sqrt((x**2).mean(-1,keepdims=True)+1e-6)
def red(E,t):
    x=E[t]
    for _ in range(2):
        h=N(x);s=(h@Q)@(h@K).T/4;s=np.where(np.tri(len(t))>0,s,-1e9);s=np.exp(s-s.max(1,keepdims=True));x=x+(s/s.sum(1,keepdims=True))@(h@Va);h=N(x);x=x+np.tanh(h@U1)@U2
    return N(x)@O.T
t=np.array([1,2,3,11,4,5]);sin=np.array([1,2,3,4,5]);r=rng.normal(size=n)
for c in(1,1e2,1e4,1e6):
    E2=E_.copy();E2[11]=c*r;z=red(E2,t)[3];lim=N(r)@O.T;print('escala',c,'distancia al limite %.2e'%abs(z-lim).max(),'texto sin v identico',np.array_equal(red(E2,sin),red(E_,sin)))
