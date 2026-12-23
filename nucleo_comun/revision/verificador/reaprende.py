"""¿Salen las mismas políticas si al aprendizaje solo le doy MI primer tercio (sin que exista el resto)?"""
import sys, json, time; from sensores import *
for s in sys.argv[1:]:
    b,t,_=datos(s); c=b[:t].copy(); del b; ad=A.Sensores(c,c,lambda i,j: bool(c[i:j].any())); p=N.aprende(ad,range(0,t-1,8),riesgo=.01)
    g=json.load(open(f'{NC}/integraciones/sensores/v1/politica_{s}.json')); print(s,p.d['tipo'],p.d.get('accion'),'igual a la guardada:',json.loads(json.dumps(p.d))==g,flush=True)
