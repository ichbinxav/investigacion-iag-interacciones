import json,gzip,os
from pathlib import Path
A=Path(__file__).resolve().parent;D=json.loads((A/'ahorro_exacto.json').read_text());F=D['full']['tokens']
I=Path('/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/outputs/Benchmarks/Mac_Qwen/resumen.json')
S=json.loads(I.read_text())['policies'];si=[];pil=[]
print('politica | ahorro piloto 8 | ahorro exacto 3205 | sin plantilla de chat (29 tokens) | supera 60')
for m,d in sorted(D.items(),key=lambda x:x[1]['tokens']):
    if m=='full':continue
    p=100*S[m]['pilot']['input_saving'];x=100*(1-d['tokens']/F);ok=5*d['tokens']<2*F
    si+= [m] if ok else [];pil+=[m] if p>60 else []
    print(f"{m} | {p:.2f} | {x:.3f} | {100*(1-(d['tokens']-29*3205)/(F-29*3205)):.3f} | {'si' if ok else 'NO'}")
print('superan 60 % con 8 preguntas:',len(pil),'; con las 3.205:',len(si),si,'; recuentos comprobados',sum(d['comprobadas'] for d in D.values()),'coinciden',sum(d['coinciden'] for d in D.values()))
print('plantilla por pregunta en full:',(F-3713627)/3205,' en B:',(D['B']['tokens']-1477466)/3205)
