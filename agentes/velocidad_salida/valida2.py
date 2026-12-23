"""Puerta C0: logits frente al descodificador de referencia. uso: valida.py cpu|gpu"""
import os,sys,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from comun import *; GPU2=type('GPU2',(GPU,),dict(__init__=lambda s:(GPU.__init__(s),setattr(s,'L',s.t.mps.compile_shader(open(AQUI+'/nucleo2.metal').read())))[0]))
x=estados(); sr=compartida('ref'); ref=np.ndarray((2,3,16,V),'f4',sr.buf); F=['mix','q5','q6']; mix=np.fromfile(MIX,'u1'); S={k:compartida(k) for k in F[1:]}; Z={'mix':mix,**{k:np.ndarray(NM[k],'u1',s.buf) for k,s in S.items()}}; off=tabla(mascara(mix)); mal=0
def mira(n,y,r,**k):
    global mal; e=float(np.abs(y-r).max()); ig=int((y.argmax(1)==r.argmax(1)).sum()); ok=e<=.002 and ig==len(y); mal+=not ok; print(json.dumps(dict(formato=n,entradas=len(y),error_max=e,misma_primera=f'{ig}/{len(y)}',logit_max=round(float(np.abs(r).max()),2),pasa=ok,**k)),flush=True)
if sys.argv[1]=='cpu':
    c=CPU()
    for j,f in enumerate(F):
        for m in('f32','i8'):
            for n in(1,16):
                y=c(Z[f],f,x[:n],m,off).copy(); k={}
                if m=='i8': k=dict(desvio_frente_a_exacta_max=round(float(np.abs(y-ref[0,j,:n]).max()),3),primera_igual_que_exacta=int((y.argmax(1)==ref[0,j,:n].argmax(1)).sum()))
                mira(f,y,ref[int(m=='i8'),j,:n],modo=m,**k)
else:
    import io; g=GPU2(); X=g.t.from_numpy(x).to('mps')
    for j,f in enumerate(F):
        z=g.carga(io.BytesIO(Z[f]).read,NM[f],f); L=[(f,z)]+([('mix_rama',(z[0],g.rama(z[2])))] if f=='mix' else [])
        for k,q in L:
            for n in(1,16): mira(k,g(q,k,X[:n]).cpu().numpy(),ref[0,j,:n],modo='gpu2')
print('PUERTA','ABIERTA' if not mal else f'CERRADA ({mal} fallos)',flush=True); os._exit(mal>0)
