import sys,json,struct,pathlib; sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent/'lib')); import numpy as np, vq; from comun import MODELO,FASE1,V
f=open(MODELO/'model.safetensors','rb');n=struct.unpack('<Q',f.read(8))[0];h=json.loads(f.read(n));TB=np.load(V/'datos/tablas.npz')
for nom in (FASE1[0],FASE1[4]):
    a,b_=h[nom]['data_offsets'];f.seek(8+n+a);W=(np.frombuffer(f.read(b_-a),'<u2').astype('<u4')<<16).view('<f4').reshape(h[nom]['shape'])
    for b in (2,3):
        for v in (6,8):
            y,o=vq.rejilla(W,b,v,1,TB[f'b{b}_v{v}_r1'],cola=1,bytes_=True);d=vq.decodifica(o,b,v,1,TB[f'b{b}_v{v}_r1'],cola=1);print(nom[13:],b,1<<v,'bytes reales',o.nbytes,'esperados',W.size//128*(16*b+2),'dif max descodificado/codificador',abs(d.reshape(W.shape)-y).max(),'max |W|',abs(W).max())
