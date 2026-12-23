from tables10 import *
from contextlib import redirect_stdout
import io
def table(fn):
 o=io.StringIO()
 with redirect_stdout(o):fn()
 return o.getvalue().strip()
def inter():
 v=r['extra']['diagnostic']
 j,k,l=v['interaction_nats']
 sign='El intervalo incluye el cero.' if k<=0<=l else 'Conviene repetir el contraste en documentos independientes.'
 return 'La interacción en NLL fue de '+f(j,5)+' nats por predicción, con intervalo descriptivo de '+f(k,5)+' a '+f(l,5)+'. '+sign
def render():
 v=json.load(open('beta.json'))
 diag=r['main']['diagnostic']
 u=r['checks']['past']
 c=r['blocks']['acc_test']
 text=Path('plantilla.md').read_text()
 for key,fn in [('A',rate_table),('B',ext_table),('C',contrasts),('D',proof),('E',layers)]:
  text=text.replace('!'+key+'!',table(fn))
 values={'int':inter(),'beta':f(v['beta'],7),'nosub':f(diag['excluding96']['patch']),'nosubref':f(diag['excluding96']['matched']),'nowin':f(diag['excluding4windows']['patch']),'nowinref':f(diag['excluding4windows']['matched']),'matchedlimit':f(a['matched']['ppl']*1.02,4),'officiallimit':f(a['nominal']['ppl']*1.02,4),'xmatchedlimit':f(b['matched']['ppl']*1.02,4),'pastdiff':f(u['max_loss_diff'],9),'pastppl':f(u['ppl'],5),'beta_size':i(size('patch')+4),'beta_rate':f((size('patch')+4)*8/m['params'],7),'savings':f(100*(1-(size('patch')+4)/size('matched'))),'head':f(a['head']['ppl']),'body':f(a['body']['ppl']),'tone':f(v['main']['ppl']),'ttwo':f(v['extra']['ppl']),'tnom':p(v['main']['nominal'][0]),'tonegap':p(v['main']['matched'][0]),'ttwogap':p(v['extra']['matched'][0]),'t1ic':ci(v['main']['matched']),'t2ic':ci(v['extra']['matched']),'beta1':p(v['main']['patch'][0]),'beta2':p(v['extra']['patch'][0]),'w2':f(b['patch']['ppl']),'t1acc':f(100*a['patch']['accuracy']),'t2acc':f(100*b['patch']['accuracy']),'patchic':ci(a['patch']['vs_matched']['pct_ci']),'patchic2':ci(b['patch']['vs_matched']['pct_ci']),'pp2':p(b['patch']['vs_matched']['pct_ci'][0]),'e2':p(b['acc']['vs_none']['pct_ci'][0]),'pp2none':p(b['patch']['vs_none']['pct_ci'][0]),'n2':f(b['matched']['ppl']),'d1':p(a['patch']['vs_direct']['pct_ci'][0]),'d2':p(b['patch']['vs_direct']['pct_ci'][0]),'kone':f(a['patch']['kl'],4),'kref':f(a['matched']['kl'],4),'b2main':p(v['main']['acc'][0]),'b2extra':p(v['extra']['acc'][0])}
 for k,val in values.items():text=text.replace('['+'['+k+']'+']',val)
 assert '[[' not in text
 Path('WeightLab_10_Orbitas.md').write_text(text)
if __name__=='__main__':render()
