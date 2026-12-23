# Only for the locally fitted artifact, never load third-party pickle files.
import pickle,json
models,h=pickle.load(open('local.pkl','rb'))
def convert(m):
 def tree(t):
    return [[int(v['feature_idx']),float(v['num_threshold']),int(v['left']),int(v['right']),float(v['value']),int(v['is_leaf'])] for v in t.nodes]
 return dict(base=m._baseline_prediction.item(),trees=[tree(p[0]) for p in m._predictors])
json.dump(dict(h=h.tolist(),models=list(map(convert,models))),open('mix.json','w'))
