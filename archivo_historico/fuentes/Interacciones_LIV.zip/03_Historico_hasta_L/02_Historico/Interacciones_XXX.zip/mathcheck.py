import csv
for path in ['exact','extra','extend','stress']:
 rows=list(csv.reader(open(path+'.csv')))
 for row in rows:
  n,w,k,v,g=map(int,row[:5]);d=max(w-k,k-1)
  pred=d*((n+1)//(w+1))+(min(d,max(0,(n-w)%(w+1)-2)) if d<w-1 else 0)
  if v!=g or v!=pred:print('DIFFERENCE',row,pred)
 print(path,len(rows))
