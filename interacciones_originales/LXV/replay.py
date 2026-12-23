import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'LXIV'))
from lxv import compila
from aprende_minimo import fuentes
for tag,f in [('alarma',any),('ventanas',lambda x:tuple(sum(x[i:i+4])>=2 for i in range(3))),('calculo',lambda x:(x[1+x[0]],x[3+x[0]],x[5]))]:
    decide,_=compila(6,f)
    total=0
    for name,rows in fuentes():
        log=[]
        for row in rows:
            def read(j):
                log.append(j)
                return int(row[j])
            answer=decide(read)
            if answer!=f(tuple(map(int,row))):raise ValueError(name)
        total+=len(log)
    print(tag,total)
