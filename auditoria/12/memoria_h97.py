"""H97 de H100: tamano de la memoria consolidada frente a guardar las tablas. Uso: memoria_h97.py memory.json"""
import json,sys,ast,os
d=json.load(open(sys.argv[1]));b=bytearray();back={}
for k in d:
    n,t=ast.literal_eval(k);v=sum(x<<i for i,x in enumerate(t));b.append(n);b+=v.to_bytes((len(t)+7)//8,'little')
i=0;out=[]
while i<len(b):
    n=b[i];s=((1<<n)+7)//8;v=int.from_bytes(b[i+1:i+1+s],'little');out.append((n,tuple(v>>j&1 for j in range(1<<n))));i+=1+s
assert out==[ast.literal_eval(k) for k in d]
print('publicada (63 representantes, texto):',os.path.getsize(sys.argv[1]),'bytes; 365 tablas de 32 bits sin memoria:',365*4,'; los 63 en binario, vuelta exacta:',len(b))
