# Barrido local: bits de la tabla con y sin protect; bytes de tokenizador; exceso de GPTQ y AWQ; efecto de trellis
import json,glob,sys,re,numpy as np
M=sys.argv[1]+'/'; N=494032768; V=151936*896
R={}
for f in glob.glob(M+'WeightLab_barrido/dev/*/result.json'):
    d=json.load(open(f)); R[(d['target_bits'],d['mask'])]=(d['raw_ppl'],d['payload_bytes'],f)
print('pruebas',len(R),{b:sum(k[0]==b for k in R) for b in sorted({k[0] for k in R},key=str)})
base=[v for k,v in R.items() if k[0] in (16,16.0,None) or 'fp' in v[2] or 'base' in v[2]]; print('sin cuantizar',base)
for b in (2.5,2.75,3.0):
    for m in (3,11):
        if (b,m) not in R: print(b,m,'no esta'); continue
        rec=json.load(open(R[(b,m)][2].replace('result.json','records.json')))
        t=sum(x[2] for x in rec if 'embed' in x[0]); a=sum(x[2] for x in rec if x[0].startswith('asset'))
        print(b,'mascara',m,'protect' if m&8 else 'sin protect','PPL %.3f tabla %.3f MB = %.4f bits; activos %.3f MiB = %.4f bpp'%(R[(b,m)][0],t/1e6,8*t/V,a/2**20,8*a/N))
for n in ('gptq','awq'):
    d=json.load(open(M+f'Controles_externos/{n}-dev.json')); print(n,{k:v for k,v in d.items() if 'ppl' in k.lower() or 'bits' in k.lower()})
print('salto 2,5->2,75 en MiB',0.25*N/8/2**20,'; tokenizador 0,186 bpp en MiB',0.186*N/8/2**20)
