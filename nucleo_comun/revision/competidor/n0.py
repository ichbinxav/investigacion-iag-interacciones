from comun import *
nom=sys.argv[1]; ad=B.app(nom); D,E=B.reparto(nom,ad); d=[]; p=N.aprende(ad,D,B.RIESGO[nom],semilla=0,detalle=d); print(nom,p.d['tipo'])
for x in d: print(x[0],*(round(float(y),4) for y in x[1:]))
