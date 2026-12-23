import json,pathlib,numpy as np
A=pathlib.Path(__file__).resolve().parent; T=json.load(open(A/'textos.json')); g=np.random.default_rng(7); L=lambda k:np.load(A/(k.replace('/','/sellado/')+'.npy')); O={}
for p in('examen','noticias'):
    X=[np.array([i for i,t in enumerate(T) if t['parte']==p and t['idioma']==l]) for l in('en','es','zh')]; R=[x[g.integers(0,len(x),(20000,len(x)))] for x in X]; print('##',p)
    f=lambda a,b:(np.mean([(L(a)-L(b))[x].mean() for x in X]),np.mean([(L(a)-L(b))[r].mean(1) for r in R],0),[(L(a)-L(b))[x].mean() for x in X])
    pc=lambda v:round(100*float(np.expm1(v)),2)
    for a,b in(('tres/rot4','tres/gptqf4'),('tres/uni4','tres/gptqf4'),('tres/comps4','tres/gptqf4'),('tres/comps4','tres/rot4'),('tres/compn4','tres/rot4'),('tres/rot4','tres/uni4'),('tres/comps3','tres/rot3'),('tres/rot3','tres/gptqf4'),('wiki/rot4','wiki/gptqf4'),('wiki/comps4','wiki/rot4'),('tres/rot4','wiki/orig'),('tres/uni4','wiki/orig'),('tres/rot3','wiki/orig'),('wiki/rot4','wiki/orig')):
        m,s,l=f(a,b); q=[pc(z) for z in np.percentile(s,[2.5,97.5])]; O[f'{p} {a} / {b}']=[pc(m),*q]; print('%-12s / %-12s %+.2f [%+.2f, %+.2f]'%(a,b,pc(m),*q),dict(zip(('en','es','zh'),map(pc,l))))
    for c,k in(('tres','rot4'),('tres','uni4'),('wiki','rot4')):
        a,b=f(f'{c}/{k}',f'{c}/gptqf4'),f(f'{c}/comps4',f'{c}/gptqf4'); q=np.percentile(a[1]/b[1],[2.5,97.5]); O[f'{p} parte {c}/{k}']=[a[0]/b[0],*map(float,q)]; print('PARTE %s/%s de la ventaja de comps4: %.0f %% [%.0f, %.0f]'%(c,k,100*a[0]/b[0],*(100*q)))
json.dump(O,open(A/'analisis_r.json','w'),indent=1)
