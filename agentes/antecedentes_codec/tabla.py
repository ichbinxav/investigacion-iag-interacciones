import json,pathlib,math,collections;A=pathlib.Path(__file__).resolve().parent;D=collections.OrderedDict()
for l in open(A/'matrices.jsonl'):d=json.loads(l);D[d['b'],d['mat'],d.get('filas',256),d['brazo']]=d
S=[]
for n in(256,128,64):
 for b in(3,4):
  R=[]
  for q in dict.fromkeys(k[3] for k in D):
   v={m:D[b,m,n,q]['En']/D[b,m,n,'comps']['En'] for m in('q12','up6','o0') if(b,m,n,q) in D and(b,m,n,'comps') in D}
   if v:R.append((math.exp(sum(map(math.log,v.values()))/len(v)),q,v))
  print(f'--- {b} bits, {n} filas: error a igual tamano / comps (media geometrica; q12, up6, o0)')
  for g,q,v in R:print(f'{q:18s} {g:.3f} ({len(v)})  '+' '.join(f'{m} {x:.3f}' for m,x in v.items()));S.append(dict(b=b,filas=n,brazo=q,razon=g,por_matriz=v))
json.dump(S,open(A/'tabla.json','w'),indent=1)
