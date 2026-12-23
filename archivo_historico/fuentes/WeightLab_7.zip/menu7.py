from pack import *
from pathlib import Path
from scipy.optimize import milp,Bounds,LinearConstraint
from scipy.sparse import kron,eye
exec('def optimize'+Path('select6.py').read_text().split('def optimize')[1].split('def write')[0])
def run(src,g,tag):
 m=Model(70,src);o=Writer(70,tag)
 o.add('_order',0,[0],z(np.argsort(m.mapping).astype('<u2').tobytes()))
 for k,arr in m.idx.items():
  if 'embed_out' in k:continue
  for i,sh,off,n in arr:m.file.seek(off);o.add(k,i,sh,m.file.read(n))
 arr=np.load('menus/'+g+'.npz');cap=int(70426624*2.75/8)-o.f.tell()-8500
 js,log=optimize(arr['Z'],arr['H'],arr['N'],cap)
 for l,j in enumerate(js):
  i=l*1024;o.add('embed_out.weight',i,[min(1024,50304-i),512],Path(f'bank/{i}-{j}').read_bytes())
 o.finish();assert o.n==70426624
 json.dump(log,open(tag+'.json','w'))
 print(tag,log['kl_path'],flush=True)
if __name__=='__main__':
 for i,g in enumerate(['1.24','1.49','1.71','level3']):run(('in'+g if i<3 else g),g,'m'+str(i))
