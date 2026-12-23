"""Inspect agreement of the independent exported reader with the unadjusted run."""
import json,numpy as np
from pathlib import Path
def run():
 a=np.load('cv12.npz');i=a['names'].tolist().index('unadjusted')
 b=np.load('replay12.npz');ix=b['indices']
 assert np.array_equal(ix,np.r_[0:128,1024:1152])
 assert np.array_equal(a['labels'][ix],b['labels'])
 res=json.load(open('replay12.json'));q=json.load(open('cv12.json'));m=json.load(open('bytes12.json'))
 assert res['bytes']==q['unadjusted']==sum(x[0] for x in q['manifest'].values())+sum(x[0] for x in m['common'].values())
 assert res['files']==len(q['manifest'])+len(m['common'])==267
 assert res['same_top1']==int(np.sum(a['pred'][i,ix]==b['pred']))
 assert res['max_nll_error']==float(np.max(abs(a['loss'][i,ix]-b['loss'])))
 print(res)
 a=np.load('scores12.npz');i=a['names'].tolist().index('F')
 b=np.load('replayF12.npz');assert np.array_equal(ix,b['indices'])
 assert np.array_equal(a['labels'][ix],b['labels'])
 res=json.load(open('replayF12.json'));q=json.load(open('manifest12.json'))['F']
 assert res['bytes']==sum(x[0] for x in q.values())+sum(x[0] for x in m['common'].values())
 assert res['files']==len(q)+len(m['common'])==267
 assert res['same_top1']==int(np.sum(a['pred'][i,ix]==b['pred']))
 assert res['max_nll_error']==float(np.max(abs(a['loss'][i,ix]-b['loss'])))
 print(res)
if __name__=='__main__':run()
