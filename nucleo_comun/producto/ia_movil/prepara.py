"""Estados reales y resumen de la capa de salida. Deja los archivos grandes en la carpeta temporal (sys.argv[1])."""
import sys,json,time,numpy as np,torch
from transformers import AutoModelForCausalLM as M
P="/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/work/mac_campaign/model"
O=sys.argv[1]; t0=time.time(); torch.set_num_threads(1); dev='mps' if torch.backends.mps.is_available() else 'cpu'
F=[json.loads(l) for l in open('../../energia/ia_movil/fichas.jsonl')]
m=M.from_pretrained(P,local_files_only=True,torch_dtype=torch.float16).to(dev).eval(); print('carga',time.time()-t0,flush=True)
H=[];meta=[];y=[]
with torch.no_grad():
    for b in range(0,len(F),8):
        L=F[b:b+8]; n=max(len(r['ctx'])+len(r['sal']) for r in L)
        x=torch.full((len(L),n),151643); k=torch.zeros_like(x)
        for i,r in enumerate(L): s=r['ctx']+r['sal']; x[i,:len(s)]=torch.tensor(s); k[i,:len(s)]=1
        h=m.model(x.to(dev),attention_mask=k.to(dev)).last_hidden_state.float().cpu().numpy()
        for i,r in enumerate(L):
            p=len(r['ctx']); H.append(h[i,p-1:p-1+len(r['sal'])]); y+=r['sal']; meta+=[(b+i,r['doc'],j) for j in range(len(r['sal']))]
H=np.concatenate(H).astype('f4'); meta=np.array(meta); y=np.array(y); print('estados',H.shape,time.time()-t0,flush=True)
W=m.model.embed_tokens.weight.detach().float().cpu(); del m
S=W.abs().amax(1).clamp_min(1e-9)/127; Wi=torch.round(W/S[:,None]).to(torch.int8)
hs=np.abs(H).max(1)/127; Hi=np.round(H/hs[:,None]).astype('i1'); Hq=(Hi*hs[:,None]).astype('f4')
d=meta[:,1]; X=torch.from_numpy(Hq[d>=8]); w,U=torch.linalg.eigh((X.T@X).double()); U=U.flip(1)[:,:64].float(); print('energia en 64 dir.',float(w.flip(0)[:64].sum()/w.sum()))
Wq=(Wi.float()*S[:,None]).to(dev); Ud=U.to(dev); A=Wq@Ud; R=Wq-A@Ud.T
al=0.5*R.pow(2).mean(1).sqrt()+1e-12
for _ in range(6):
    c=(torch.round((R/al[:,None]+3)/2)).clamp(0,3); z=2*c-3; al=(R*z).sum(1)/(z*z).sum(1)
E=R-al[:,None]*z; r=E.norm(dim=1); print('error/resto',float((r/R.norm(dim=1).clamp_min(1e-9)).mean()),'resto/fila',float((R.norm(dim=1)/Wq.norm(dim=1).clamp_min(1e-9)).mean()))
c=c.to(torch.uint8).cpu().numpy().reshape(len(W),14,4,16); Q=(c[:,:,0]|c[:,:,1]<<2|c[:,:,2]<<4|c[:,:,3]<<6).reshape(len(W),224)
A=A.cpu().numpy(); cs=np.abs(A).max(0)/127; Ai=np.round(A/cs).astype('i1')
np.savez(O+'/d.npz',S=S.numpy(),Wi=Wi.numpy(),hs=hs,Hi=Hi,meta=meta,y=y,U=U.numpy(),Q=Q,al=al.cpu().numpy(),r=r.cpu().numpy(),Ai=Ai,cs=cs.astype('f4'),H=H)
print('fin',time.time()-t0)
