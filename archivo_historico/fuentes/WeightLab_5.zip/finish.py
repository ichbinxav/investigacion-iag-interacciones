from pathlib import Path
import json
s=Path('WeightLab_5.md').read_text()
a=[];b=[]
for t,name in zip(['fp','safe','a3','b3','v4c','b25','repair'],['Original FP16','E8 protegido','A3','B3','C de WeightLab 4','B25','B25 reparado']):
 x=json.load(open(t+'_new.json'));d,lo,hi,r,c,p,n,e,_=json.load(open('stats5.json'))[t]
 a.append(f"| {name} | {x['bytes']:,} | {x['bpw']:.5f} | {x['ppl']:.2f} | {d:+.2f} % | [{lo:.2f}, {hi:.2f}] | {100*x['acc']:.2f} % | {x['kl']:.4f} |")
 b.append(f"| {name} | {x['rare_ppl']:.2f} | {r:+.2f} % | {c:+.2f} % | {n:.0f} | {e:+.2f} % |")
print(*a,*b,sep='\n')
Path('WeightLab_5.md').write_text(s.replace('TABLE','\n'.join(a)).replace('RARE','\n'.join(b)).replace('21 medianas muestrales de tiempos por método resumidas mediante su mediana','21 muestras por método de tres ejecuciones cada una'))
