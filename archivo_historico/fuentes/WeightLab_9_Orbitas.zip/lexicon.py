from tokenizers import Tokenizer
import json,numpy as np
def lex():
 tok=Tokenizer.from_file('tokenizer.json')
 b=[*range(33,127),*range(161,173),*range(174,256)]
 c=b[:]
 for i in range(256):
    if i not in b:c.append(256+len(b)-188);b.append(i)
 char=dict(zip(map(chr,c),b))
 def code(i):
    t=tok.id_to_token(i)
    if t is None or any(k not in char for k in t):return b''
    return bytes(char[k] for k in t)
 def missing(t):
    # count pending bytes only when a final valid leading byte is present
    for j in range(1,min(4,len(t))+1):
        a=t[-j]
        if 128<=a<=191:continue
        L=2 if 194<=a<=223 else 3 if 224<=a<=239 else 4 if 240<=a<=244 else 1
        return max(0,L-j)
    return 0
 B=[code(i) for i in range(151936)]
 return B,np.array([missing(t) for t in B]),np.array([bool(t) and 128<=t[0]<=191 for t in B])
if __name__=='__main__':
 B,M,C=lex();print(len(B),np.bincount(M),C.sum(),B[28812],B[30590])
