"""LII Glasgow. Clinical or financial decisions are outside the scope of this replay."""
from glasgow import *
from time import perf_counter as clock
def replay(archive):
    X,ref=load(archive)
    train=sorted(X)[::4];test=sorted(set(X)-set(train));I=np.arange(256)
    base={k:rmse(recon(X[k],I),ref) for k in X}
    rows=[];sens=[];designs=[]
    designs_to_try=[('LI25',train),('low1',[train[0]]),('low2',train[:2])]
    designs_to_try.extend((f'LI{1+i:02}',[train[i],train[i+12]]) for i in range(12))
    for label,cal in designs_to_try:
        start=clock()
        ii,b=masks([X[k] for k in cal],64,52)
        d=int((56-max(abs(H[ii,1:].sum(0))))/2)
        assert d>=9 # unconstrained power already feasible
        design_s=clock()-start
        designs.append([label,repr([tuple(map(float,k)) for k in cal]),d,design_s,' '.join(map(str,ii)),' '.join(map(str,b))])
        # Only LI uses the external reference in calibration.
        cut=max([ratio(X[k][:,ii]) for k in cal if (rmse(recon(X[k][:,ii],ii),ref)>base[k]).any()]+[-1])
        for k in test+(train[2:] if label in ['low1','low2'] else []):
            z=X[k][:,ii]
            start=clock();R=ratio(z);band=(.1<R<.5)
            partial_us=1e6*(clock()-start)
            # Distinct audit readings. The additional observations are charged only on accepted branches.
            # When completing acquisition all earlier observations are reused.
            aud={};audit_us={}
            for m in [16,32,64]:
                start=clock();aud[m]=audit(X[k][:,b[:m]]);audit_us[m]=1e6*(clock()-start)
            policies={'LI':(R>cut,0),'always':(True,0),'band':(band,0),
                     'audit32':(min(aud[32])>2,32)}
            for m in aud:policies['band'+str(m)]=(band and min(aud[m])>2,m)
            # Only score after locking choices
            alt=rmse(recon(z,ii),ref);fail=(alt>base[k]).any()
            for name,(stop,m) in policies.items():
                reads=(56+m)*20 if stop else 5120
                rows.append([label,len(cal),'main' if k in test else 'extra',*k,name,R,cut,*(aud[m] if m else [np.nan,np.nan]),int(stop),int(stop and fail),reads,*base[k],*alt,*(alt if stop else base[k]),partial_us,audit_us.get(m,0.)])
            if label=='low2' and k in test and band:
                remainder=np.setdiff1d(np.arange(1,256),ii)
                for seed in range(100):
                    jj=np.random.default_rng(seed).permutation(remainder)[:32]
                    s=audit(X[k][:,jj])
                    sens.append([seed,*k,*s,int(min(s)>2),int(min(s)>2 and fail)])
    q=pd.DataFrame(rows,columns='design n split bg fl method R LI_cut audit0 audit1 stop failure exposures full0 full1 partial0 partial1 output0 output1 ratio_us audit_us'.split())
    q.to_csv('results.csv',index=False)
    pd.DataFrame(designs,columns='design calibration distance cpu_s coefficients audit'.split()).to_csv('masks.csv',index=False)
    pd.DataFrame(sens,columns='seed bg fl score0 score1 stop failure'.split()).to_csv('seeds.csv',index=False)
    g=q.groupby(['design','n','split','method'])
    t=g.agg(conditions=('stop','size'),stops=('stop','sum'),failures=('failure','sum'),exposures=('exposures','sum'),full0=('full0','mean'),full1=('full1','mean'),output0=('output0','mean'),output1=('output1','mean'),ratio_us=('ratio_us','median'),audit_us=('audit_us','median')).reset_index()
    t['net_s']=(t.conditions-t.n)*5120-t.exposures
    t['net_pct']=100*t.net_s/(t.conditions*5120)
    t.to_csv('summary.csv',index=False)
    print(t.query("design=='low2'").to_string(index=False))
    h=t[t.design.str.match(r'LI0[1-9]|LI1[012]')].groupby('method')[['stops','failures']].sum()
    print(h);assert tuple(h.loc['LI'])==(429,227)
if __name__=='__main__':replay(sys.argv[1])
