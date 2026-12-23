import csv,subprocess
modes=['count','moment6','balanced','reduced','deep','turbo']
data={r['mode']:float(r['cpu'])*1e6/6413 for r in csv.DictReader(open('summary.csv')) if r['threads']=='1'}
open('calibration.txt','w').write(' '.join(str(data[m]) for m in modes)+'\n')
d={r["mode"]:r for r in csv.DictReader(open("summary.csv")) if r["threads"]=="1"}
with open("prior.txt","w") as w:
 for m in modes:
    print(6413,*[int(float(d[m][i])) for i in ("calls","weighted","signed","participations")],data[m],file=w)
print('query,weighted,signed,participation,latency,cpu_price_us,verify,f,calls,checks,errors,wall,cpu,cost,count,moment6,balanced,reduced,deep,turbo')
for q in [.01,1,10,100,10000]:
 for w,s,v,f in [(0,0,0,0),(2*q,q,.002*q,0),(0,0,0,2)]:
    print(subprocess.check_output(['./auto',*map(str,[q,w,s,v,0,1,q,f])],text=True).strip())
