import csv,json
rows=list(csv.DictReader(open('quality.csv')))
data={}
for m in ('full','mix'):
 a=[r for r in rows if r['method']==m]
 data[m]=[sum(float(r[k]) for r in a)/len(a) for k in ('tokens','out','selector_cpu')]
assert len(a)>0
open('Costes.html','w').write('''<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Interacciones LXII · Economía</title>
<style>body{background:#eff3ef;color:#143636;font:17px/1.5 system-ui;max-width:860px;margin:4vh auto;padding:20px}h1{font-size:clamp(28px,5vw,46px);line-height:1.1}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:18px}label,section{display:block;background:white;padding:16px;border-radius:12px}input{display:block;width:94%;font:inherit;margin-top:8px;padding:4px;border:1px solid #87a7a5}section{margin-top:24px;background:#123937;color:white}strong{font-size:2rem;color:#92e3bd}small{color:#516464}section small{color:white}</style>
<b>INTERACCIONES &nbsp; / &nbsp; LXII</b><h1>¿Compensa reducir el contexto?</h1>
<p>Escenario de API en USD, con promedios del ensayo local de '''+str(len(a))+''' preguntas. Los valores monetarios son supuestos editables. Sustituye también los tokens por los de tu proveedor.</p>
<main id="fields"></main><section id="out" aria-live="polite"></section>
<p><small>La tarifa de entrada se ajusta por la proporción de caché y el descuento indicado. El cálculo añade la CPU del selector, la repetición de una consulta completa en los reintentos, los costes fijos y las pérdidas atribuibles al recorte. No se cobra CPU local por generar en una API. Se asume que el resto de costes permanece igual. La fracción de pérdidas económicas se introduce manualmente. El cambio de respuesta literal no equivale por sí mismo a un perjuicio.</small></p>
<script>
const data='''+json.dumps(data)+''';
const values=[['Consultas por año',100000],['Entrada por millón',2],['Salida por millón',8],['Entrada completa',data.full[0]],['Entrada LXII',data.mix[0]],['Salida completa',data.full[1]],['Salida LXII',data.mix[1]],['CPU selector en segundos',data.mix[2]],['USD por hora de CPU',1],['Caché inicial (%)',0],['Caché LXII (%)',0],['Descuento caché (%)',90],['Reintentos (%)',0],['Pérdidas adicionales (%)',0],['USD por pérdida',1],['Integración y operación anual',0]];
const fields=document.getElementById('fields'),out=document.getElementById('out');
values.forEach(([s,v],i)=>{const a=document.createElement('label');a.append(s);const b=document.createElement('input');b.type='number';b.min=0;b.step='any';if(s.includes('%'))b.max=100;b.value=v;b.required=true;b.oninput=calc;a.append(b);fields.append(a)});
function calc(){let els=[...fields.querySelectorAll('input')];if(els.some(b=>!b.checkValidity())){out.textContent='Comprueba los valores.';return}
let [n,p,o,f,m,u,v,t,h,a,b,d,r,l,e,k]=els.map(x=>+x.value),unit=(i,j,c)=>(p*i*(1-c*d/10000)+o*j)/1e6;
let base=n*unit(f,u,a),cost=n*(unit(m,v,b)+t*h/3600+l*e/100)+base*r/100+k;
const fmt=x=>x.toLocaleString('es-ES',{style:'currency',currency:'USD'});
out.innerHTML='Balance anual hipotético<br><strong>'+fmt(base-cost)+'</strong><br>Coste inicial '+fmt(base)+' · Con LXII '+fmt(cost)+'<br><small>'+(base?((1-cost/base)*100).toFixed(2)+' % de ahorro':'Sin referencia positiva')+'</small>'}
calc()</script></html>''')
