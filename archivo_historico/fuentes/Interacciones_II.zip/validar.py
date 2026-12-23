"""Agrega controles sin recalibración. Compara los errores sobre los mismos objetivos."""
from resumen import np,out,write,table,testid,Path
def main():
 V=152064
 z=np.load('datos/scores19.npz')
 raw=z['loss'][:,[4,3]]
 short=np.arange(264,408);long=testid(z['seq']);whole=np.r_[short,long]
 idx=np.r_[short,whole,whole];tgt=z['seq'][:,1:].ravel()[idx]
 den=np.full((5,2,len(idx)),-np.inf)
 correct=np.zeros((5,len(idx)));mx=np.full_like(correct,-np.inf);pred=np.zeros_like(correct,dtype='i4')
 err=np.zeros_like(correct);err_primary=np.zeros((9,len(long)))
 for j in range(19):
    with np.load(f'temporal/control{j}.npz') as r:
       den=np.logaddexp(den,r['den'])
       correct+=r['correct']
       pred=np.where(r['mx']>mx,r['pred'],pred);mx=np.maximum(mx,r['mx'])
       err+=r['err']
    err_primary+=np.load(f'temporal/res{j}.npz')['err']
 loss=den-correct[:,None]*np.array([1.,np.float32(.85)])[None,:,None]
 assert np.all(loss>=-1e-4) and np.isfinite(loss).all()
 keys=['paths','tc4','bf16']
 checks={'paths':float(abs(loss[1,:,:144]-raw[4][:,short-216]).max()),'tc4':float(abs(loss[1,:,144:816]-raw[1][:,whole-216]).max()),'bf16':float(abs(loss[0,:,816:]-raw[0][:,whole-216]).max())}
 print(checks)
 assert max(checks.values())<.001
 orig=np.load(out/'perdidas_qwen.npz');pick=[0,1,5,6,7]
 sets=[('paths',528,orig['loss'][pick],orig['top1'][pick],orig['tgt'],err_primary[pick])]
 for name,k,p in [('paths',0,144),('tc4',144,144),('bf16',816,144),('tc4',288,528),('bf16',960,528)]:
    sel=slice(k,k+p)
    sets.append((name,p,loss[:,:,sel],pred[:,sel],tgt[sel],err[:,sel]))
 data=[];contr=[];wins=[]
 tags=['original','cuatro','individual','conjunta','regularizada']
 for name,p,l,t,y,er in sets:
    for j,key in enumerate(tags):
       data.append(dict(cuerpo=name,n=p,regla=key,ppl=float(np.exp(l[j,0].mean())),ppl085=float(np.exp(l[j,1].mean())),rmse=float(np.sqrt(er[j].mean()/V)),acierto=float(100*(t[j]==y).mean())))
    m=p//24
    draw=np.random.default_rng(20261221).integers(m,size=(10000,m))
    def mse(j):return er[j].reshape(m,24).mean(1)
    for a,b in [(3,2),(4,2),(3,1),(4,1)]:
       delta=(l[a,0]-l[b,0]).reshape(m,24).mean(1)
       lo,hi=np.quantile(100*np.expm1(delta[draw].mean(1)),[.025,.975])
       erlo,erhi=np.quantile(100*(np.sqrt(mse(a)[draw].mean(1)/mse(b)[draw].mean(1))-1),[.025,.975])
       contr.append(dict(cuerpo=name,n=p,nuevo=tags[a],base=tags[b],delta_ppl=float(100*np.expm1(delta.mean())),bajo=float(lo),alto=float(hi),gana=int(sum(delta<0)),delta_rmse=float(100*(np.sqrt(er[a].sum()/er[b].sum())-1)),rmse_bajo=float(erlo),rmse_alto=float(erhi),gana_rmse=int(sum(mse(a)<mse(b)))))
    for j in range(m):
       block=slice(j*24,j*24+24)
       wins.append(dict(cuerpo=name,n=p,ventana=int((long if p==528 else short)[j*24]//24),delta_ppl=float(100*np.expm1((l[3,0,block]-l[2,0,block]).mean())),delta_rmse=float(100*(np.sqrt(er[3,block].sum()/er[2,block].sum())-1))))
 table('validacion',data);table('validacion_contrastes',contr);table('ventanas',wins)
 write('validacion',dict(controles=checks,medias=data,contrastes=contr,ventanas=wins))
 print(*contr[::4],sep='\n')
if __name__=='__main__':main()
