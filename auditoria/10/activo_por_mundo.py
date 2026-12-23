"""En cuantos mundos el activo ORIGINAL lee menos que la BFS directa (mismas semillas del informe). Uso: CARPETA_H74"""
import sys,statistics as st;src=sys.argv[1];d='/'.join(__file__.split('/')[:-1])
import types;t=open(d+'/activo.py').read();t=t[:t.index('R=np.random')];sys.argv=['x',src];M={};exec(compile(t,'activo','exec'),M)
for nom,mk,n in [('mapa16x256',lambda s:M['world'](s,'random',16,256),30),('rejilla25x256',lambda s:M['world'](s,'grid',25,256),30)]:
    a=[];b=[]
    for i in range(n):
        f,o,ta=mk(7440000+i);refs=[M['plan'](f,o,*x)[0] for x in ta];a.append(M['activo'](f,o,ta,refs,False)[0]);b.append(M['bfsm'](f,o,ta,0))
    print(nom,'activo media %.0f mediana %.0f | BFS media %.0f mediana %.0f max %d | el activo lee menos en %d de %d'%(st.mean(a),st.median(a),st.mean(b),st.median(b),max(b),sum(x<y for x,y in zip(a,b)),n))
