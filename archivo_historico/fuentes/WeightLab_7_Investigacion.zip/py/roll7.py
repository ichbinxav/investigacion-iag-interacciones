from inference7 import *
def rss():
 return int(Path('/proc/self/status').read_text().split('VmRSS:')[1].split()[0])
def roll(kind):
 start()
 ids=np.load('fresh7.npy')
 m=model();t0=time.perf_counter();engine=Engine(m,kind=='dense')
 result=dict(load_sec=time.perf_counter()-t0,ready_rss_KiB=rss(),results=[])
 for j in (5,20,45):
    engine.kv={};seq=[int(ids[j,0])];times=[]
    for i in range(12):
        start_time=time.perf_counter();logits=engine.step(seq[-1])
        seq.append(int(logits.argmax()));times.append(time.perf_counter()-start_time)
    result['results'].append(dict(tokens=seq,times=times,steady_rate=11/sum(times[1:]),ms_median=1000*np.median(times[1:])))
 result.update(rss_KiB=rss(),peak_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
 print(kind,result,flush=True)
 json.dump(result,open('roll_'+kind+'.json','w'))
if __name__=='__main__':
 if sys.argv[1]=='verify':
    a,b=[json.load(open('roll_'+s+'.json')) for s in ['direct','dense']]
    for p,q in zip(a['results'],b['results']):assert p['tokens']==q['tokens']
    for z in (a,b): print(np.median([r['steady_rate'] for r in z['results']]),z['ready_rss_KiB'],z['rss_KiB'],z['peak_KiB'])
 else:roll(sys.argv[1])
