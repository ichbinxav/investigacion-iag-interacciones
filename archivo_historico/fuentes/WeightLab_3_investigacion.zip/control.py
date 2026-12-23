from budget import *
def matched(num,mode):
 old=Model(num,mode);raw=Model(num,'fp');out=Writer(num,mode+'index')
 for k,arr in old.idx.items():
  if 'embed' in k:continue
  for i,sh,o,n in arr:old.file.seek(o);out.add(k,i,sh,old.file.read(n))
 u=np.load(str(num)+'_dir.npy');plan=json.load(open(f'{num}_{mode}.plan'))
 for k,i,level,_,_ in plan:
  _,sh,o,n=raw.idx[k][i//1024];raw.file.seek(o)
  w=np.frombuffer(raw.file.read(n),'<f2').reshape(sh).astype('f')
  def quant(res):return nf4(res) if level==16 else sparse(res,-level) if level<0 else scalar(res,level)
  b=projection(w,u,quant) if k=='embed_out.weight' else quant(w)
  out.add(k,i,sh,b)
 out.finish()
if __name__=='__main__':matched(int(sys.argv[1]),sys.argv[2])
