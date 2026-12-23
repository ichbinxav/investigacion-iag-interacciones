import sys,json;sys.path.insert(0,'/private/tmp/claude-501/s/042050857586/scratchpad/codec')
import weights as w,re,numpy as np
A="/Users/xavimartinezcontero/Library/Application Support/Claude/scratch-workspaces/ad246413-3b45-4d2e-a0b7-d16754450972/affbb7eb-a80a-41d0-b800-56ee458664fb/scratch-2026-12-22-bc9e4d/compensacion_05B/textos_nuevos/"
st=w.ST(w.BASE)
tot=0;g=0;n=0;cols=0
for k in st.keys():
  if re.search(r'layers\..*proj\.weight$',k):
    s=st.h[k]['shape'];a,b=st.h[k]['data_offsets'];tot+=b-a;assert s[1]%128==0;g+=s[0]*s[1]//128;n+=1;cols+=s[1]
print('base',n,'matrices',tot,'bytes',st.h['model.layers.0.mlp.down_proj.weight']['dtype'],'weights',g*128)
for b in(2,3,4):print(b,'bits: 16b+2 per group',g*(16*b+2),' +col scale FP16 (codec)',g*(16*b+2)+2*cols,' 16b+3',g*(16*b+3),'16b+2.5',g*(16*b+2.5), 'bpw',(16*b+2)/16)
for f,nm in((w.GPTQ,'gptq_of'),(w.AWQ,'awq_of')):
  s=w.ST(f);from collections import Counter;c=Counter();o=Counter()
  for k in s.keys():
    a,b=s.h[k]['data_offsets'];m=re.search(r'layers\..*proj\.(\w+)$',k)
    if m and m[1]!='bias':c[m[1]]+=b-a
    else:o[re.sub(r'\d+','N',k)]+=b-a
  print(nm,sum(c.values()),dict(c),s.h['model.layers.0.mlp.down_proj.qweight'],s.h['model.layers.0.mlp.down_proj.scales'],s.h['model.layers.0.mlp.down_proj.qzeros']);print('   other',dict(o),s.h.get('__metadata__'))
import glob
for f in sorted(glob.glob(A+'*/*.json')):
  j=json.load(open(f));print(f[len(A):],j['bytes_internos'],j.get('elegidos'),j['sha_carga'][:12],{k:v for k,v in j.items() if k not in('err','nll_ensayo','bytes_internos','sha_carga','elegidos')}, 'ensayo PPL %.4f'%np.exp(np.mean(j['nll_ensayo'])))
j=json.load(open(A+'analisis_f.json'));print(j['examen | wiki/comps3 | wiki/awq_of'])
for z in('wiki/compn4','wiki/comps4','wiki/gptq4','wiki/gptqf4'):
  e=json.load(open(A+z+'.json'))['err'];print(z,{k:v for k,v in e.items() if k.startswith('0.')})
