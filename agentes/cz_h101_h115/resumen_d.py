import json,sys,random,math,collections
S,sal=sys.argv[1:3];L=lambda b,c:sum((json.load(open(f'{S}/{b}_{x}.json')) for x in c),[])
def W(k,n):
    z=1.96;p=k/n;d=1+z*z/n;c=p+z*z/2/n;h=z*math.sqrt(p*(1-p)/n+z*z/4/n/n);return [round(100*(c-h)/d,1),round(100*(c+h)/d,1)]
out={}
for b in('D1','D2'):
    R=L(b,(0,30));out[b]={}
    for m in('orig','rs','rs+'):
        a=[r for r in R if r['modo']==m];k=sum(r['cert'] for r in a)
        out[b][m]=dict(mundos=len(a),cert=k,ic95=W(k,len(a)),por_n={n:sum(r['cert'] for r in a if r['n']==n) for n in(1,2,3)},aciertos=sum(r['ok'] for r in a),de=50*len(a),sin_cert_50de50=sum(r['ok']==50 and not r['cert'] for r in a),est=dict(collections.Counter(r['est'] for r in a)),preguntas=round(sum(r['q'] for r in a)/len(a),1),pasos=round(sum(r['pasos'] for r in a)/len(a)))
    o={r['i']:r for r in R if r['modo']=='orig'}
    for m in('rs','rs+'):
        d=[r['q']/o[r['i']]['q']-1 for r in R if r['modo']==m];g=random.Random(3);v=sorted(sum(g.choices(d,k=len(d)))/len(d) for _ in range(2000))
        out[b][m]['cambio_preguntas']=[round(100*x,1) for x in(sum(d)/len(d),v[50],v[1949])]
        out[b][m]['gana_pierde_cert']=[sum(r['cert'] and not o[r['i']]['cert'] for r in R if r['modo']==m),sum(o[r['i']]['cert'] and not r['cert'] for r in R if r['modo']==m)]
R=L('D3',(0,));out['D3']=dict(mundos=len(R),est=dict(collections.Counter(r['est'] for r in R)),aciertos=sum(r['ok'] for r in R),de=50*len(R),entregados_con_algun_fallo=sum(r['est']!='abstain' and r['ok']<50 for r in R),peor=min(r['ok'] for r in R),hist=R[0]['hist'],con_ctrl=sum(r['n_ctrl']>0 for r in R))
R=L('D5',(0,));out['D5']={n:{k:sum(r[k] for r in R if r['n']==n) for k in('vacio','ultimo','ultima_carga','sin_ctrl')} for n in range(4)}
json.dump(out,open(sal,'w'),indent=1);print(json.dumps(out))
