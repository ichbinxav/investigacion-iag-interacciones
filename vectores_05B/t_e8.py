import sys,pathlib; sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent/'lib')); import numpy as np, vq, json
x=vq.f4(np.random.default_rng(9).normal(size=(4000,128)));ex=vq.f4(np.random.default_rng(3).normal(size=(8192,128)));G=json.load(open('out/gauss.json'))
for b,et,rels in ((2,1,(1,)),(3,2,np.arange(.44,.62,.02)),(4,3,np.arange(.16,.32,.02))):
    m=min((float(((vq.e8_plano(x,et,r,s)-x)**2).mean()),float(s),float(r)) for r in rels for s in np.arange(.86,1.2,.02)); e=float(((vq.e8_plano(ex,et,m[2],m[1])-ex)**2).mean())
    yg=vq.e8_grupo(ex,et,m[2],m[1]);print(b,m,'independiente',e,'grupo',((yg-ex)**2).mean())
    for r in G:
        if r['b']==b and r['metodo']=='E8P escala fija':r.update(ecm=e,sc=m[1],rel=m[2])
        if r['b']==b and r['metodo']=='E8P en grupo de 128 + FP16':r['ecm']=float(((yg-ex)**2).mean())
json.dump(G,open('out/gauss.json','w'),indent=1)
