"""El ejemplo de dos triangulos de la nota H118 con f=2: coste real y atajo. Usa C y minimax de teoremas.py."""
import sys;from pathlib import Path
src=(Path(sys.argv[1])/'teoremas.py').read_text().split("modo,m,f=")[0];exec(src)
Q=[3,5,6,24,40,48]
for f in range(4):print('f',f,'C_{f+1}',C(Q,6,f+1),'Q_f=C+f',C(Q,6,f+1)+f,'atajo',3*(f+1)+f)
# comprobacion directa del minimax en un caso pequeno del mismo tipo: un triangulo (3 canales)
globals()['m']=3
for f in(0,1,2):print('un triangulo f',f,'minimax',minimax(range(8),[3,5,6],f),'formula',C([3,5,6],3,f+1)+f)
