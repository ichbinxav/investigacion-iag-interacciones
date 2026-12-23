import io, json, zipfile, pathlib, numpy as np
def npz(z,p):return np.load(io.BytesIO(z.read(p)))
def grams(r):return {tuple(r[i:i+8]) for i in range(len(r)-7)}
def run(folder):
 folder=pathlib.Path(folder)
 z=zipfile.ZipFile(folder/'WeightLab_19.zip')
 a=npz(z,'scores19.npz'); L=a['loss']; seq=a['seq']; F=a['factor']; aw=npz(z,'awloss.npz')['loss']; ref=npz(z,'reference15.npz')
 assert np.array_equal(seq[11:17],ref['ids'][-6:])
 seen=set().union(*(grams(r) for r in seq[:17])); ok=[]
 for i,row in enumerate(seq[17:]):
  g=grams(row)
  if not seen.intersection(g):ok.append(i);seen.update(g)
 names=['BF16','TC4','fixed','adaptive','paths','distill','shared','cancel']
 ix=L[:,:,:48].mean(2).argmin(1); cal=L[np.arange(8),ix]
 win=3+cal[3:,:48].mean(1).argmin()
 ia=aw[:,:48].mean(1).argmin()
 def windows(v):return v[192:].reshape(24,24)[ok].mean(1)
 def ppl(v):return float(np.exp(np.mean(v)))
 def delta(v,b):return float(100*np.expm1(np.mean(v)-np.mean(b)))
 gptq=ppl(ref['loss'][0]); test=windows(cal[win]); base=windows(cal[1])
 rng=np.random.default_rng(20261222); idx=rng.integers(len(ok),size=(50000,len(ok)))
 dif=test-base
 out={'variant':names[win],'temperature_factor':float(F[ix[win]]),'clean_windows':len(ok),'clean_tokens':len(ok)*24,
 'old_ppl':ppl(cal[win,48:192]),'old_reference_gptq_ppl':gptq,'old_pct':100*(ppl(cal[win,48:192])/gptq-1),
 'clean_ppl':ppl(test),'clean_reference_tc4_ppl':ppl(base),'clean_pct':delta(test,base),
 'paired_window_bootstrap_95_pct':(100*np.expm1(np.quantile(dif[idx].mean(1),[.025,.975]))).tolist(),
 'clean_awq_ppl':ppl(windows(aw[ia])),'pct_vs_awq':delta(test,windows(aw[ia])),
 'raw_pct_vs_tc4':delta(windows(L[win,4]),windows(L[1,4])),
 'variant_clean_ppl':{n:ppl(windows(cal[j])) for j,n in enumerate(names)},
 'fraction_of_windows_within_2pct':float(np.mean(dif<=np.log(1.02))),
 'target_additional_nats_reduction':float(np.mean(dif)-np.log(1.02))}
 # Diagnostic upper bounds: selecting retrospectively a SINGLE variant and temperature,
 # versus training on 48 development tokens (no claims of external validation).
 candidates=L[2:].reshape(-1,768)
 retrospective=min(ppl(windows(x)) for x in candidates)
 out['retrospective_best_single_clean_ppl']=retrospective
 out['retrospective_best_single_clean_pct_vs_tc4']=100*(retrospective/ppl(base)-1)
 # 2 folds on original development windows. Choose one on each and measure fixed heldout clean scores.
 out['dev_selection_instability']=[]
 for i in range(2):
  j=int(candidates[:,i*24:(i+1)*24].mean(1).argmin())
  out['dev_selection_instability'].append({'window':i,'variant':names[2+j//len(F)],'factor':float(F[j%len(F)]),'clean_ppl':ppl(windows(candidates[j]))})
 zz=zipfile.ZipFile(folder/'WeightLab_13.zip')
 t=npz(zz,'study13/test.npz'); sw=npz(zz,'study13/sweep.npz')
 out['WL13_full_model_base_ppl']=ppl(t['loss'][list(t['names']).index('base')])
 out['WL13_head_only_768_ppl']=json.loads(zz.read('study13/sweep.json'))['teacher768']['ppl']
 out['WL13_reference_ppl']=json.loads(zz.read('results.json'))['GPTQ']['ppl']
 return out
if __name__=='__main__':
 import sys
 print(json.dumps(run(sys.argv[1]),indent=2))
