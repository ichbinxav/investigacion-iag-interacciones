"""Recalcula la tabla del 7B (seccion 62) desde tres_ideas/res_K.npz. Bytes: anade el cero de cada bloque, que rapida.py olvida.
El cuantizador del piloto (logits.py, quant) usa por bloque de 128 una escala y un cero entero: 28 bloques por fila, 4 bits (14 B) u 8 bits (28 B)."""
import sys,numpy as np
g=np.random.default_rng(27); I=g.integers(0,10,(50000,10)); P=g.integers(0,5,(50000,5)); P=np.stack([2*P,2*P+1],2).reshape(-1,10)
def ic(a,b,J): r=100*(a[J].mean(1)/b[J].mean(1)-1); return '[%.1f; %.1f]'%tuple(np.quantile(r,[.025,.975]))
for K in (1000,5000,15000,47520):
    z=np.load(f'{sys.argv[1]}/res_{K}.npz'); a,c,q,w,o=(z[k] for k in('individual','conjunta','q5k','wl27_archivo','original')); b=[k for k in z.files if 'bloques' in k][0]; nb=int(b.split('(')[1].split()[0])
    mb=lambda k,cero:(152064*1848+k*1792+19008+cero*(152064*14+k*14))/1e6
    print(f'K={K} MB publicado {mb(K,0):.1f}, con los ceros {mb(K,1):.1f} | KL individual {a[0].mean():.5f} conjunta {c[0].mean():.5f} bloques {z[b][0].mean():.5f} ({nb} filas, {mb(nb,0):.1f} MB)')
    print(f'   conjunta/individual {100*(c[0].mean()/a[0].mean()-1):+.2f} % {ic(c[0],a[0],I)} por pliegues {ic(c[0],a[0],P)} gana {(c[0]<a[0]).sum()}/10; sin la ventana que mas pesa: ',end='')
    j=np.argmax(a[0]-c[0]); r=np.delete(np.arange(10),j); print(f'{100*(c[0][r].mean()/a[0][r].mean()-1):+.2f} % (ventana {j})')
    print(f'   individual/Q5_K {100*(a[0].mean()/q[0].mean()-1):+.1f} % {ic(a[0],q[0],I)} por pliegues {ic(a[0],q[0],P)} gana {(a[0]<q[0]).sum()}/10')
    d=a[1]-o[1]; print(f'   PPL frente al original {100*(np.exp(d.mean())-1):+.2f} % [{", ".join("%.2f"%v for v in 100*(np.exp(np.quantile(d[I].mean(1),[.025,.975]))-1))}]')
print('WL27 archivo: diez ventanas %.5f, las seis no usadas %.5f; reparto libre 47520 en esas seis %.5f'%(w[0].mean(),w[0][4:].mean(),a[0][4:].mean()))
