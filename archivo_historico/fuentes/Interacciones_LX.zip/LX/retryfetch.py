from source16 import *
def one(j):
 i,a,b,p=emb(j,True)
 if os.path.isfile(p):return
 u='https://huggingface.co/Qwen/Qwen2.5-7B-Instruct/resolve/main/model-00004-of-00004.safetensors?download=true'
 r=subprocess.run(['curl','-fsSL','--max-time','110','--max-filesize',str(b-a),'-r',f'{a}-{b-1}',u,'-o',p+'.alt'])
 if r.returncode==0 and os.path.getsize(p+'.alt')==b-a and hashlib.file_digest(open(p+'.alt','rb'),'sha256').hexdigest() in open('extra.log').read():
    print(j,flush=True)
    if not os.path.exists(p):os.rename(p+'.alt',p)
with cf.ThreadPoolExecutor(4) as pool:list(pool.map(one,[5,12,7,8,14,15,16,17]))
