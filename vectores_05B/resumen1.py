import json,sys,numpy as np
r=[json.loads(l) for l in open(sys.argv[1] if len(sys.argv)>1 else 'out/fase1.jsonl')]; ms=['L0.q_proj','L0.gate_proj','L12.v_proj','L12.down_proj','L23.o_proj','L23.up_proj']
for b in (2,3):
    T={}
    for x in r:
        if x['b']==b:T.setdefault(x['metodo'],{})[x['matriz']]=x
    ref=T.get('codec actual + diag',{});print('\nb',b,'error ponderado reservado; ratio frente a codec+diag; media geometrica');print(' '*50,*[m[:12].rjust(13) for m in ms])
    for k,v in T.items():
        q=[v[m]['pond_res']/ref[m]['pond_res'] for m in ms if m in v and m in ref];print(k[:50].ljust(50),*[(f"{v[m]['pond_res']:.5f}{'' if v[m]['bytes']<=v[m]['limite_codec_diag'] else '*'}" if m in v else '-').rjust(13) for m in ms],f'  {np.exp(np.mean(np.log(q))):.3f} (n={len(q)}, max {max(q):.2f})' if q else '')
