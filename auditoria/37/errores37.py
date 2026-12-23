"""Seccion 19.5: el error tipico de la perplejidad con predicciones independientes frente al real, agrupando por texto o ventana. Y 61 con correccion por varias comparaciones."""
import os,json,numpy as np
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); os.chdir(R)
z=np.load('wl28_salida/resultados3.npz'); y=np.load('wl27_prueba/resultados_nuevos.npz'); L=np.array([a['idioma'] for a in json.load(open('wl27_prueba/nuevos.json'))])
for n,t in(('WL28, 40 textos en ingles de 256',z['nll_orig'][z['idioma']=='en'].astype('d')),('WL27, 200 textos en ingles de 512',y['nll_fp16'][L=='en'].astype('d'))):
    for b in(128,t.shape[1]):
        m=t.reshape(-1,b).mean(1); ind=t.std()/b**.5; print(n,'| bloque',b,'| desv. por ficha %.2f'%t.std(),'| desv. del bloque %.3f, si fueran independientes %.3f'%(m.std(ddof=1),ind),'| factor %.2f'%(m.std(ddof=1)/ind),'| error tipico con 2.048: independiente %.1f %%, real %.1f %%'%(100*t.std()/2048**.5,100*m.std(ddof=1)*(b/2048)**.5))
w=np.array(json.load(open('campana_4bits/test/bf16/result.json'))['raw_window_nll']); print('0,5B, 128 ventanas de 256: error tipico con 8 ventanas %.1f %%'%(100*w.std(ddof=1)/8**.5))
g=np.random.default_rng(5); al=.05/18
for l in('en','es','zh','ko','ar','hi'):
    d=(y['nll_wl27']-y['nll_q5k'])[L==l].astype('d').mean(1); b=d[g.integers(0,len(d),(40000,len(d)))].mean(1); print('WL27/Q5_K',l,'%+.2f'%(100*np.expm1(d.mean())),'95 %%: %+.2f %+.2f'%tuple(100*np.expm1(np.quantile(b,[.025,.975]))),'| corregido por 18: %+.2f %+.2f'%tuple(100*np.expm1(np.quantile(b,[al/2,1-al/2]))))
