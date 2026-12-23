from model import *
def ablate(num,mode,ds,part):
 base=Model(num,'g4');opt=Model(num,mode)
 # Run in canonical token order for the reference tables, or reordered for the candidate.
 if part=='body':m,alt=base,opt
 else:m,alt=opt,base
 fn=m.stream
 m.stream=lambda k:fn(k) if 'embed' in k else alt.stream(k)
 ids=np.load(ds+'.npy');r=m.eval(ids)
 r['mode']=mode+'_'+part;r.pop('bytes');r.pop('bpw')
 print(num,mode,ds,part,r['ppl'],flush=True)
 json.dump(r,open(f'{num}_{mode}_{part}_{ds}.json','w'))
if __name__=='__main__':
 for part in ('body','tabs'):ablate(int(sys.argv[1]),'opt','dev',part)
