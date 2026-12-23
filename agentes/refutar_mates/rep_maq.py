"""Repite una muestra del lote final con contador propio en el oráculo e intérprete y equivalencia propios (producto + 3000 palabras)."""
import sys,json,re,random,hashlib
B='../maquinas_estados/';sys.dont_write_bytecode=True;sys.path[:0]=[B,B+'original']
t=open('../../cognition_zero/COGNITION_ZERO_Traspaso_Maestro.md').read();t=t[t.index('## Apéndice de código reproducible'):]
print('copias literales',{n:open(B+'original/'+n).read()==c for n,c in re.findall(r'### (\w+\.py)\s+```python\n(.*?)```',t,re.S)})
from estandar import certifica
import mundos,compact,calibra
from calibra import G
def F(p,w,q=0,i=0):
    if i==len(w):return []
    y=[]
    for c in p[q][w[i]]:y+= [i] if c=='x' else F(p,w,ord(c)-65,i+1)
    return y
class O:
    def __init__(s,p):s.p=p;s.v=[]
    def __call__(s,w):s.v.append(tuple(w));return tuple(F(s.p,w))
def libre(v):
    "palabras cobradas: distintas y no prefijo de una anterior"
    ya=set();n=0
    for w in v:
        if w in ya:continue
        n+=1
        for k in range(1,len(w)+1):ya.add(w[:k])
    return n
ref={}
import glob
for a in glob.glob(B+'resultados/final_1*.jsonl'):
    for l in open(a):r=json.loads(l);ref[r['met'],r['fam'],r['sem'],r['i']]=r['consultas']
n=bad=eq=0;g=random.Random(4);tot={}
for fam in mundos.CFG:
    for sem in(102,105):
        for i,p in enumerate(mundos.lote(fam,sem,40)):
            if i%4:continue
            for me in('compacto','TTT:Wp+:azar','L*:HSI:azar'):
                o=O(p)
                if me=='compacto':c,h=compact.optimize(G,len(p[0]),o,bound=7,prefix=True,walk=True);m=c['model'];q=c['queries']
                else:
                    a,b,z=me.split(':');m,d=certifica(a,b,z,len(p[0]),o,7,semilla=i);q=d['consultas']
                n+=1;bad+=not(q==libre(o.v)==ref[me,fam,sem,i]==len(o.v));tot[me]=tot.get(me,0)+q
                for _ in range(300):
                    w=[g.randrange(len(p[0])) for _ in range(g.randint(1,9))]
                    if len(F(p,w))<5e4 and F(p,w)!=F(m,w):eq+=1;break
print('corridas',n,'discrepancias de cuenta',bad,'no equivalentes',eq,tot)
