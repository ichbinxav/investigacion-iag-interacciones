# Arbitro: ¿d(R_d-1), con el certificado ENTERO en el denominador, puede oscilar siempre? Usa prob() del informe, solo lectura.
import sys,random,itertools,time
sys.path.insert(0,'../ventanas_certificado'); import general as g
g.Dm=22; t=time.time(); random.seed(11); n=0; hall=0
while time.time()-t<20 and hall<4:
    Q=random.sample([q for q in itertools.product((0,1,2),repeat=4) if len(set(q))>1],random.choice((3,4)))
    if any(all(q[a]==q[b] for q in Q) for a,b in itertools.combinations(range(4),2)):continue
    n+=1; Cs,A,B,_=g.prob(range(4),Q)
    if max(abs(B[i]-B[i+1]) for i in range(16,21))>1e-2:
        hall+=1; print('OSCILA',Q,'C*',[str(c) for c in Cs],'A',[round(a,4) for a in A[14:]],'d(R-1)',[round(b,4) for b in B[14:]],flush=True)
print('problemas',n,'hallados',hall,round(time.time()-t,1),'s')
