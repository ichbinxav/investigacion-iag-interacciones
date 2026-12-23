from optical_lib import *
rng=np.random.default_rng(50)
with open('cal.csv','w') as f:
 w=csv.writer(f);w.writerow(['m','ch','bg','fl','bound','maximum','false_alarm','amp','support','detect','correct_position','certifiable'])
 for m in [40,42,56]:
    ids=np.loadtxt('joint%d.txt'%m,dtype=int);A=H[ids]
    for ch in [0,1]:
        def noise(key):
            x=np.stack([data[key][i][ids,ch] for i in range(1,11)])
            return x[:5].mean(0)-x[5:].mean(0)
        e=max(abs(noise(key)).max() for key in train)
        print(m,ch,e,dist(ids))
        for key in test:
            v=noise(key)
            for k in [1,2,3]:
                for a in [.5,1.5,2.01,4]:
                    support=rng.choice(256,k,replace=False);amps=rng.choice([-1,1],k)*a*e
                    signal=A[:,support]@amps
                    corrupted=signal+v
                    corrupted[np.argsort(abs(corrupted))[-4:]]=0
                    detect=sum(abs(corrupted)>e)>4
                    pos=''
                    if k==1:
                        # distance decoding for one change with unknown sign
                        score=(A*np.sign(corrupted)[:,None]<0).sum(0)
                        rev=(A*np.sign(corrupted)[:,None]>0).sum(0)
                        cand=np.flatnonzero(np.minimum(score,rev)<=4)
                        pos=int(detect and len(cand)==1 and cand[0]==support[0])
                    cert=abs(v).max()<=e and a>2
                    if cert:assert detect and (k!=1 or pos)
                    w.writerow([m,ch,*key,e,abs(v).max(),int(sum(abs(v)>e)>4),a,k,int(detect),pos,int(cert)])
