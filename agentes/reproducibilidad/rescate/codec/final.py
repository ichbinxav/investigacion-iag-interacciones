import json, numpy as np, wl, weights as W
def rel(a,b): return float(np.linalg.norm(np.asarray(a,'f8')-np.asarray(b,'f8'))/np.linalg.norm(np.asarray(b,'f8')))
rows=[]
for label,key,X in W.load_matrices():
    n=(X.size//512)*512
    x=np.ascontiguousarray(X.ravel()[:n],'f4'); x64=x.astype('f8')
    for b in (2,3,4):
        y,o=wl.encode_trellis(x,b,refine=3); ys,os_=wl.encode_scalar(x,b,refine=3)
        ra,_=wl.q_rtn_absmax(x64,b,refine=0); rb,_=wl.q_rtn_ls(x64,b)
        rc,_=wl.q_kquant_mismos_bytes_fiel(x64,b)
        rd,_=wl.q_independent(x64,b,wl.uniform_table(b-1),rotate=False,refine=3)
        n256=(n//256)*256
        rk,_=wl.q_kquant_llamacpp_fiel(x64[:n256],b)
        r={'matriz':label,'b':b,'bpw':b+0.125,'n':n,
           'codec_trellis':rel(y,x64),'codec_escalar':rel(ys,x64),
           'a_absmax_fp16':rel(ra,x64),'b_escalar_MC':rel(rb,x64),
           'b2_escalar_MC_init_RMS':rel(rd,x64),
           'c_kquant_mismos_bytes':rel(rc,x64),
           'llamacpp_QK_K_fiel':rel(rk,x64[:n256]),'llamacpp_bpw':b+0.5}
        rows.append(r); print(json.dumps(r),flush=True)
json.dump(rows,open('final_out.json','w'),indent=1)
