from init import *
for k in ['gpt_neox.final_layer_norm.weight','gpt_neox.final_layer_norm.bias']:
    a=m.weight(k);print(k,np.percentile(abs(a),[0,1,25,50,75,99,100]),np.count_nonzero(a==0))
print('repeated cols',len(np.unique(W.T,axis=0)))
