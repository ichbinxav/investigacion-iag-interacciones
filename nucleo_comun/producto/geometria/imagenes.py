import numpy as np, sys
from sklearn.datasets import load_sample_image
def foto(n):
    g=load_sample_image(n).mean(2)[::2,::2][:210,:210]; return (g>np.median(g)).astype(np.uint8)
def mapa(sem,ruido):
    r=np.random.default_rng(sem); y,x=np.mgrid[:210,:210]; z=np.zeros((210,210))
    for _ in range(12):
        a,b,s,q=r.uniform(0,210),r.uniform(0,210),r.uniform(15,40),r.choice([-1,1]); z+=q*np.exp(-((y-a)**2+(x-b)**2)/2/s/s)
    return ((z>np.median(z))^(r.random(z.shape)<ruido)).astype(np.uint8)
with open("img.txt","w") as f:
    for nom,x in [("aj_china",foto("china.jpg"))]+[(f"aj_mapa{int(100*q)}",mapa(1,q)) for q in(0,.02,.1)]+[("ex_flower",foto("flower.jpg"))]+[(f"ex_mapa{int(100*q)}",mapa(2,q)) for q in(0,.02,.1)]:
        f.write(nom+"\n"+"".join(map(str,x.ravel()))+"\n")
