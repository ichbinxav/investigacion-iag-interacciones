import os,sys,struct,math
from pathlib import Path
import numpy as np
from motor import Reglas,minimo

def restricciones(ref,comp):
    if ref.shape!=comp.shape or not np.isfinite(ref).all() or not np.isfinite(comp).all():raise ValueError()
    rows=set()
    for x,y in zip(ref,comp):
        i=int(x.argmax())
        for a,b in ((0,0),(0,1),(1,0)):
            v=(x if a else y)[i]
            z=x if b else y
            bad=(z>v)|((z==v)&(np.arange(len(z))<i))
            bad[i]=False
            for j in np.flatnonzero(bad).tolist():
                rows.add((tuple(k for k,t in ((i,a),(j,b)) if t),
                          tuple(k for k,t in ((i,a),(j,b)) if not t)))
    return sorted(rows)

def prueba(root,output):
    # Cargar exactamente los estados, filas y referencias del verificador WL23.
    old=Path.cwd();sys.path.insert(0,str(root))
    try:
        os.chdir(root)
        src=Path('compact.py').read_text().split('W0=W')[0]
        env={'sys':sys}
        argv=sys.argv
        try:
            sys.argv=['compact.py','data'];exec(src,env)
        finally:sys.argv=argv
        from codec import decode
        raw=Path('joint0.5.bin').read_bytes()
    finally:os.chdir(old);sys.path.pop(0)
    T,W,ref=(env[k] for k in ('T','W','reference'))
    assert struct.unpack('<4sIII',raw[:16])==(b'WL23',1024,3584,64)
    sc=np.exp2(((np.unpackbits(np.frombuffer(raw[16:2704],'u1')).reshape(-1,6)@(1<<np.arange(5,-1,-1)))-32).astype('f')/16)
    def mask(s):
        x=int.from_bytes(s,'little');m=np.zeros(28,bool)
        if x>=math.comb(28,10):raise ValueError()
        for k in range(10,0,-1):
            j=max(j for j in range(28) if math.comb(j,k)<=x)
            m[j]=True;x-=math.comb(j,k)
        return m
    records=[];pos=2704
    for _ in range(16):
        meta=raw[pos:pos+192];bias=raw[pos+192:pos+320];pos+=320
        two=raw[pos:pos+64*612];pos+=64*612
        three=raw[pos:pos+64*500];pos+=64*500
        for i in range(64):
            records.append(meta[3*i:3*i+3]+bias[2*i:2*i+2]+two[612*i:612*i+612]+three[500*i:500*i+500])
    assert pos==len(raw)
    def logits(records,scale):
        blocks=[]
        for i in range(0,1024,64):
            batch=records[i:i+64]
            m=np.stack([mask(r[:3]) for r in batch])
            z=np.empty((64,28,128),'f')
            for k,b,l,h in [(~m,2,5,617),(m,3,617,1117)]:
                z[k]=decode(np.frombuffer(b''.join(r[l:h] for r in batch),'u1').reshape(-1,16*b+2),b)
            bias=np.frombuffer(b''.join(r[3:5] for r in batch),'<f2')
            blocks.append(T@(z.reshape(64,-1)/scale).T+bias)
        return np.hstack(blocks)
    comp=logits(records,sc)
    assert abs(float(((comp-ref)**2).mean())-.20524105)<1e-6
    gold=ref.argmax(1)
    def errors(s):
        vals=comp.copy();vals[:,list(s)]=ref[:,list(s)]
        return vals.argmax(1)!=gold
    def solve(n):
        rules=restricciones(ref[:n],comp[:n])
        c=minimo(Reglas(rules,'filas BF16 en menú binario WL23'))
        # Contraste independiente con el programa entero lineal de HiGHS.
        from scipy.optimize import milp,LinearConstraint,Bounds
        from scipy.sparse import lil_matrix
        M=lil_matrix((len(rules),1024));lb=[]
        for j,(a,b) in enumerate(rules):
            for i in a:M[j,i]=-1
            for i in b:M[j,i]=1
            lb.append(1-len(a))
        opt=milp(np.ones(1024),integrality=1,bounds=Bounds(0,1),
            constraints=LinearConstraint(M.tocsr(),lb,np.inf),options={'mip_rel_gap':0.0})
        assert opt.success and abs(opt.fun-c.inferior)<1e-6 and abs(opt.mip_dual_bound-c.inferior)<1e-6
        assert not errors(c.seleccion)[:n].any()
        return c.seleccion
    partial=solve(252);s=solve(len(T))
    # Formato híbrido. Sustituye la fila comprimida completa por BF16.
    flags=np.zeros(1024,'u1');flags[list(s)]=1
    packed=b'IC01'+raw[16:2704]+np.packbits(flags).tobytes()+b''.join(
        (W[i].view('u4')>>16).astype('<u2').tobytes() if flags[i] else r for i,r in enumerate(records))
    target=output/'hibrido.bin';target.write_bytes(packed)
    data=target.read_bytes();assert data[:4]==b'IC01'
    f=np.unpackbits(np.frombuffer(data[2692:2820],'u1')).astype(bool)
    scale=np.exp2(((np.unpackbits(np.frombuffer(data[4:2692],'u1')).reshape(-1,6)@(1<<np.arange(5,-1,-1)))-32).astype('f')/16)
    pos=2820;rr=[];wf=np.zeros_like(W)
    # Filas de relleno válidas para conservar el mismo orden de cálculo por lotes.
    dummy=bytes(1117)
    for i,full in enumerate(f):
        size=7168 if full else 1117
        r=data[pos:pos+size];pos+=size
        if full:wf[i]=(np.frombuffer(r,'<u2').astype('u4')<<16).view('f')
        rr.append(dummy if full else r)
    assert pos==len(data)
    out=logits(rr,scale);out[:,f]=(T@wf.T)[:,f]
    assert np.array_equal(out.argmax(1),gold)
    return dict(posiciones=len(T),filas=1024,errores_iniciales=int(errors([]).sum()),
        filas_minimas=len(s),indices=s,errores_finales=int((out.argmax(1)!=gold).sum()),
        bytes_WL23=len(raw),bytes_hibrido=len(data),bytes_BF16=W.size*2,
        filas_ajuste_252=len(partial),errores_otras_252=int(errors(partial)[252:].sum()))
