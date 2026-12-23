"""Cuantas preguntas sobre los mismos documentos hacen falta para que NO compense recortar.
Parte de cache64.csv (LXIV). Usa los tokens y aciertos de cache medidos; proyecta grupos de m preguntas (SIMULACION)."""
import sys,numpy as np,pandas as pd
d=pd.read_csv(sys.argv[1])
b=d[d.method!='gate'].copy();b['orden']=b.groupby(['minimum','discount','method','group']).cumcount()
print('1) Medido, por tamano de grupo (ahorro de recortar frente a no recortar)')
n=b.groupby(['minimum','discount','method','group']).i.transform('size')
for k,z in b.assign(n=n).groupby(['minimum','discount','n']):
    c=z.groupby('method').cost.sum();print('  min %d desc %.1f grupos de %d (%d grupos): %+.1f%%'%(*k,z.group.nunique(),100*(1-c['small']/c['full'])))
print('2) Proyeccion a m preguntas por grupo: coste total relativo a no recortar')
print('   min desc  m   recortar  puerta_miope  puerta_que_cuenta  mejor_a_posteriori')
for (mi,de),z in b.groupby(['minimum','discount']):
    f=z[z.method=='full'];s=z[z.method=='small']
    G=[(a.tokens.values[0],a.cached.values[1],np.mean(e.tokens),e.cached.values[1:].mean()) for (_,a),(_,e) in zip(f.groupby('group'),s.groupby('group'))]
    for m in (2,3,5,10,30):
        R=np.zeros(5)
        for FT,hF,ST,hS in G:
            f1,fr,s1,sr=FT,FT-de*hF,ST,ST-de*hS        # primera vez / siguientes
            full=f1+(m-1)*fr;small=s1+(m-1)*sr
            miope=0;vf=vs=False;cuenta=0;pasado=False;extra=0
            for j in range(m):
                cf=fr if vf else f1;cs=sr if vs else s1
                if cs<cf:miope+=cs;vs=True
                else:miope+=cf;vf=True
                # alquiler: recorta hasta que lo pagado de mas respecto a tener la cache llena iguala el coste de llenarla
                paga=sr if j else s1
                if not pasado and (sr<=fr or extra+paga-fr<=f1-fr):cuenta+=paga;extra+=max(0,paga-fr)
                elif not pasado:pasado=True;cuenta+=f1
                else:cuenta+=fr
            R+=[full,small,miope,cuenta,min(full,small)]
        print('  %5d %.1f %3d   %8.3f %12.3f %17.3f %18.3f'%(mi,de,m,*(R[1:]/R[0])))
