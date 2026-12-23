"""Junta el examen: 40 articulos por idioma que no estan en los 400 de WL27."""
import json,pickle,hashlib,numpy as np
us={(x['idioma'],x['pageid']) for x in json.load(open('wl27_prueba/nuevos.json'))}; G=[]
for l,p in(('en','combinado_05B'),('es','combinado_05B'),('zh','combinado_05B'),('ko','wl28_salida'),('ar','wl28_salida'),('hi','wl28_salida')): G+=pickle.load(open(f'{p}/examen.{l}.pkl','rb'))[:40]
t=np.array([x['ids'][:513] for x in G]); assert t.shape==(240,513) and not any((x['idioma'],x['pageid']) in us for x in G) and len({(x['idioma'],x['pageid']) for x in G})==240 and len({tuple(r[1:]) for r in t})==240
c=np.load('wl28_salida/calib.npy'); assert not {tuple(r) for r in t[:,:64]}&{tuple(r) for r in c[:,:64]}
np.save('wl28_salida/examen.npy',t.astype('i8')); json.dump([{k:x[k] for k in('idioma','pageid','titulo','sha256')} for x in G],open('wl28_salida/examen.json','w'),ensure_ascii=False); print(t.shape,[x['idioma'] for x in G[::40]])
