import json,numpy as np
from pathlib import Path
r=json.load(open('results.json'));m=json.load(open('manifest.json'));q=json.load(open('certificate.json'));g=json.load(open('gains.json'))
a,b=r['main']['models'],r['extra']['models']
names={'none':'Sin corrector','acc':'Error acumulado','local':'Error incremental','patch':'Acumulado y salida separada','direct':'Acumulado y salida directa','nominal':'GPTQ oficial','matched':'GPTQ con vocabulario E8','head':'Solo salida E8 con cuerpo GPTQ','body':'Acumulado con salida FP16','early':'Solo primera mitad','late':'Solo segunda mitad'}
def f(x,n=2):return f'{float(x):.{n}f}'.replace('.',',').replace('-', '−')
def p(x):return ('+' if x>0 else '')+f(x)+' %'
def ci(pts):return ' a '.join(map(p,pts[1:]))
def i(x):return f'{x:,}'.replace(',','.')
def size(k):return m['totals']['official_plus_common_json' if k=='nominal' else k]
def rate(k):return 8*size(k)/m['params']
def rate_table():
 print('| Variante | Bytes | Bits/peso | PPL ↓ | Frente a GPTQ oficial | Frente al control con vocabulario E8 | Acierto top 1 |')
 print('|---|---:|---:|---:|---:|---:|---:|')
 for k in ['nominal','matched','none','acc','local','patch','direct']:
  v=a[k]
  print('|', ' | '.join([names[k],i(size(k)),f(rate(k),5),f(v['ppl']),p(v['vs_nominal']['pct_ci'][0]) if k!='nominal' else '—',p(v['vs_matched']['pct_ci'][0]) if k!='matched' else '—',f(100*v['accuracy'])+' %']),'|')
def ext_table():
 print('| Variante | PPL ↓ | Frente al control con vocabulario E8 | Intervalo descriptivo del 95 % | Acierto top 1 |')
 print('|---|---:|---:|---:|---:|')
 for k in ['matched','none','early','late','acc','local','patch','direct']:
  v=b[k];pts=v['vs_matched']['pct_ci']
  print('|',' | '.join([names[k],f(v['ppl']),p(pts[0]) if k!='matched' else '—',ci(pts) if k!='matched' else '—',f(100*v['accuracy'])+' %']),'|')
def contrasts():
 print('| Contraste de PPL | Muestra principal | Intervalo del 95 % | Extensión | Intervalo del 95 % |')
 print('|---|---:|---:|---:|---:|')
 for k,j in [('acc','nominal'),('acc','matched'),('acc','none'),('acc','local'),('patch','acc'),('direct','acc'),('patch','direct')]:
  vals=[' frente a '.join([names[k],names[j]])]
  for u in [a,b]:
   if j not in u:vals.extend(['—','—']);continue
   v=u[k]['vs_'+j]['pct_ci']
   vals.extend([p(v[0]),ci(v)])
  print('|',' | '.join(vals),'|')
def proof():
 print('| Muestra | Control | NLL máx. del control | NLL mín. de mezcla | Degradación mínima certificada |')
 print('|---|---|---:|---:|---:|')
 for subset,c in q.items():
  t=c.get('cone',c)
  for control,up in c['upper_NLL'].items():
   print('|',' | '.join(['Principal' if subset=='main' else 'Extensión',names[control],f(np.ceil(up*1.e6)/1.e6,6),f(np.floor(t['lower_NLL']*1.e6)/1.e6,6),p(np.floor(t['relative_lower'][control]*10000)/100)]),'|')
def layers():
 print('| Variante de prueba | Bloques con producto negativo contra el error heredado | Reducen el error bruto | Reducen el error ponderado | Reducción del error cuadrático final |')
 print('|---|---:|---:|---:|---:|')
 for k in ['acc','local']:
  v=r['blocks'][k+'_test']
  print('|',' | '.join([names[k]]+[str(v[x])+' de 28' for x in ('favorable_inherited','improved','improved_weighted')]+[p(v['final_reduction']*100)]),'|')
if __name__=='__main__':
 for fn in (rate_table,ext_table,contrasts,proof,layers):
  fn();print()
