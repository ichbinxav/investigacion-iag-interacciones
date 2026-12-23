# Politica E frente a contexto completo, 3.205 preguntas. Semilla 20261223.
import gzip,json,re,string,sys,numpy as np
from scipy.stats import binomtest
C=sys.argv[1]
S={json.loads(l)['id']:json.loads(l) for l in gzip.open(C+'/work/audit_interacciones/IX_Lanzar/questions.jsonl.gz','rt',encoding='utf-8')}
def norm(a):
    a=a.lower().translate(str.maketrans('','',string.punctuation)); return ' '.join(re.sub(r'\b(a|an|the)\b',' ',a).split())
rd=lambda n:{(s:=json.loads(l))['id']:s for l in open(C+f'/outputs/Benchmarks/Mac_Qwen/Interacciones/{n}.jsonl',encoding='utf-8') if l.strip()}
F,E,Bp=rd('full'),rd('E'),rd('B'); ids=sorted(set(F)&set(E)); print('pares',len(ids),'B',len(set(F)&set(Bp)))
def tab(n,f,e): 
    f,e=np.array(f),np.array(e); p,g=int((f&~e).sum()),int((~f&e).sum()); print(n,'completo',int(f.sum()),'E',int(e.sum()),'conserva',int((f&e).sum()),'pierde',p,'gana',g,'p=%.3g'%binomtest(p,p+g).pvalue)
gold={i:norm(S[i]['gold']) for i in ids}
c=lambda X,i:gold[i] in norm(X[i]['answer'])
w=lambda X,i:(' '+gold[i]+' ') in (' '+norm(X[i]['answer'])+' ')
tab('exacta',[bool(F[i]['em']) for i in ids],[bool(E[i]['em']) for i in ids])
tab('contiene',[c(F,i) for i in ids],[c(E,i) for i in ids])
tab('contiene, palabra entera',[w(F,i) for i in ids],[w(E,i) for i in ids])
yn=[i for i in ids if gold[i] in('yes','no')]; ot=[i for i in ids if gold[i] not in('yes','no')]
tab('  solo si/no (%d)'%len(yn),[w(F,i) for i in yn],[w(E,i) for i in yn]); tab('  sin si/no (%d)'%len(ot),[w(F,i) for i in ot],[w(E,i) for i in ot])
lost=[i for i in ids if F[i]['em'] and not E[i]['em']]; print('perdidas exactas',len(lost),'que aun contienen la respuesta',sum(c(E,i) for i in lost))
print('salida',sum(F[i]['output'] for i in ids),sum(E[i]['output'] for i in ids),'cortadas a 32:',sum(F[i]['output']>=32 for i in ids),sum(E[i]['output']>=32 for i in ids))
print('entrada',sum(F[i]['input'] for i in ids),sum(E[i]['input'] for i in ids))
rng=np.random.default_rng(20261223); r=[]
for _ in range(20):
    q=rng.permutation(len(ot)); r.append([sum((' '+gold[ot[j]]+' ') in (' '+norm(X[i]['answer'])+' ') for i,j in zip(ot,q)) for X in(F,E)])
print('azar (soluciones barajadas, sin si/no), media completo y E',np.mean(r,0))
for i in ids:
    if 'Bulldog Drummond' in S[i]['gold'] : print(S[i]['gold'],'|',F[i]['answer'],'|',E[i]['answer'],E[i]['f1'])
