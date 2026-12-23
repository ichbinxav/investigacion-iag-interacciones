"""Usa el predictor (dano = media, sobre fichas de entrada y salida, del dano uniforme a la anchura de su fila) para
repartir bits. El reparto usa SOLO cuentas de calibracion y puntos uniformes de dev. Lo que da es PREDICCION: no se carga el modelo."""
import json,heapq,math
from pathlib import Path
import numpy as np
from tokenizers import Tokenizer
R=Path(__file__).resolve().parents[2]; V=R/'resultados_vocabulario_05B'
W=Path('/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/work/mac_campaign')
tk=Tokenizer.from_file(str(W/'model/tokenizer.json'))
def tx(s): return [json.loads(l)['text'] for l in (W/f'data/{s}.jsonl').open() if l.strip()]
c=np.zeros(151936,np.int64);t=tx('cal')
for i in range(0,len(t),2000): np.add.at(c,np.array(tk.encode('\n\n'.join(t[i:i+2000]),add_special_tokens=False).ids),1)
z={s:np.array(tk.encode('\n\n'.join(tx(s)),add_special_tokens=False).ids)[:n*513].reshape(n,513) for s,n in(('dev',252),('test',574))}
orden=np.argsort(-c,kind='stable')
G={(s,r['name']):r for s in z for f in('grid','prot') for r in json.loads((V/f'{f}_{s}.json').read_text())['results']}
U=np.array([0,0]+[G['dev',f'trellis_{b}']['nll']-G['dev','ref_bf16']['nll'] for b in(2,3,4,5,6)])
def partes(x,s): e=U[x[z[s]]];return e[:,:-1].mean(),e[:,1:].mean()
def seg(m,lo,nh):
    x=np.full(m,lo)
    if nh: x[(np.arange(nh)*m)//nh]=lo+1
    return x
def anch(spec):
    x=np.zeros(151936,int)
    for k,a,b,lo,nh in spec: x[np.arange(a,b) if k=='id' else orden[a:b]]=seg(b-a,lo,nh)
    return x
print('A. Error del predictor en los 5 repartos no uniformes (nats). Peso de entrada fijado en 0,5 antes de mirar; 0 y 1 son contraste')
for s in z:
    P=[k for ss,k in G if ss==s and k.startswith('prot')];M=np.array([G[s,k]['nll']-G[s,'ref_bf16']['nll'] for k in P]);Q=np.array([partes(anch(G[s,k]['spec']),s) for k in P])
    for w in(0,.5,1):
        p=w*Q[:,0]+(1-w)*Q[:,1];print(f'  {s:4s} entrada {w:3.1f}: error absoluto medio {abs(p-M).mean():.4f}, maximo {abs(p-M).max():.4f}, orden correcto {(np.argsort(p)==np.argsort(M)).all()}')
    print(f'  {s:4s} rival "solo cuentan los bits medios": error absoluto medio {abs(U[3]-M).mean():.4f}')
print('B. Reparto optimo del predictor; alfa = cuenta anadida a cada fila')
def optimo(media,a):
    p=(c+a)/(c+a).sum();g=U[2:6]-U[3:7];assert (np.diff(g)<0).all()   # convexo: el voraz es optimo
    k=int(round((media-2)*151936));m=(p[:,None]*g).ravel();i=np.argpartition(-m,k-1)[:k];return 2+np.bincount(i//4,minlength=151936)
MAPA=151936*3//8
for s in z:
    r=G[s,'prot_cabeza_frec'];print(f"  {s} reparto hecho a mano, 53177600 B: medido {100*math.expm1(r['nll']-G[s,'ref_bf16']['nll']):+.2f} %, predicho {100*math.expm1(np.mean(partes(anch(r['spec']),s))):+.2f} %")
for media in(3,2.75,2.5,2.25):
    for a in(.01,.1,1):
        x=optimo(media,a);B=int((16*x+2).sum()*7)+MAPA
        print(f'  media {media:4.2f} alfa {a:4.2f}: {B} B con mapa; predicho dev {100*math.expm1(np.mean(partes(x,"dev"))):+.2f} %, test {100*math.expm1(np.mean(partes(x,"test"))):+.2f} %; filas 2..6 = {np.bincount(x,minlength=7)[2:].tolist()}')
