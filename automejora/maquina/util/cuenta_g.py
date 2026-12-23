"resume salidas de guarda_ok: calidad de lo guardado y coste por tramos"
import sys,re,math
for f in sys.argv[1:]:
    N=[];U=[];C=[]
    for l in open(f):
        m=re.match(r'(\d+) op(\d) n(\d) (\w+) ([\d.]+) (\d+) ',l)
        if not m: continue
        op=m[2]; C.append(int(m[6])); a,b=l.split("nuevas")[1].split("usadas")
        for z,k in re.findall(r"'([\d.]+)=op(\w+)'",a): N.append(float(z)>=.85 and k==op)
        for z,k in re.findall(r"'([\d.]+)=op(\w+)'",b): U.append(float(z)>=.85 and k==op)
    g=lambda x: math.exp(sum(map(math.log,x))/len(x)) if x else 0
    print(f"{f.split('/')[-1]:14s} mundos {len(C)}; piezas nuevas buenas {sum(N)}/{len(N)}; usos buenos {sum(U)}/{len(U)}; coste por tramos de 10:",[round(g(C[i:i+10])) for i in range(0,len(C),10)])
