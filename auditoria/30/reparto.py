"""Auditoria 30. (a) contar palabras frente a sensibilidad en el desarrollo 1; (b) reparto con una parte del cupo Q6_K para los identificadores mas bajos (orden de fusion del vocabulario), mismos bytes.
La fraccion se elige SOLO dejando fuera cada idioma calibrado (sensibilidad3.npz); despues se mira el examen con la sensibilidad prevista. uso: reparto.py tmp"""
import sys,os,json,numpy as np
R=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..'))+'/wl28_salida'; T=sys.argv[1]; V,K=152064,33292; g=np.random.default_rng(30)
Z=np.load(R+'/desarrollo.npz'); li=Z['idioma']; I=[np.flatnonzero(li==l) for l in np.unique(li)]
for k in(5000,15000,30000,47520):
    a,b=(Z[f'kl_{n}_{k}'].astype('d').mean(1) for n in('multi','frec')); J=[i[g.integers(0,len(i),(10000,len(i)))] for i in I]; A,B=(np.mean([v[j].mean(1) for j in J],0) for v in(a,b)); print('desarrollo 1, %5d filas: KL sensibilidad / KL contar palabras = %.3f [%.3f %.3f]'%(k,np.mean([a[i].mean() for i in I])/np.mean([b[i].mean() for i in I]),*np.percentile(A/B,[2.5,97.5])))
s0=np.load(R+'/sensibilidad3.npz')['im']; s=s0*500; S=np.load(R+'/seleccion3.npz'); m0=S['mix_337']; X=np.load(T+'/sens.npz'); assert X['hecho'].all(); x=X['s']*500; pm=X['pm']; G=['en','es','zh','ko','ar','hi','fr','de','ja','ru','codigo']
def mez(q,f):
    k=round(K*(1-f)); m=np.zeros(V,bool); m[np.argsort(-q,kind='stable')[:k]]=1; m[np.flatnonzero(~m)[:K-k]]=1; assert m.sum()==K; return m
assert np.array_equal(mez(s0.mean(0),0),m0)
E=np.load(R+'/resultados3.npz'); L=E['idioma']; kl=lambda k,l:1e3*E['kl_'+k][L==l].astype('d').mean(); med=np.array([kl('q4im',l)-kl('mix_337',l) for l in G]); pre=x[:,m0].sum(1)
print('comprobacion en el examen, bajada de KL q4im->mix_337: medida',np.round(med,2),'prevista',np.round(pre,2),'cociente',np.round(pre/med,2))
m1=S['mix_330']; print('  mix_330->mix_337: medida',np.round([kl('mix_330',l)-kl('mix_337',l) for l in G],3),'prevista',np.round(x[:,m0&~m1].sum(1),3))
FR=[0,.05,.1,.15,.2,.25,.3,.4,.5]; lo=[np.mean([s[j,~mez(np.delete(s,j,0).mean(0),f)].sum() for j in range(6)]) for f in FR]; de=[s[:,~mez(s.mean(0),f)].sum(1).mean() for f in FR]
print('eleccion en calibracion: f, KL prevista sin proteger dejando fuera, y dentro'); [print('  %.2f %.3f %.4f'%z) for z in zip(FR,lo,de)]
print('examen: KL mix_337 publicada y cambio PREVISTO al reservar parte del cupo'); base=np.array([kl('mix_337',l) for l in G]); q5=np.array([kl('q5im',l) for l in G])
for f in FR:
    m=mez(s.mean(0),f); d=x[:,m0].sum(1)-x[:,m].sum(1); d=d*med/pre; n=base+d; print('  f=%.2f'%f,{l:round(float(v),2) for l,v in zip(G,n)},'| dentro %.3f (razon con Q5 %.2f) fuera %.3f (razon %.2f)'%(n[:6].mean(),n[:6].mean()/q5[:6].mean(),n[6:].mean(),n[6:].mean()/q5[6:].mean()),'peor idioma dentro frente a Q5 %.2f'%(n[:6]/q5[:6]).max(),'| masa protegida ru %.2f codigo %.2f'%(pm[9,m].sum(),pm[10,m].sum()))
