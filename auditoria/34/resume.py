"""Resumen de prueba.jsonl: media geometrica ponderada por pesos; ultimo error de la lista (pond: ensayo; simple: simple)."""
import json,math,collections
L=[json.loads(l) for l in open('prueba.jsonl') if l[0]=='{'];P=dict(q=802816,k=114688,v=114688,o=802816,g=4358144,u=4358144,d=4358144);S=collections.defaultdict(list)
for r in L:
 if r['kb']!=16:S[r['modo'],r['b'],r['kb']].append((P[r['mat']],r['razon'][-1],r['igual_tamano'][-1],r['bits_menos'],f"{r['capa']}.{r['mat']}"))
for k,v in sorted(S.items()):
 w=sum(x[0] for x in v);g=lambda i:math.exp(sum(x[0]*math.log(x[i]) for x in v)/w);print(k,'matrices',len(v),'error %.4f'%g(1),'a igual tamano %.4f'%g(2),'bits menos %.4f'%(sum(x[0]*x[3] for x in v)/w),'peor %.3f %s mejor %.3f %s'%(*max((x[2],x[4]) for x in v),*min((x[2],x[4]) for x in v)))
