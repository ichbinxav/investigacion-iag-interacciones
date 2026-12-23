"""Sorteo de 30 filas (semilla fija) y volcado de fila + texto original para releer."""
import sys,csv,random,re
D=sys.argv[1];out=sys.argv[2];C=D+'/../../cognition_zero/'
F=list(csv.DictReader(open(D+'/FILAS_antes_de_releer.csv',encoding='utf-8-sig'),delimiter=';'))
S=sorted(random.Random(20261223).sample(range(1,len(F)+1),30));print(S)
with open(out,'w') as h:
    for i in S:
        x=F[i-1];h.write(f"\n######## {i} {x['Versión']} [{x['Signo']}/{x['Respaldo']}/{x['División'][:2]}]\nHAL {x['Hallazgo']}\nHIP {x['Hipótesis']}\nCOM {x['Comparador']}\nRES {x['Resultado']}\nLIM {x['Límites']}\n")
        for a in x['Archivos'].split(' | '):
            p,l=a.split('::');n=list(map(int,re.findall(r'\d+',l)));T=open(C+p.removeprefix('cognition_zero/')).read().split('\n')
            h.write(f"--- {p[15:]} {l}\n"+'\n'.join(t for t in T[n[0]-1:n[-1]] if t.strip())+'\n')
