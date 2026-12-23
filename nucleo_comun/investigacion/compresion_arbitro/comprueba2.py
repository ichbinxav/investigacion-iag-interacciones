"""Bits: repite sumas con el guion ajeno desde esta carpeta y mira si los costes son multiplos de 2048. Contraejemplo con ruido propio de cada reparto."""
import io,contextlib,os,numpy as np
A=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'compresion_bits','analiza.py')
src=open(A).read().replace("OUT=open('resultados.txt','w')","OUT=io.StringIO()").split("np.savez(")[0]
BUF_=io.StringIO()
with contextlib.redirect_stdout(BUF_): exec(src)
G0=BUF_.getvalue();old=open(os.path.join(os.path.dirname(A),'resultados.txt')).read()
FF=open('comprueba2.txt','w')
def di(*a): print(*a,flush=True);print(*a,file=FF,flush=True)
di('salida identica a la guardada',G0.strip()==old.strip())
c=[v[1] for v in S['partida'].values()];di('costes sueltos',len(c),'no multiplos de 2048:',sum(x%2048!=0 for x in c),'tope',(185236167-nb(PART))/2048)
for n,x in C.items(): q=mv(PART,x['cambios']);di(n,'bytes reales',nb(q),'<= tope',nb(q)<=185236167)
for nom,bn,M,D in conj:
    if len(M)>=12:
        r=D-M.sum(0);di(nom,'resto por mitades de ventanas',r[::2].mean().round(4),r[1::2].mean().round(4),'ventanas con resto>0',int((r>0).sum()),'de 64')
# ruido propio de cada reparto: ninguna interaccion sistematica, y aun asi suma > real
g=np.random.default_rng(0);t=[]
for _ in range(4000):
    a=g.normal(0,.003,48);xi=g.normal(0,.003,48);d=a+xi;s=np.argsort(d)[:24];t.append((d[s].sum(),a[s].sum()+g.normal(0,.003)))
t=np.array(t).mean(0);di('juguete sin interaccion sistematica: suma',t[0].round(4),'real',t[1].round(4),'cociente',(t[1]/t[0]).round(3))
