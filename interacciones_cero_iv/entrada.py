"""Desplegar únicamente la fila de entrada solicitada. Peso original E8 de WL7 safe."""
import numpy as np
from empaquetar import pack
class Entrada:
    def __init__(self,m):
        rows=[];scales=[]
        for i,w in m.stream('gpt_neox.embed_in.weight'):
            offset=next(o for j,sh,o,n in m.idx['gpt_neox.embed_in.weight'] if i==j)
            m.file.seek(offset)
            assert m.file.read(5)==b'E'+bytes(4)
            assert (np.frombuffer(m.file.read(1024),'<f2')==1).all()
            r=np.frombuffer(m.file.read(2*len(w)),'<f2').astype('f')/2
            assert np.all(r>0)
            q=w/r[:,None]
            assert np.max(abs(q))<128 and np.all(q==np.rint(q))
            assert (q*r[:,None]).tobytes()==w.tobytes()
            rows.append(q.astype('i1'));scales.append(r)
        self.scale=np.concatenate(scales)
        self.b,self.off,self.col,self.delta=pack(np.vstack(rows))
        self.nbytes=sum(a.nbytes for a in vars(self).values())
    def __getitem__(self,i):
        r=self.b[i]
        a=np.empty((2,4,64),'i2')
        a[:,:3]=r&63
        a[:,3]=(r[:,0]>>6)|((r[:,1]>>6)<<2)|((r[:,2]>>6)<<4)
        q=a.ravel()-32
        l,h=self.off[i:i+2]
        q[self.col[l:h]]+=self.delta[l:h]
        return q*self.scale[i]
