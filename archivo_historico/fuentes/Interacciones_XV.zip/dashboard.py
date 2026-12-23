import pandas as pd
a=pd.read_csv("economia.csv")
html="""<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Interacciones XV</title><style>
body{font:16px/1.5 system-ui;color:#173734;background:#eff4f1;max-width:1060px;margin:3% auto;padding:15px}section{background:white;padding:22px;border-radius:12px;margin:16px 0;overflow:auto}h1{font-size:36px;line-height:1.13}small{color:#386a62}table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}td,th{padding:9px;text-align:right;border-bottom:1px solid #ddd}td:first-child,th:first-child{text-align:left}input{width:100px;padding:8px}label{display:inline-block;margin:8px}b{color:#007060}output{display:block;font-size:23px;margin-top:12px;font-weight:bold}tr.ok{background:#e3f7ef}</style>
<small>INTERACCIONES XV · PRUEBA RETROSPECTIVA</small><h1>¿Dónde compensa reducir consultas?</h1>
<section>114.765.116 filas de prueba · 418.848 eventos · 6 omisiones. Las filas verdes superaron el 70 % sin omisiones observadas. Selección posterior a la prueba, sin garantía futura. Usa las casillas para simular una implantación.
<table><thead><tr><th>Ámbito</th><th>Prueba</th><th>Eventos</th><th>Consultas</th><th>Omisiones</th><th>Reducción</th></tr></thead><tbody id="datos"></tbody></table>
<button onclick="choose(true)">Solo los cuatro favorables</button> <button onclick="choose(false)">Todos</button></section>
<section><h2>Escenario económico</h2>Valores ilustrativos para el volumen seleccionado, sin extrapolación anual.<br>
<label>€ por 1.000 consultas<br><input id="p" type=number min=0 step=any value="1"></label>
<label>€ por 1.000 decisiones<br><input id="c" type=number min=0 step=any value=".05"></label>
<label>Julios por consulta<br><input id="j" type=number min=0 step=any value="1"></label>
<label>Julios por decisión<br><input id="e" type=number min=0 step=any value=".05"></label>
<label>Costes fijos (€)<br><input id="f" type=number min=0 value="0"></label>
<output id="out"></output><p>El signo negativo indica sobrecoste o consumo adicional. Incluye en el coste por decisión el acceso a señales auxiliares. No se midió consumo físico. Los errores carecen de precio en este cálculo.</p></section>
<section><h2>Comparación</h2>La mediana pondera los sectores por igual. El ahorro total pondera las filas. Las referencias se entrenaron con una sola señal por sector.<table><thead><tr><th>Método</th><th>Ahorro total %</th><th>Mediana %</th><th>Omitidos</th><th>Éxitos / 11</th></tr></thead><tbody id="rank"></tbody></table></section>
<script>
const data=DATA,ranking=RANK,fmt=n=>n.toLocaleString('es-ES',{maximumFractionDigits:3}),ok=r=>r.ahorro_pct>70&&!r.omitidos;
const el=id=>document.getElementById(id);
data.forEach((r,i)=>el('datos').insertAdjacentHTML('beforeend','<tr class="'+(ok(r)?'ok':'')+'"><td><input style="width:auto" type=checkbox checked id="s'+i+'">'+r.sector+'</td>'+[r.prueba,r.eventos,r.consultas,r.omitidos,r.ahorro_pct].map(x=>'<td>'+fmt(x)+'</td>').join('')+'%</tr>'));
ranking.forEach(r=>el('rank').insertAdjacentHTML('beforeend','<tr><td>'+r.modelo+'</td>'+[r.ahorro,r.mediana,r.FN,r.exitos].map(x=>'<td>'+fmt(x)+'</td>').join('')+'</tr>'));
function choose(v){data.forEach((r,i)=>el('s'+i).checked=!v||ok(r));calc()}
function calc(){let n=0,s=0,m=0;data.forEach((r,i)=>{if(el('s'+i).checked){n+=r.prueba;s+=r.prueba-r.consultas;m+=r.omitidos}});let [p,c,j,e,f]=['p','c','j','e','f'].map(k=>Number(el(k).value));el('out').textContent=fmt((s*p-n*c)/1000-f)+' € netos · '+fmt((s*j-n*e)/3600000)+' kWh evitados · '+fmt(n?100*s/n:0)+' % menos consultas · '+m+' omisiones'}
document.oninput=calc;calc()</script></html>"""
open('Interacciones_XV.html','w').write(html.replace("DATA",a.to_json(orient='records')).replace("RANK",pd.read_csv("ranking.csv").to_json(orient='records')).replace("+'</td>').join('')+'%</tr>","+'</td>').join('')+'</tr>").replace('Reducción</th>','Reducción %</th>'))
