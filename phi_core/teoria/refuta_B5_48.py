"""Refutacion 48: el lenguaje vuelta contra y junto a 'automatas' (el rival que falta), y falsas alarmas en mundos quietos de parejas. Uso: quien semilla0 cuantas obs"""
import sys,os,time,random,importlib.util as iu
D=os.path.dirname(os.path.abspath(__file__))
s=iu.spec_from_file_location('m48',os.path.join(D,'48_comprueba.py')); M=iu.module_from_spec(s); s.loader.exec_module(M)
N=M.carga(os.path.join(D,'..','nucleo.py'),'nucleo48b'); q,a,b,obs=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4])
au=M.carga(os.path.join(D,'..','lenguajes','automatas.py'),'auto48b').LENGUAJES if 'auto' in q else []
L=au+([M.A.Vuelta()] if 'vuelta' in q else [])+([M.A.Vuelta(False)] if 'tabla' in q else []); t=time.time(); ac=0; fa=0
for i,sem in enumerate(range(a,a+b)):
    r=N.examina(M.U(M.mundo(random.Random(sem),30,4,'pares')),N.PhiCore(L,semilla=sem,seg=.3),n=obs); ac+=r['acierto']; fa+=bool(r['avisos'])
    if 'auto' in q or i==b-1: print(q,'obs',obs,'mundos',i+1,'acierto medio %.3f'%(ac/(i+1)),'con falsa alarma',fa,'gana',r['lenguaje'],'s %.0f'%(time.time()-t),flush=True)
