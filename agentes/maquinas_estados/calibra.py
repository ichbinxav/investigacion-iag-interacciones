"""Calibracion del generador reconstruido SOLO con cifras publicadas de los dos metodos del proyecto."""
import sys,pathlib,random,time
A=pathlib.Path(__file__).parent;sys.path[:0]=[str(A),str(A/'original')]
from comun import *
import mundos
from inquire import learn
from compact import optimize
G=dict(emit=[[['x',0],['?',1]],[['x',0],['-',1]]],probes=[])
PUB={'una':(173,407,31.8),'dos':(147,392,41.0),'ancha':(354,1304,468),'perfil':(983,3117,8.55),'tarde':(435,1087,16.8)}
def main(seed,fams,k):
    for fam in fams:
        t=time.time();r=[];
        for i,p in enumerate(mundos.lote(fam,seed,k)):
            q=lambda w,p=p:salida(p,w)
            c,_=optimize(G,len(p[0]),q,walk=True);a,_=learn(G,len(p[0]),q)
            assert c['status']=='ready',c['status']
            r.append((c['queries'],a['queries'],c['outputs'],c['inputs'],int(a['status']!='closed'),int(not c['trace'])))
        s=[sum(x) for x in zip(*r)]
        print(f"{fam:7s} compacto {s[0]/k:7.1f} anterior {s[1]/k:7.1f} atomos/consulta {s[2]/s[0]:7.1f} largo {s[3]/s[0]:.2f} abst {s[4]} sin_corregir {s[5]}/{k} | publicado {PUB[fam]}  {time.time()-t:.0f}s",flush=True)
if __name__=='__main__':main(int(sys.argv[1]),sys.argv[3].split(',') if len(sys.argv)>3 else list(PUB),int(sys.argv[2]))
