import json,hashlib,numpy as np
A="/Users/xavimartinezcontero/Library/Application Support/Claude/scratch-workspaces/ad246413-3b45-4d2e-a0b7-d16754450972/affbb7eb-a80a-41d0-b800-56ee458664fb/scratch-2026-12-22-bc9e4d/compensacion_05B/textos_nuevos/"
for l in open(A+'SELLADOS.sha256'):
    h,f=l.split();assert hashlib.sha256(open(A+f,'rb').read()).hexdigest()==h
print('hashes ok')
T=json.load(open(A+'textos.json'));I=np.array([x['idioma'] for x in T]);P=np.array([x['parte'] for x in T])
L=lambda b:np.load(A+b.replace('/','/sellado/')+'.npy')
rng=np.random.default_rng(123)
def boot(d,p,n=10000):
    ms=[];bs=[]
    for l in('en','es','zh'):
        v=d[(P==p)&(I==l)];ms.append(v.mean());bs.append(v[rng.integers(0,len(v),(n,len(v)))].mean(1))
    b=np.mean(bs,0);return np.mean(ms),np.percentile(b,[2.5,97.5]),ms,b
pc=lambda x:100*np.expm1(np.asarray(x))
for p in('examen','noticias'):
    print('##',p)
    for a,b in(('wiki/comps4','wiki/gptqf4'),('tres/comps4','tres/gptqf4'),('wiki/comps3','wiki/gptqf4'),('tres/comps3','tres/gptqf4'),('wiki/comps4','wiki/compn4'),('tres/comps4','tres/compn4'),('wiki/comps3','wiki/compn3'),('tres/comps3','tres/compn3'),('tres/comps3','wiki/comps3'),('tres/comps4','wiki/comps4'),('tres/gptqf4','wiki/gptqf4'),('tres/gptqf4','wiki/comps4'),('tres/gptqf4','wiki/compn4'),('tres/comps3','tres/comps4'),('tres/gptqf4','wiki/codec4')):
        d=L(a)-L(b);m,ci,ms,_=boot(d,p);print(f'{a}/{b} {pc(m):+.2f} [{pc(ci[0]):+.2f},{pc(ci[1]):+.2f}]',[f'{pc(x):+.2f}' for x in ms])
    o=L('wiki/orig')
    print('dano log vs orig; fraccion')
    for c in('wiki','tres'):
        D={b:np.mean([(L(f'{c}/{b}')-o)[(P==p)&(I==l)].mean() for l in('en','es','zh')]) for b in('gptq4','gptqf4','compn4','comps4','compn3','comps3')}
        print(c,{k:round(v,4) for k,v in D.items()},'comps4/gptqf4 dano %.3f compn4/gptqf4 %.3f comps4/compn4 %.3f comps3/compn3 %.3f'%(D['comps4']/D['gptqf4'],D['compn4']/D['gptqf4'],D['comps4']/D['compn4'],D['comps3']/D['compn3']))
    # calibracion frente a estados
    for b,n in((3,'3'),(4,'4')):
        cal=(L(f'tres/compn{b}')-L(f'wiki/compn{b}')+L(f'tres/comps{b}')-L(f'wiki/comps{b}'))/2;est=(L(f'wiki/comps{b}')-L(f'wiki/compn{b}')+L(f'tres/comps{b}')-L(f'tres/compn{b}'))/2
        m,ci,ms,_=boot(cal-est,p);print(b,'bits: calibracion - estados (log x100)',round(100*m,2),np.round(100*ci,2),'por idioma',np.round(100*np.array(ms),2))
        inter=(L(f'tres/comps{b}')-L(f'tres/compn{b}'))-(L(f'wiki/comps{b}')-L(f'wiki/compn{b}'));m,ci,ms,_=boot(inter,p);print('   interaccion',round(100*m,2),np.round(100*ci,2))
    m,ci,ms,_=boot((L('tres/comps4')-L('tres/gptqf4'))-(L('wiki/comps4')-L('wiki/gptqf4')),p);print('ventaja comps4-gptqf4: tres menos wiki',round(100*m,2),np.round(100*ci,2))
for c in('wiki','tres'):
    for b in(['orig','gptq_of','awq_of'] if c=='wiki' else [])+['gptq4','gptqf4','compn4','comps4','compn3','comps3']:
        j=json.load(open(A+f'{c}/{b}.json'));e=np.array(j['nll_ensayo']);print(c,b,'bytes',j['bytes_internos'],'ensayo PPL %.3f'%np.exp(e.mean()),'n',len(e))
