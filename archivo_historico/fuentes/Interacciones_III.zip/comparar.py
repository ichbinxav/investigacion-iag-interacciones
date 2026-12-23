"""Cross-sample covariances and selection frequencies. Standard library only."""
import csv, json
from itertools import combinations
from math import comb
from pathlib import Path
from check_certificate import D,Z,out,mass
def evaluate(S):
    A=sorted(i-1 for i in S)
    return {t:mass(B,A) for t,B in D.items()}
def sufficient(T,label):return 20*T[label]>=19*Z[label]
def intersect(L):return sorted(set.intersection(*L))
def run():
    data=json.loads((out/'digitos.json').read_text())
    C=set(data['41']['core']);V=set(data['41']['possible'])
    with open(out/'selecciones_41.csv',encoding='utf-8') as f:
        choices=[set(map(int,r['indices_desde_uno'].split(','))) for r in csv.DictReader(f)]
    assert set.intersection(*choices)==C and set.union(*choices)==V
    pool=V-C;extra=41-len(C);U=[]
    for A in combinations(sorted(pool),extra):
        S=C|set(A)
        if sufficient(evaluate(S),'train'):U.append(sorted(S))
    assert sorted(U)==sorted(map(sorted,choices))
    masses=[evaluate(A) for A in choices]
    result=dict(core_size=len(C),core_only={l:v/Z[l] for l,v in evaluate(C).items()},
                candidates=sorted(pool),extra=extra,options=comb(len(pool),extra),groups={})
    with open(out/'frecuencias.csv','w',encoding='utf-8',newline='') as f:
        w=csv.writer(f);w.writerow(['pixel','fila','columna','presencias_de_99'])
        for i in range(1,65):w.writerow([i,(i-1)//8+1,(i-1)%8+1,sum(i in a for a in choices)])
    for labels in [('train',),('train','test'),('train','cal'),('train','test','cal')]:
        sets=[A for A,T in zip(choices,masses) if all(sufficient(T,t) for t in labels)]
        required=intersect(sets);poss=sorted(set.union(*sets))
        result['groups']['+'.join(labels)]=dict(count=len(sets),core=required,possible=poss,
           added=sorted(set(required)-C))
        print(labels,len(sets),len(required),len(poss),sorted(set(required)-C))
    assert result['groups']['train+test+cal']['count']==49
    assert result['groups']['train+test+cal']['added']==[12,13,63]
    print('Core scores',result['core_only'])
    (out/'comparacion.json').write_text(json.dumps(result,indent=2))
if __name__=='__main__':run()
