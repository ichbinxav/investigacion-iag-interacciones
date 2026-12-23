"""Sensibilidad del suelo al redondeo float16 de las H guardadas y a los autovalores pequenos."""
src=open('espectro.py').read().split("nom={")[0].replace("espectro.jsonl","ruidoH.jsonl");exec(src)
D3={'L0.q_proj':(.00184,.00028,11.8039),'L12.v_proj':(.02304,.00546,1.0021),'L23.o_proj':(.00868,.0021,2.0871),'L23.up_proj':(.02004,.0051,1.5711)}
for k,(p2,p3,ka) in D3.items():
    Hr=H(k,'res');l=np.linalg.eigvalsh(Hr);m=l.mean();r=dict(matriz=k,min_rel=l[0]/m,negativos=int((l<0).sum()))
    for nom,q in(('tal cual',np.maximum(l,l.max()*1e-13)),('suelo |min|',np.maximum(l,abs(l[0]))),('suma |min|',np.maximum(l,0)+abs(l[0])),('suma 1%',np.maximum(l,0)+.01*m)):r[nom]=[2-agua(q/m,p2*ka),3-agua(q/m,p3*ka)]
    Hf=H(k,'fit');w,U=np.linalg.eigh(Hf);r['dif_logdet_fit_res_bits']=float(.5*np.log2(np.maximum(w,.01*w.mean())).mean()-.5*np.log2(np.maximum(l,.01*m)).mean())
    r={a:([round(float(x),3) for x in c] if isinstance(c,list) else c if isinstance(c,(str,int)) else round(float(c),5)) for a,c in r.items()};print(r,flush=True);F.write(json.dumps(r)+'\n');F.flush()
