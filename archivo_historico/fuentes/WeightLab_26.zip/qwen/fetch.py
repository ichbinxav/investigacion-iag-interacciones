from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess,json,os
url='https://huggingface.co/Qwen/Qwen2.5-7B-Instruct/resolve/main/'
def read(job):
 i,l,h=job;file=Path('chunk%d'%i)
 if file.exists() and file.stat().st_size==h-l:return
 hdr='hdr%d'%i
 subprocess.run(['curl','-fsSL','--retry','2','--max-time','130','--max-filesize',str(h-l),'-D',hdr,'-r',f'{l}-{h-1}',url+'model-00001-of-00004.safetensors','-o',str(file)],check=True)
 assert file.stat().st_size==h-l and f'bytes {l}-{h-1}/' in Path(hdr).read_text().lower()
 os.remove(hdr);print(i,flush=True)
subprocess.run(['curl','-fsSL',url+'config.json','-o','config.json'],check=True)
size=1556110336+9376;step=67108864
with ThreadPoolExecutor(4) as pool:list(pool.map(read,[(i,l,min(l+step,size)) for i,l in enumerate(range(0,size,step))]))
