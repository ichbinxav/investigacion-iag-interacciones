from motor import *
from sklearn.datasets import load_sample_image
import matplotlib as mpl
import numpy as np
from PIL import Image
with open('control.csv','w') as f:
 w=csv.writer(f);w.writerow(['image','method','after0','after1','calls'])
 for name,a in [('flower',load_sample_image('flower.jpg')),('hopper',np.array(Image.open(Path(mpl.get_data_path())/'sample_data/grace_hopper.jpg')))]:
    x=(a[:,:,0]>128).astype(int).flatten().tolist()
    for m in ['first','split','dorf']:
        for b in [2,4,8,16]:
            for p in [(b,b),(b,1)]:
                c=run(x,m,policy=p);w.writerow([name,m,*p,c])
