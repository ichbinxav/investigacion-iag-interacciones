import json,sys,numpy as np
W=sys.argv[1]; R=W+'/rondas_05B/'; C=W+'/compensacion_05B/'
P=json.load(open(R+'mps/plan.json')); B=json.load(open(R+'brazos.json'))['brazos']; z=np.load(R+'mps/escalas.npz')
print({k:P[k] for k in ('bytes_base','parametros','coste_plan')if not isinstance(P[k],(dict,list)) }, 'fuera',P['fuera_del_plan'])
g=P['grupos']; print('embed',g.get('embed'))
cols={n:len(z[n]) for n in z.files}; RR={n:np.array([t[1] for t in v]) for n,v in P['plan'].items()}
nw={n:int(RR[n].sum()*cols[n]) for n in RR}
emb='model.embed_tokens.weight'; print('weights int',sum(v for n,v in nw.items() if n!=emb),'emb',nw[emb])
for a,x in B.items():
    b={n:np.array(v,int) for n,v in x['bits'].items()}
    code={n:int((RR[n]*(cols[n]//128)*(16*b[n]+2)).sum()) for n in b}
    i=sum(v for n,v in code.items() if n!=emb); w=sum(v for n,v in nw.items() if n!=emb)
    sc=sum(2*cols[n] for n in b if n!=emb)
    e=b[emb]; h={k:round(float((RR[emb]*(e==k)).sum()/RR[emb].sum()),4) for k in range(2,7)}
    print(a,x['bytes'],'int codes+gs',i,'bpw',round(8*i/w,4),'fp16 col scales',sc,'emb',code[emb],'emb bpw',round(8*code[emb]/nw[emb],4),'rows',h)
ex=json.load(open(R+'examen.json')); E={k:np.array(v) for k,v in ex['nll'].items()}
S={f:np.load(C+'resultados/sellado/%s.npy'%f)[:512].reshape(512,-1).mean(1) for f in ['orig','codec2','codecq2','comp2','compn2','codec3','codecq3','comp3','compn3']}
print('orig max|diff|',abs(E['original']-S['orig']).max(),'mean',(E['original']-S['orig']).mean())
o=S['orig'].mean()
print('damage ln: ',{k:round(float(v.mean()-o),4) for k,v in S.items()},{k:round(float(v.mean()-E['original'].mean()),4) for k,v in E.items()})
for f in ['compn2','compn3']: print(f, json.load(open(C+'resultados/%s.json'%f)).keys() )
