"""POSTERIOR al examen (no decide nada). Recuento aparte, sin numpy ni nada de analiza.py, y que explicacion gano en cada familia."""
import json,glob,random,collections,re
L={}
for p in glob.glob('resultados/*.jsonl'):
    e=p.split('/')[-1].split('__')[0]
    for l in open(p):
        d=json.loads(l); L.setdefault(e,{})[d['vida']]=d['mundos']
ok=lambda f:sum(t[1] for t in f['tareas']); al=lambda f:any(v=='ajena' for v in f['informe'].values())
A=[f for v in L['con'].values() for f in v if f['ajena']]; C=[f for v in L['con'].values() for f in v if not f['ajena']]
fam=sorted({f['tipo'] for f in A},key=lambda x:int(x[1:]))
print('C1',{t:sum(al(f) for f in A if f['tipo']==t) for t in fam},'C2',sum(map(al,C)),'de',len(C))
def dif(o,q=lambda f:1,n=10000):
    v=range(60); D=[]; 
    for i in v:
        x=[ok(f)-ok(g) for f,g in zip(L['con'][i],L[o][i]) if q(f)]; D.append((sum(x),8*len(x)))
    r=random.Random(5); B=[]
    for _ in range(n):
        s=[D[r.randrange(60)] for _ in v]; m=sum(b for _,b in s); B.append(100*sum(a for a,_ in s)/m if m else 0)
    B.sort(); return '%+.2f [%+.2f a %+.2f]'%(100*sum(a for a,_ in D)/sum(b for _,b in D),B[int(.025*n)],B[int(.975*n)])
for o in ('ric','mix','rsp','sin_inventa','sin_memoria'): print('C3 frente a',o,dif(o))
print('sin inventar frente a ric (tareas):',sum(ok(f) for v in L['sin_inventa'].values() for f in v),'y',sum(ok(f) for v in L['ric'].values() for f in v),'de 4800')
print('tareas falladas por mundo ajeno: con',sum(8-ok(f) for f in A),'ric',sum(8-ok(f) for v in L['ric'].values() for f in v if f['ajena']),'de',8*len(A))
print('\nExplicacion que gano por familia (acciones ajenas):')
for t in fam:
    K=collections.Counter()
    for f in A:
        if f['tipo']!=t: continue
        for a in f['acciones_ajenas']:
            s=f['detalle'][str(a)]; m=re.search(r"\('?([a-z_0-9]+)",s); K[m.group(1) if m else s[:40]]+=1
    print(t,dict(K.most_common(7)))
for t in fam: print(t,next(f['detalle'][str(f['acciones_ajenas'][0])] for f in A if f['tipo']==t)[:170])
print('\nPOSTERIOR: reparto de familias hecho DESPUES de abrir, leyendo agente/contextos.py e hipotesis.py')
G={'mecanismo ya en la biblioteca (F1 F2 F5 F8 F10 F12)':{'F1','F2','F5','F8','F10','F12'},'cabe en una tabla de dos variables (F3 F7 F11)':{'F3','F7','F11'},'fuera o solo en parte (F4 F6 F9)':{'F4','F6','F9'}}
def pred(o,S):
    D=[]
    for i in range(60):
        b=t=0
        for f in L[o][i]:
            if f['tipo'] in S: b+=f['pred_ajena'][0]; t+=f['pred_ajena'][2]
        D.append((b,t))
    return D
def pct(D): return 100*sum(b for b,_ in D)/sum(t for _,t in D)
for n,S in G.items():
    print(n); q=lambda f:f['tipo'] in S
    for o in ('ric','mix','rsp','sin_inventa'): print('   tareas frente a',o,dif(o,q))
    print('   prediccion en acciones ajenas:',{o:round(pct(pred(o,S)),1) for o in ('con','ric','mix','rsp','sin_inventa')})
    print('   tareas:',{o:round(100*sum(ok(f) for v in L[o].values() for f in v if q(f))/sum(8 for v in L[o].values() for f in v if q(f)),1) for o in ('con','ric','mix','rsp','ora')})
print('alarma en ajenos, todos:',{o:sum(al(f) for v in L[o].values() for f in v if f['ajena']) for o in L if 'raras' not in o})
R=collections.Counter(); T=collections.Counter()
for v in L['conraras'].values():
    for f in v: T[f['tipo']]+=1; R[f['tipo']]+=al(f)
print('excepciones raras avisadas por tipo:',{t:f'{R[t]} de {T[t]}' for t in sorted(T)})
