import json,sys,numpy as np
W=sys.argv[1]; R=W+'/rondas_05B/'; C=W+'/compensacion_05B/'
e=json.load(open(R+'examen.json')); print(list(e), {k:list(v)[:9] for k,v in e['brazos'].items()})
print(json.dumps({k:v for k,v in e.items() if k!='brazos'})[:1500])
z=np.load(R+'ventanas.npz')['examen']; ids=np.load(C+'ids_examen.npy',mmap_mode='r'); print('ids',z.shape,ids.shape, ids.dtype)
a=np.array(ids).reshape(-1) 
b=z.reshape(-1)
print('same ids first512 flat', (a[:len(b)]==b).all() if len(a)>=len(b) else None)
if ids.ndim==2 and ids.shape[1]==256: print('256 variant', (np.array(ids[:512])==z[:,:256]).all())
for f in ['orig','codec2','codecq2','comp2','compn2','codec3','codecq3','comp3','compn3','codec4','compn4','gptq4']:
    x=np.load(C+'resultados/sellado/%s.npy'%f); x=x.reshape(len(x),-1).mean(1)
    print(f,x.shape,'all %.3f first512 %.3f rest %.3f'%tuple(np.exp(x[s].mean()) for s in (slice(None),slice(0,512),slice(512,None))))
P=json.load(open(R+'mps/plan.json')); print('plan',list(P))
