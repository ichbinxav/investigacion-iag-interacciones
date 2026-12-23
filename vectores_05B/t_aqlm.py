# Prueba pequena (sin torch, <300 MB): AQLM en fuente gaussiana y ajuste con H sintetica; LDLQ
import sys,pathlib,time,resource; sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent/'lib')); import numpy as np, vq, metodos as mt
g=np.random.default_rng(4); R,C=512,256
A=g.normal(size=(2000,C))@(np.eye(C)+.15*g.normal(size=(C,C)))*np.exp(.5*g.normal(size=C)); H=vq.f4(A.T@A/2000); W=vq.f4(g.normal(size=(R,C))); den=((W@H)*W).sum(); per=lambda Y:float((((W-Y)@H)*(W-Y)).sum()/den)
for M in (2,3):
    t=time.time();CB,o,seg,h=mt.aqlm([(W,np.ones(C,'f4'))],M,1,it=12);Y=mt.recon(o[0][0],CB,seg,o[0][1]);print('gauss sin peso M',M,'ECM',((W-Y)**2).mean(),'historia',[round(x,4) for x in h][::3],round(time.time()-t,1))
    CB,o,seg,h=mt.aqlm([(W,np.diag(H).copy())],M,1,it=12);Y=mt.recon(o[0][0],CB,seg,o[0][1]);print('  diag: ponderado',per(Y))
    (e,*_),h=mt.aqlm_H(W,H,CB,o[0][0].copy(),o[0][1],seg,rondas=4);print('  H completa',[round(x,4) for x in h])
import json;e8=[r for r in json.load(open('out/gauss.json')) if r['b']==2 and r['metodo']=='E8P escala fija'][0] if pathlib.Path('out/gauss.json').exists() else dict(sc=.945,rel=1)
q=lambda X:vq.e8_plano(X,1,1,.945); print('E8P sin ajuste',per(q(W)),'con LDLQ',per(mt.ldlq(W,H,q,8)))
print('MB max',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/2**20)
