"""Abre los resultados de todos los bloques, sin cargar los pesos. NumPy es suficiente."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
from pathlib import Path
import numpy as np,csv,json,sys
os.chdir(Path(__file__).parent)
out=Path('resultados');out.mkdir(exist_ok=True)
def write(name,items):
 (out/(name+'.json')).write_text(json.dumps(items,ensure_ascii=False,indent=2))
def table(name,rows):
 with open(out/(name+'.csv'),'w',encoding='utf-8',newline='') as f:
    q=csv.DictWriter(f,fieldnames=list(rows[0]));q.writeheader();q.writerows(rows)
def digits():
 z=np.load(out/'pred_digitos.npz')
 pred=z['pred'].astype('d')
 assert pred.shape==(8,2,7,360,10)
 acc=(pred.argmax(-1)==z['target']).astype(float)
 ce=np.logaddexp.reduce(pred,axis=-1)-np.take_along_axis(pred,z['target'][None,None,None,:,None],axis=-1)[...,0]
 mse=((pred-pred[:,:,:1])**2).mean(-1)
 names=z['tags'].tolist()
 rows=[];stats=[]
 rng=np.random.default_rng(42)
 for j,n in enumerate([32,216]):
    draw=rng.integers(360,size=(10000,360),dtype='i4')
    for i,tag in enumerate(names):
       rows.append(dict(n=n,regla=tag,acierto=float(acc[:,j,i].mean()*100),ce=float(ce[:,j,i].mean()),ecm=float(mse[:,j,i].mean())))
    for a,b in [(4,3),(5,3),(4,6),(5,6)]:
       diff=(acc[:,j,a]-acc[:,j,b])*100
       per=diff.mean(-1)
       interval=np.quantile(diff.mean(0)[draw].mean(-1),[.025,.975])
       stats.append(dict(n=n,nuevo=names[a],base=names[b],pp=float(diff.mean()),bajo=float(interval[0]),alto=float(interval[1]),mejor=int(sum(per>1e-10)),peor=int(sum(per< -1e-10)),delta_ce=float((ce[:,j,a]-ce[:,j,b]).mean()),delta_ecm=float((mse[:,j,a].mean()/mse[:,j,b].mean()-1)*100)))
 write('resumen_digitos',dict(medias=rows,contrastes=stats))
 table('medias_digitos',rows);table('contrastes_digitos',stats)
 print('Dígitos',rows[7:],stats[4:])
def testid(seq):
 def grams(r):return {tuple(r[i:i+8]) for i in range(len(r)-7)}
 seen=set().union(*(grams(r) for r in seq[:17]));idx=[]
 for i,row in enumerate(seq[17:]):
    if not seen.intersection(grams(row)):
       idx.append(i+17);seen.update(grams(row))
 assert len(idx)==22 and set(range(17,41))-set(idx)=={18,34}
 return (np.array(idx)[:,None]*24+np.arange(24)).ravel()
def qwen():
 V=152064;N=216;params=7615616512
 z=np.load('datos/scores19.npz')
 tags=['ref_cabeza','cuatro','tres','azar','peso','individual','conjunta','regularizada','bf16_total']
 ids=testid(z['seq']);tgt=z['seq'][:,1:].ravel()[ids]
 den=np.full((9,2,528),-np.inf)
 correct=np.zeros((9,528));mx=np.full((9,528),-np.inf);pred=np.zeros((9,528),'i4')
 err=np.zeros((9,528));cal=np.zeros(5)
 pieces=[];banks=[]
 for j in range(19):
    with np.load(f'temporal/res{j}.npz') as r:
       den=np.logaddexp(den,r['logden'])
       correct+=r['correct']
       pred=np.where(r['maxlog']>mx,r['pred'],pred);mx=np.maximum(mx,r['maxlog'])
       err+=r['err'];cal+=r['cal'];banks.append(r['masks'])
       pieces.append(dict(fragmento=j,bytes=int(r['bytes_head']),sha256=str(r['sha'])))
 masks=np.unpackbits(np.concatenate(banks,1),axis=2,bitorder='little')[:,:,:28]
 assert masks.shape==(5,V,28) and np.all(masks.sum(2)==10)
 headcost=sum(x['bytes'] for x in pieces)
 assert headcost==V*1564
 old=V*28*66
 body=3329046016-old
 assert np.isclose(3329046016*8/params,3.4970731635495462)
 loss=den-correct[:,None]*np.array([1.,np.float32(.85)])[None,:,None]
 assert np.all(loss>=-1e-4) and np.isfinite(loss).all()
 prior=z['loss'][:,[4,3]][:,:,ids-N]
 print('Máximos desvíos de controles',abs(loss[1]-prior[4]).max(),abs(loss[8]-prior[0]).max())
 checks={name:float(abs(loss[i]-prior[j]).max()) for name,i,j in [('paths',1,4),('bf16',8,0)]}
 assert max(checks.values())<.001,checks
 loss=np.concatenate([loss,prior[1:2]],axis=0);tags.append('tc4_total')
 rows=[]
 for i,name in enumerate(tags):
    size=[V*3584*2,old,V*28*50]+[headcost]*5+[V*3584*2,old]
    rows.append(dict(regla=name,PPL=float(np.exp(loss[i,0].mean())),PPL085=float(np.exp(loss[i,1].mean())),acierto=float(100*(pred[i]==tgt).mean()) if i<9 else None,rmse_ajuste=float(np.sqrt(cal[i-3]/(N*V))) if i in range(3,8) else None,rmse_prueba=float(np.sqrt(err[i].sum()/(528*V))) if i<8 else None,bits_cabeza=8*size[i]/(V*3584),bits_total=8*(body+size[i] if i<8 else [15231298560,3927362560][i-8])/params))
 contrasts=[]
 draw=np.random.default_rng(20261221).integers(22,size=(10000,22))
 for a,b in [(7,5),(6,5),(5,4),(7,4),(6,4),(7,1),(6,1),(5,1),(7,9),(6,9),(5,9),(1,9),(0,9),(7,3),(7,2),(4,1),(2,1)]:
    for t,fac in enumerate([1.,.85]):
       d=(loss[a,t]-loss[b,t]).reshape(22,24).mean(1)
       lo,hi=np.quantile(np.expm1(d[draw].mean(1))*100,[.025,.975])
       contrasts.append(dict(nuevo=tags[a],base=tags[b],factor=fac,variacion=float(np.expm1(d.mean())*100),bajo=float(lo),alto=float(hi),ventanas_mejor=int(sum(d<0))))
 pairs=[]
 for i in range(5):
    for j in range(i):
       swap=((masks[i]!=masks[j]).sum(1)/2)
       pairs.append(dict(a=tags[i+3],b=tags[j+3],intercambios=float(swap.mean()),sin_cambio=float((swap==0).mean())))
 np.savez_compressed(out/'perdidas_qwen.npz',loss=loss,indices=ids,tgt=tgt,logits_correctos=correct,top1=pred,tags=tags,factores=[1.,.85])
 write('resumen_qwen',dict(controles=checks,bytes_antes=old,bytes_despues=headcost,proyeccion=body+headcost,medias=rows,contrastes=contrasts,mascaras=pairs))
 for name,obj in [('qwen',rows),('contrastes_qwen',contrasts),('intercambios',pairs),('fragmentos',pieces)]:table(name,obj)
 print(rows);print(contrasts[:4])
if __name__=='__main__':
 if '--solo-qwen' not in sys.argv:digits()
 if '--solo-digitos' not in sys.argv:qwen()
