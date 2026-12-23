"comps original (comp64.py) frente al mio, misma matriz, 256 filas"
import sys;sys.dont_write_bytecode=True;import pathlib;A=pathlib.Path(__file__).resolve().parent;b,mk=sys.argv[1:3]
sys.argv=['m',b,mk];exec(open(A/'matrices.py').read().split('DEF=')[0].replace('__file__','str(A/"x")'))
sys.path[:0]=[str(B.E64)];import comp64 as K;Y,O,_=K.cuantiza(W.astype('f'),b,Hc);print(mk,b,'comp64 original',err(Y),'mio',comps()[0],'bytes por peso*8',O.nbytes*8/W.size)
