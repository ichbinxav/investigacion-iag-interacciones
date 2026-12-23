import csv,random,re,collections
D='filas_matriz/';M='../MATRIZ_INTERACCIONES.csv';C='../cognition_zero/'
rd=lambda p:list(csv.DictReader(open(p,encoding='utf-8-sig'),delimiter=';'))
F=rd(D+'FILAS_COGNITION_ZERO.csv')
try:X=rd(M)
except Exception as e:X=[];print(e)
print(len(F),len(X),list(F[0])==list(X[0]) if X else None,list(F[0]))
for k in('Estado','Signo','Respaldo'):print(k,collections.Counter(r[k] for r in F),'fuera de vocabulario',set(r[k] for r in F)-set(r[k] for r in X))
print('versiones repetidas',[k for k,v in collections.Counter(r['Versión'] for r in F).items() if v>1])
R={r['Versión'] for r in rd(D+'RELECTURA_30.csv')}
N=[r for r in F if r['Versión'] not in R];S=random.Random(777).sample(N,16)
with open('refutar_inter/relectura.txt','w') as h:
  for r in S:
    h.write(f"\n#### {r['Versión']} [{r['Signo']}/{r['Estado']}/{r['Respaldo']}]\nHIP {r['Hipótesis']}\nHAL {r['Hallazgo']}\nCOM {r['Comparador']}\nRES {r['Resultado']}\nLIM {r['Límites']}\n")
    for a in r['Archivos'].split(' | '):
        try:
            p,l=a.split('::');n=list(map(int,re.findall(r'\d+',l)));T=open(C+p.removeprefix('cognition_zero/')).read().split('\n')
            h.write(f'--- {a}\n'+'\n'.join(t[:700] for t in T[n[0]-1:n[-1]] if t.strip())[:2600]+'\n')
        except Exception as e:h.write(f'--- {a} ERROR {e}\n')
print('reproducidas',[r['Versión'] for r in F if r['Estado']=='reproducido'])
C2=rd(D+'CRUCE_CON_MATRIZ.csv');print(len(C2),list(C2[0]))
