import sys; sys.path.insert(0,"/private/tmp/claude-501/s/042050857586/scratchpad/politicas")
import common, json, os, math
RES='/private/tmp/claude-501/s/042050857586/scratchpad/politicas/resultados'
N=int(sys.argv[1])
rows=common.load(); by={s['id']:s for s in rows}
subset=[s['id'] for s in common.choose(rows,N)]
full=common.read_lines(os.path.join(common.CAMP,'full.jsonl'))
RECU={'bm25_docs','A_bm25','A_tfidf','A_rrf','B_bm25','B_tfidf','B_rrf'}
def cov(s,m):
    titles=s['titles']; plan=set(map(tuple,s['plans'][m])); need=hit=0
    for ti,si in zip(s['support']['title'],s['support']['sent_id']):
        js=[j for j,x in enumerate(titles) if x==ti and 0<=si<len(s['sentences'][j])]
        if not js: continue
        need+=1; hit+=any((j,si) in plan for j in js)
    return hit,need
meths=[m for m in common.METHODS if m!='full' and len(common.read_lines(os.path.join(RES,m+'.jsonl')) if os.path.exists(os.path.join(RES,m+'.jsonl')) else {})>=N]
tabs={'todas':{},'seleccion':{},'recuperacion':{}}
for t in tabs: tabs[t]={'cov_ok_acierto':0,'cov_ok_fallo':0,'cov_falta_acierto':0,'cov_falta_fallo':0,
                        'perd_cov_ok':0,'perd_cov_falta':0,'base_ok':0}
for m in meths:
    rec=common.read_lines(os.path.join(RES,m+'.jsonl'))
    fam='recuperacion' if m in RECU else 'seleccion'
    for k in subset:
        s=by[k]; h,nd=cov(s,m)
        if nd==0: continue
        ok=(h==nd)
        acierto=common.contains(rec[k]['answer'],s['gold'])
        for t in ('todas',fam):
            tabs[t]['cov_'+('ok' if ok else 'falta')+'_'+('acierto' if acierto else 'fallo')]+=1
            if common.contains(full[k]['answer'],s['gold']):
                tabs[t]['base_ok']+=1
                if not acierto: tabs[t]['perd_'+('cov_ok' if ok else 'cov_falta')]+=1
print('Cruce cobertura de evidencia x acierto (contención), agregado sobre',len(meths),'políticas x',N,'preguntas\n')
for t,d in tabs.items():
    a,b,c,e=d['cov_ok_acierto'],d['cov_ok_fallo'],d['cov_falta_acierto'],d['cov_falta_fallo']
    ncov=a+b; nno=c+e
    print(f"[{t}]  pares={a+b+c+e}")
    print(f"  evidencia completa: {ncov} pares, acierto {a} ({a/max(1,ncov)*100:.1f}%)")
    print(f"  evidencia incompleta: {nno} pares, acierto {c} ({c/max(1,nno)*100:.1f}%)")
    if ncov and nno:
        orr=(a*e)/max(1e-9,(b*c)); print(f"  razón de momios (odds ratio) = {orr:.2f}")
    print(f"  pérdidas frente a contexto completo: {d['perd_cov_ok']} con evidencia completa, "
          f"{d['perd_cov_falta']} con evidencia incompleta (de {d['base_ok']} pares donde el completo acierta)")
    print()
json.dump(tabs,open(os.path.join(RES,'cruce.json'),'w'),indent=1,ensure_ascii=False)
