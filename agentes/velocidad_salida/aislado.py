import os,sys,subprocess,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from comun import *
F=['mix','q5','q6']; S={k:compartida(k) for k in F[1:]}; B={'mix':open(MIX,'rb').read(),**{k:bytes(S[k].buf[:NM[k]]) for k in S}}; f=open(AQUI+'/aislado.jsonl','a')
for rep in range(5):
    for k in F[rep%3:]+F[:rep%3]:
        l=subprocess.run([AQUI+'/mem_metal',k,AQUI+'/nucleo2.metal','40'],input=B[k],capture_output=True,check=True).stdout.decode(); d=json.loads(l); d['proceso']=rep; f.write(json.dumps(d)+'\n'); v=np.array(d['ms']); print(rep,k,'primera',v[0],'mediana',round(float(np.median(v)),2),'min',v.min(),'p90',round(float(np.percentile(v,90)),2),'carga',d['carga'],flush=True)
f.close(); os._exit(0)
