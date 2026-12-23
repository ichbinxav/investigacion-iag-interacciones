import sys; sys.path.insert(0,'/private/tmp/claude-501/s/042050857586/scratchpad/rondas')
from comun import *
P=Plan(W/'mps'); B=Banco.__new__(Banco); B.P=P; B.f=str(CAMP/'model/model.safetensors'); B.loc=threading.local(); B.pool=ThreadPoolExecutor(2); B.dev='cpu'
print('inicio',round(memoria(),3)); d=B.dif(None,P.partida); print(len(d),'teselas')
t=time.time()
for a in range(0,len(d),16):
    for x,f in B.lanza(d[a:a+16]): f.result()
    if a%480==0: m=memoria(); suelta(); print(a,round(time.time()-t,1),'s huella',round(m,3),'tras soltar',round(memoria(),3),flush=True)
