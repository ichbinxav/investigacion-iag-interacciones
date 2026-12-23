"""Portable, slow CPU demo for the supplied archive. No pretrained file required."""
from pathlib import Path
import numpy as np
from tokenizers import Tokenizer
from codec import Reader
from model import forward
import argparse
parser=argparse.ArgumentParser()
parser.add_argument('text',nargs='?',default='The capital of France is')
parser.add_argument('--folder',default='.')
parser.add_argument('--steps',type=int,default=1)
args=parser.parse_args()
src=Reader(args.folder,'wl4')
tok=Tokenizer.from_str(src.tokenizer.decode())
ids=tok.encode(args.text,add_special_tokens=False).ids
if not ids or not 1<=args.steps<=32 or len(ids)+args.steps>1024:raise ValueError('Use a short nonempty prompt, at most 32 predictions and 1024 total tokens')
print('Source',src.cfg['model_type'],src.params)
for i in range(args.steps):
    last=forward(src,np.array(ids,dtype='i')[None,:])[-1]
    chunks=[src.emb(slice(j,j+2048))@last for j in range(0,src.cfg['vocab_size'],2048)]
    ids.append(int(np.concatenate(chunks).argmax()))
    print(tok.decode(ids,skip_special_tokens=False),flush=True)
