import json,random,os,collections
r=random.Random(77);D0=os.path.dirname(os.path.abspath(__file__))
def ic(D,f=None,B=10000):
    n=len(D);v=sorted(sum(r.choices(D,k=n))/n for _ in range(B));return round(sum(D)/n,3),[round(v[249],3),round(v[9749],3)]
def ah(a,b,B=10000):
    n=len(a);ids=range(n);v=sorted(100*(1-sum(a[i] for i in z)/sum(b[i] for i in z)) for z in (r.choices(ids,k=n) for _ in range(B)));return round(100*(1-sum(a)/sum(b)),2),[round(v[249],2),round(v[9749],2)]
F=[]
for q in (2,3):
    if os.path.exists(f'{D0}/h81_{q}.json'):
        a=json.load(open(f'{D0}/h81_{q}.json'));print('H81 q',q,'clase fria',a['N'],'pares',a['H']**2);F.append(a['filas'])
for nom,fs in [('q2',F[0])]+([('q3',F[1]),('todo',F[0]+F[1])] if len(F)>1 else []):
    s=lambda k,K:[sum(f[k][:K]) for f in fs];pr=[f['prev'] for f in fs];m=lambda v:round(sum(v)/len(v),3)
    print('\n',nom,len(fs),'mundos; previas',m(pr),'tablas peq',m([f['H'] for f in fs]),'arbol optimo por accion',m([f['opt'] for f in fs]),'x6',m([6*f['opt'] for f in fs]))
    for K in (1,2,3,4,5,6,8,10,12):
        t=[x+y for x,y in zip(s('trans',K),pr)]
        print(K,'frio',m(s('frio',K)),'frio_peso',m(s('frio_peso',K)),'trans',m(s('trans',K)),'trans_peso',m(s('trans_peso',K)),'trans+previas',m(t),'conjunto',m(s('conj',K)),'| conj - (trans+previas)',ic([x-y for x,y in zip(s('conj',K),t)]),'| conj-frio',ic([x-y for x,y in zip(s('conj',K),s('frio',K))]))
    t=[x+y for x,y in zip(s('trans',6),pr)];print('ahorros K=6: trans/frio',ah(s('trans',6),s('frio',6)),'con previas',ah(t,s('frio',6)),'conjunto/frio',ah(s('conj',6),s('frio',6)),'trans/conj',ah(s('trans',6),s('conj',6)),'conj/(trans+prev)',ah(s('conj',6),t))
G=[]
for q in (2,3):
    if os.path.exists(f'{D0}/h82_{q}.json'):
        a=json.load(open(f'{D0}/h82_{q}.json'));print('H82 q',q,'clase amplia',a['N'],'filas',len(a['filas']));G+=a['filas']
if G:
  for c in ('dentro','fuera_primitiva','fuera_compuesta'):
    g=[f for f in G if f['clase']==c];m=lambda k:round(sum(f[k] for f in g)/len(g),3)
    print(c,len(g),{k:m(k) for k in ('frio','guiado','mezcla','minimo','ingenua','ingenua_ok','ingenua_rechaza','prev')},'guiado vs frio',ah([f['guiado'] for f in g],[f['frio'] for f in g]),'mezcla vs guiado',ic([f['mezcla']-f['guiado'] for f in g]),'guiado-minimo',ic([f['guiado']-f['minimo'] for f in g]))
