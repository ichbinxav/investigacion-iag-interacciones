import csv,statistics
for file in ['answers','restricted']:
 a=list(csv.DictReader(open(file+'.csv')))
 ids={x['id'] for x in a if sum(y['id']==x['id'] for y in a)==4}
 print(file,len(a),len(ids))
 for name in ['all','key4','key1','random']:
    g=[x for x in a if x['method']==name and x['id'] in ids]
    print(name,sum(int(x['correct']) for x in g),sum(int(x['input']) for x in g),round(statistics.mean(float(x['model_ms']) for x in g),2),sum(int(x.get('verified',0)) for x in g))
c=list(csv.DictReader(open('counts.csv')))
for field in ('scan_tokens','min_tokens'):
 print(field,1-sum(int(x[field]) for x in c)/sum(int(x['full_tokens']) for x in c))
