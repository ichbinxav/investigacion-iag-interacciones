from pathlib import Path
import sys
d=Path('DFAN-HAD-main')
sys.path.insert(0,str(d.resolve()))
for file in ['train.py','test.py']:
 p=d/file;p.write_text(p.read_text().replace('.cuda()', '.cpu()'))
s=(d/'main.py').read_text().replace('.cuda()', '.cpu()').replace("np.array(dataset['data'], dtype=float)","np.array(dataset['data'], dtype=float)[:,:,1::2]").replace('AD_result, _ = model.RX(rec_result-data)','AD_result, _ = model.RX(rec_result-data)\n    np.save("dfan_"+args.dataset_name+".npy",AD_result); return')
import torch,numpy as np,random
torch.set_num_threads(1);torch.manual_seed(50);np.random.seed(50);random.seed(50)
exec(s)
