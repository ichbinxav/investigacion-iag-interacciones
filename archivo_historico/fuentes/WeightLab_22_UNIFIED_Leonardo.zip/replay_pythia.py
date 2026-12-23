"""Run from the extracted WeightLab_Cancelacion archive AFTER bash setup.sh."""
import json,numpy as np,sys,os
from pathlib import Path
# This script is copied to the archive root for execution.
from model import Model
out=Path(sys.argv[1]).resolve();ids=np.load('hold.npy')[:8];r={}
for tag in ['safe','v4c']:
 m=Model(70,tag);r[tag]=m.eval(ids);m.file.close();print(tag,r[tag]['ppl'],flush=True)
os.chdir('improved');sys.path.insert(0,os.getcwd());from apply6 import Chosen
for tag in ['chosen','negative']:
 m=Chosen(tag);r[tag]=m.eval(ids);m.file.close();print(tag,r[tag]['ppl'],flush=True)
out.write_text(json.dumps(r,indent=2))
