import struct,urllib.request,sys,collections
BL={0:(1,4),1:(1,2),2:(32,18),3:(32,20),6:(32,22),7:(32,24),8:(32,34),10:(256,84),11:(256,110),12:(256,144),13:(256,176),14:(256,210),19:(256,74),20:(32,18),21:(256,110),22:(256,102),23:(256,136),26:(256,110),28:(256,82),29:(256,74),16:(256,66),17:(256,74),18:(256,98)}
NM={0:'F32',1:'F16',2:'Q4_0',3:'Q4_1',6:'Q5_0',7:'Q5_1',8:'Q8_0',10:'Q2_K',11:'Q3_K',12:'Q4_K',13:'Q5_K',14:'Q6_K',16:'IQ2_XXS',17:'IQ2_XS',18:'IQ3_XXS',20:'IQ4_NL',21:'IQ3_S',23:'IQ4_XS',28:'IQ2_S'}
def head(u,n):
    r=urllib.request.Request(u,headers={'Range':f'bytes=0-{n-1}','User-Agent':'python'});return urllib.request.urlopen(r,timeout=40).read(n)
for repo,f in(l.split() for l in sys.argv[1:]):
    b=head(f'https://huggingface.co/{repo}/resolve/main/{f}',7_000_000);p=0
    def g(t):
        global p;v=struct.unpack_from('<'+t,b,p)[0];p+=struct.calcsize(t);return v
    def s():
        global p;n=g('Q');v=b[p:p+n];p+=n;return v
    Z={0:'B',1:'b',2:'H',3:'h',4:'I',5:'i',6:'f',7:'?',10:'Q',11:'q',12:'d'}
    def val(t):
        if t==8:return s()
        if t==9:
            e=g('I');n=g('Q');return [val(e) for _ in range(n)][:3]
        return g(Z[t])
    assert b[:4]==b'GGUF';p=4;g('I');nt=g('Q');nk=g('Q')
    for _ in range(nk):s();val(g('I'))
    c=collections.defaultdict(lambda:[0,0]);body=[0,0];voc=0
    for _ in range(nt):
        n=s().decode();d=[g('Q') for _ in range(g('I'))];t=g('I');g('Q');N=1
        for x in d:N*=x
        k,z=BL[t];by=N//k*z;tag=n.split('.')[2] if n.startswith('blk') else n
        if len(d)>1:c[(tag if n.startswith('blk') else n,NM.get(t,t))][0]+=1;c[(tag if n.startswith('blk') else n,NM.get(t,t))][1]+=by
        if n.startswith('blk') and len(d)>1:body[0]+=N;body[1]+=by
        elif len(d)>1:voc+=by
    print(f,'body bytes',body[1],'bpw %.3f'%(8*body[1]/body[0]),'vocab',voc,{f'{a}:{t}':v[0] for (a,t),v in c.items()})
