import json,math,struct
D={}
for l in open('../antecedentes_codec/matrices.jsonl'):
    d=json.loads(l); D[d['b'],d['mat'],d.get('filas',256),d['brazo']]=d
M=('q12','up6','o0')
# pesos reales 0.5B
at=2*896*896+2*896*128; ml=3*896*4864; print('MLP / comprimidos',ml/(at+ml))
wm=ml/(at+ml)
for b in(3,4):
    print('---',b)
    for br in('exl3','fila +0','fila +2','fila256 +2','doble256 +2'):
        v={m:D[b,m,256,br]['En']/D[b,m,256,'comps']['En'] for m in M}; raw={m:D[b,m,256,br]['err']/D[b,m,256,'comps']['err'] for m in M}
        g=math.exp(sum(map(math.log,v.values()))/3); pond=math.exp(wm*math.log(v['up6'])+(1-wm)*(math.log(v['q12'])+math.log(v['o0']))/2)
        print(br,'igual tam',{k:round(x,3) for k,x in v.items()},'media %.3f ponderada por pesos %.3f'%(g,pond),'| err sin corregir',{k:round(x,3) for k,x in raw.items()})
    e={m:D[b,m,256,'exl3']['En'] for m in M}
    for br in('comps','fila +2','fila256 +2','doble256 +2'):
        r={m:D[b,m,256,br]['En']/e[m] for m in M}; print('  ',br,'/ rival imitado',{k:round(x,3) for k,x in r.items()},'media %.3f ponderada %.3f'%(math.exp(sum(map(math.log,r.values()))/3),math.exp(wm*math.log(r['up6'])+(1-wm)*(math.log(r['q12'])+math.log(r['o0']))/2)))
S=3.91; N=24*(at+ml); print('pesos',N)
for b,k,c,x in((3,.969,139776000,135285408),(4,1.007,184504320,180013728)):
    db=8*(c-x)/N; print(b,'bits extra %.4f'%db,'razon igual tam %.3f'%(k*S**db),'bytes extra %.2f%%'%(100*(c/x-1)))
    n=c-5591040+612096
    for f in(1.015,1.04,1.028): print('   proyeccion con error +%.1f%%: KL/EXL3 = %.3f'%(100*(f-1),k*f),' y a igual tamano %.3f'%(k*f*S**(8*(n-x)/N)))
    for m in M: print('   subida medida fila+0 / comps',m,round(D[b,m,256,'fila +0']['err']/D[b,m,256,'comps']['err'],4),'fila+2',round(D[b,m,256,'fila +2']['err']/D[b,m,256,'comps']['err'],4))
