"""Q22 CON RUIDO: cada respuesta se da la vuelta con probabilidad e (<1/2). Mide el Q22 original y una version corregida.
REGLA. La hipotesis (c,b) apuesta: su puntuacion se multiplica por 2(1-e0) si acierta la respuesta y por 2e0 si no. Preguntas x al azar.
 Se acepta cuando puntuacion >= 1/(delta' w), con w fijado antes de preguntar y suma de w <= 1.
GARANTIA. Si c no es la ley, (c XOR a).x es una moneda justa para x al azar, asi que el factor medio es exactamente 1; si c es la ley pero b no,
 el factor medio es 2[e(1-e0)+(1-e)e0] <= 1 para e,e0 <= 1/2. Es una supermartingala: por Ville, P(aceptar algo falso) <= suma delta' w <= delta'.
 No hace falta saber el ruido: si e0 esta mal, se gastan mas preguntas pero la garantia sigue.
LEY NUEVA. Se aprende barato (cada coordenada hasta ventaja k) y se comprueba aparte con preguntas nuevas y la misma regla;
 intento i con delta/2^(i+1); si no pasa, se sigue preguntando con k+1. Total memoria + intentos <= delta."""
import numpy as np, math, random, sys, json, pathlib
N=64; U=np.uint64
par=lambda v:v.bit_count()&1
def tareas(s,rep,T):
    r=random.Random(s); lib=[r.getrandbits(N) for _ in range(32)]; return [(r.choice(lib) if r.random()<rep else r.getrandbits(N),r.randrange(2)) for _ in range(T)]
class Mundo:
    def __init__(s,a,b,e,r): s.a,s.b,s.e,s.r,s.n=a,b,e,r,0
    def q(s,x): s.n+=1; return par(s.a&x)^s.b^(s.r.random()<s.e)
def original(T,delta,e,s):                       # iag_q22.py, misma logica, respuestas con ruido
    r=random.Random(s); rn=random.Random(s+1); mem=set(); cost=err=0
    for a,b in T:
        M=Mundo(a,b,e,rn); base=M.q(0); cand=list(mem); p=None
        while len(cand)>1: x=r.getrandbits(N); y=M.q(x)^base; cand=[c for c in cand if par(c&x)==y]
        if cand:
            p=cand[0]
            for _ in range(math.ceil(math.log2(1/delta))):
                x=r.getrandbits(N)
                if M.q(x)^base!=par(p&x): p=None; break
        if p is None: p=sum((M.q(1<<j)^base)<<j for j in range(N)); mem.add(p)
        cost+=M.n; err+=(p,base)!=(a,b)
    return cost,err
def aprende(M,delta,e0,k,r):
    g,m=math.log2(2*(1-e0)),math.log2(2*e0); C=[0]*(N+1); i=0       # C[0]: y(0)=b ; C[j+1]: y(e_j)=a_j^b
    while True:
        for j in range(N+1):
            x=0 if j==0 else 1<<(j-1)
            while abs(C[j])<k: C[j]+=1 if M.q(x) else -1
        b=int(C[0]>0); c=sum((int(C[j+1]>0)^b)<<j for j in range(N)); L=0.; i+=1; meta=math.log2(2**(i+1)/delta)
        while -8<L<meta: x=r.getrandbits(N); L+=g if M.q(x)==par(c&x)^b else m
        if L>=meta: return c,b
        k+=1
def corregido(T,delta,e,e0,s,k,memoria=True,corte=-6.):
    r=random.Random(s); rn=random.Random(s+1); mem={}; cost=err=falsas=reusa=0; g,m=math.log2(2*(1-e0)),math.log2(2*e0)
    for a,b in T:
        M=Mundo(a,b,e,rn); p=None
        if memoria and mem:
            C=np.array(list(mem),dtype=U); w=np.array(list(mem.values()))-.8; w/=2*w.sum(); lw=np.log2(w); L=np.zeros((2,len(C))); meta=math.log2(2/delta)
            while True:
                x=r.getrandbits(N); y=M.q(x); z=np.bitwise_count(C&U(x))&1; L[0]+=np.where(z==y,g,m); L[1]+=np.where(z!=y,g,m)
                S=L+lw; t=int(S.argmax()); t=(t//len(C),t%len(C))
                if S[t]>=meta: p=(int(C[t[1]]),t[0]); reusa+=1; break
                if L.max()<corte: break
        d2=delta/2 if memoria else delta
        if p is None: p=aprende(M,d2,e0,k,r)
        mem[p[0]]=mem.get(p[0],0)+1; cost+=M.n; err+=p!=(a,b)
    return cost,err,reusa
if __name__=='__main__':
    dl=float(sys.argv[1]); TT=int(sys.argv[2]); out=[]
    for e,e0,k in ((.01,.01,2),(.05,.05,3),(.1,.1,4),(.1,.03,3),(.02,.1,4)):
        for s in map(int,sys.argv[3:]):
            T=tareas(s,.9,TT); o=original(T,dl,e,s); c=corregido(T,dl,e,e0,s,k); z=corregido(T,dl,e,e0,s,k,False)
            d=dict(ruido=e,supuesto=e0,semilla=s,tareas=TT,delta=dl,original=o,corregido=c,sin_memoria_misma_garantia=z[:2]); out.append(d); print(json.dumps(d),flush=True)
    f=pathlib.Path(__file__).with_name('memoria_ruido.json'); A=json.loads(f.read_text()) if f.exists() else []; f.write_text(json.dumps(A+out,indent=0))
