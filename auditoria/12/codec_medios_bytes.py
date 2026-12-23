"""H95-H96: el mismo programa descubierto, escrito en medios bytes en vez de bytes. Decodificador propio.
Medios bytes: 0-8 variable; 9 tabla generica + aridad; 10/11 referencia (normal/complemento) + numero;
12 tabla de 3 entradas; 13 tabla de 2; 14 tabla completa de 9 entradas en orden. Uso: codec CARPETA_H91_H99"""
import json,sys,random,statistics as st,zlib
import numpy as np
X=np.array([[i>>(8-j)&1 for j in range(9)] for i in range(512)],dtype=np.uint8)
def unpack(b,n):return np.unpackbits(np.frombuffer(b,dtype=np.uint8),bitorder='little')[:1<<n]
def nib(v):
    v=list(v)+[0]*(-len(v)%4);return [int(v[i]+2*v[i+1]+4*v[i+2]+8*v[i+3]) for i in range(0,len(v),4)]
def convierte(code,lib):
    def w(i):
        op=code[i];i+=1
        if op<0x40:return [op],i
        if op<0x80:
            k=(op-0x40)%32;n=lib[k][0];h=[10+(op-0x40)//32,k];assert k<16
        else:
            n=op-0x80;s=(2**n+7)//8;t=nib(unpack(code[i:i+s],n));i+=s
            if n==9 and code[i:i+9]==bytes(range(9)):return [14]+t,i+9
            h=({3:[12],2:[13]}.get(n) or [9,n])+t
        for _ in range(n):c,i=w(i);h+=c
        return h,i
    z,i=w(0);assert i==len(code)
    z+=[15]*(len(z)%2);return bytes(z[j]*16+z[j+1] for j in range(0,len(z),2))
def lee(b,lib):
    z=[q for v in b for q in(v>>4,v&15)]
    def bits(i,n):
        m=((1<<n)+3)//4;return np.array([z[i+j//4]>>(j%4)&1 for j in range(1<<n)],dtype=np.uint8),i+m
    def w(i):
        op=z[i];i+=1
        if op<9:return X[:,op],i
        if op==14:t,i=bits(i,9);return t,i
        fl=0
        if op in(10,11):n,raw=lib[z[i]];i+=1;fl=op-10;t=unpack(raw,n)
        else:
            if op==9:n=z[i];i+=1
            else:n={12:3,13:2}[op]
            t,i=bits(i,n)
        k=np.zeros(512,dtype=int)
        for _ in range(n):c,i=w(i);k=2*k+c
        return t[k]^fl,i
    y,i=w(0);assert i==len(z) or (i==len(z)-1 and z[i]==15);return y
def original(code,lib):
    def w(i):
        op=code[i];i+=1
        if op<0x40:return X[:,op],i
        if op<0x80:n,raw=lib[(op-0x40)%32];f=(op-0x40)//32
        else:n=op-0x80;s=(2**n+7)//8;raw=code[i:i+s];i+=s;f=0
        k=np.zeros(512,dtype=int)
        for _ in range(n):c,i=w(i);k=2*k+c
        return unpack(raw,n)[k]^f,i
    return w(0)[0]
def ic(v,B=4000):
    r=random.Random(12);b=sorted(st.mean(r.choices(v,k=len(v))) for _ in range(B));return round(st.mean(v),2),round(b[100],2),round(b[-101],2)
rows=json.load(open(sys.argv[1]+'/struct_final.json'))['rows'];out=[]
for r in rows:
    q=dict(seed=r['seed'],regime=r['regime'],lib=r['lib_bytes'],lib2=len(r['memory']['library']));ref=None   # biblioteca nueva: 1 byte por tabla de 3 (todas lo son)
    for m in('cold','memory'):
        lib=[(n,bytes.fromhex(b)) for n,b in r[m]['library']];assert all(n==3 for n,_ in lib)
        c=bytes.fromhex(r[m]['code']);y=original(c,lib);b=convierte(c,lib)
        assert np.array_equal(lee(b,lib),y);assert ref is None or np.array_equal(ref,y);ref=y
        q[m]=len(c);q[m+'2']=len(b)
    out.append(q)
print(len(out),'funciones, dos codigos cada una: vuelta exacta en las 512 entradas')
for g in('related','novel','overlap','random'):
    a=[q for q in out if q['regime']==g];print(g,{k:round(st.mean(q[k] for q in a),2) for k in('cold','memory','cold2','memory2')},'frio nuevo - memoria publicada',ic([q['cold2']-q['memory'] for q in a]))
W={}
for q in out:W.setdefault(q['seed'],[]).append(q)
def tot(f):return ic([f(w) for w in W.values()])
for a,b,l in(('cold','memory','lib'),('cold2','memory2','lib2')):
    print('por mundo (4 tareas)',a,tot(lambda w:sum(q[a] for q in w)),b+'+biblioteca',tot(lambda w:sum(q[b] for q in w)+w[0][l]),'frio-memoria',tot(lambda w:sum(q[a]-q[b] for q in w)-w[0][l]))
    R=[q for q in out if q['regime']=='related'];print('  relacionadas necesarias para amortizar',round(st.mean(q[l] for q in R)/st.mean(q[a]-q[b] for q in R),2))
