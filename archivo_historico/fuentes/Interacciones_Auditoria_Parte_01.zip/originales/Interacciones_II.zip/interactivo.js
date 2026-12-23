"use strict";
const $=s=>document.getElementById(s);
const n=(x,d=2)=>Number(x).toLocaleString('es-ES',{minimumFractionDigits:d,maximumFractionDigits:d});
const pct=(x,d=2)=>n(x,d)+' %';
const sign=(x)=>x>0?'+'+pct(x):x<0?'−'+pct(-x):'0 %';
const etiqueta={original:'BF16',referencia:'Original',cuatro:'4 bits',individual:'Individual',conjunta:'Conjunta',regularizada:'80/20',peso:'Por peso',azar:'Al azar'};
let mask=7;
for(let i=0;i<6;i++){
 const btn=document.createElement('button');btn.textContent=i+1;btn.setAttribute('aria-label','Interruptor '+(i+1));btn.onclick=()=>{mask^=(1<<i);render()};$('interruptores').appendChild(btn);
}
document.querySelectorAll('button[data-mask]').forEach(btn=>btn.onclick=()=>{mask=+btn.dataset.mask;render()});
function render(){
 let count=0;
 Array.from($('interruptores').children).forEach((btn,i)=>{const a=(mask>>i)&1;count+=a;btn.setAttribute('aria-pressed',String(!!a))});
 $('contar').textContent=count+' de 6';
 const score=datos.trios.map((set,key)=>{
   const suff=key?'b':'a';let k=0;
   $('t'+suff).innerHTML=set.map(t=>{const ok=Array.from(t).every(i=>(mask>>(Number(i)-1))&1);k+=Number(ok);return '<span class="tri'+(ok?' on':'')+'">'+Array.from(t).join(' · ')+'</span>'}).join('');
   $('r'+suff).textContent=pct(k*25,0);
   $('n'+suff).textContent=k+' de 4 tríos completos';
   return k;
 });
 $('guide').textContent=count>=4?'Al ocultar dos interruptores o menos, ambas máquinas siempre dan la misma puntuación.':count<3?'Con menos de tres interruptores no puedes completar ningún producto.':score[0]!==score[1]?'Solo la máquina '+(score[0]?'A':'B')+' conserva un trío. Prueba ahora a cambiar un interruptor.':'Estos tres interruptores no forman un trío completo en ninguna de las dos máquinas.';
}
function curve(){$('pval').textContent=pct(+$('p').value,0);$('curva').textContent='p³ = '+pct(100*(+$('p').value/100)**3)}
function gcd(a,b){return b?gcd(b,a%b):a}
function bound(){
 let t=+$('t').value,a=Math.floor((t-1)**2/4),b=t+a,d=gcd(a,b),v=a/b;
 $('tval').textContent=t+' de '+2*t;$('puntos').textContent=n(100*v);$('frac').textContent=a?(a/d)+'/'+(b/d):'0';
 $('certeza').style.width=(100-100*v)+'%';$('duda').style.width=(100*v)+'%';
 $('caso').textContent=a?'En el caso extremo una selección retiene un '+pct(100*v)+' de la señal en A y cero en B. La zona amarilla indica la diferencia máxima.':'La puntuación ya se ha medido al observar cada borrado de una o dos piezas. No queda incertidumbre.';
}
function validate(){
 const match=r=>r.n===+$('texto').value&&r.cuerpo===$('cuerpo').value;
 const co=datos.valid.contrastes.filter(match).filter(r=>r.base==='individual');
 const one=co.find(r=>r.nuevo==='conjunta'),second=co.find(r=>r.nuevo==='regularizada');
 const tiles=datos.valid.ventanas.filter(match);
 for(const [id,x] of [['deltaErr',one.delta_rmse],['deltaPpl',one.delta_ppl]]){
    $(id).textContent=sign(x);$(id).classList.toggle('warm',x>0);
 }
 $('tiras').innerHTML=tiles.map((v,i)=>'<span class="'+(v.delta_ppl>0?'loss':'')+'" title="Fragmento '+(i+1)+', '+sign(v.delta_ppl)+'">'+(v.delta_ppl>0?'+':'−')+(i+1)+'</span>').join('');
 $('infoV').textContent='La perplejidad baja en '+one.gana+' de '+tiles.length+' fragmentos. El intervalo del 95 % va de '+sign(one.bajo)+' a '+sign(one.alto)+'. La variante 80/20 cambia la perplejidad un '+sign(second.delta_ppl)+' frente a la individual.';
 $('validart').innerHTML=datos.valid.medias.filter(match).map(r=>'<tr'+(r.regla==='conjunta'?' class="best"':'')+'><td>'+etiqueta[r.regla]+'</td><td>'+n(r.rmse,3)+'</td><td>'+n(r.ppl)+'</td></tr>').join('');
}
function digits(){
 const m=+$('mDigitos').value;
 $('tdig').innerHTML=datos.dig.medias.filter(r=>r.n===m).map(r=>'<tr'+(r.regla==='conjunta'?' class="best"':'')+'><td>'+etiqueta[r.regla]+'</td><td>'+pct(r.acierto)+'</td><td>'+n(r.ecm,3)+'</td></tr>').join('');
 const v=datos.dig.contrastes.find(r=>r.n===m&&r.nuevo==='conjunta'&&r.base==='individual');
 $('textoDig').textContent='Frente a la regla individual, el error cuadrático cambia un '+sign(v.delta_ecm)+' y los aciertos aumentan '+n(v.pp)+' puntos de media. La elección conjunta acierta más en '+v.mejor+' de ocho redes, menos en '+v.peor+' y empata en '+(8-v.mejor-v.peor)+'.';
}
function depth(j){
 Array.from($('depth').children).forEach(b=>b.setAttribute('aria-pressed',String(+b.dataset.j===j)));
 const x=datos.q[j],a=datos.cotas[j],z=datos.limites[j];
 $('qm').innerHTML=[['Al azar',x.azar],['Piezas individuales',x.individual],['Con 36 pruebas',a.logrado],['Óptimo exhaustivo',x.optima]].map(([k,v])=>'<div class="meter"><span>'+k+'</span><div><i style="width:'+Math.min(100,v*100)+'%"></i></div><output>'+pct(100*v)+'</output></div>').join('');
 $('qdesc').textContent='La selección por parejas se queda a '+n(Math.max(0,100*(x.optima-a.logrado)))+' puntos del máximo en promedio. Al imponer las 36 pruebas por separado, la anchura media del intervalo compatible con la selección es de '+n(Math.max(0,z.ancho_36*100))+' puntos.';
}
for(const j of [0,2,4,8,12]){
 const btn=document.createElement('button');btn.innerHTML=j+'<small>capas</small>';btn.dataset.j=j;btn.onclick=()=>depth(j);$('depth').appendChild(btn);
}
datos.series.forEach((s,i)=>$('serie').appendChild(new Option('Cuarteto '+(i+1)+' · mínimo '+n(s.val,3),i)));
function series(){$('nombres').textContent=datos.series[+$('serie').value].nombres.split(' | ').join(' · ')}
$('serie').onchange=series;$('p').oninput=curve;$('t').oninput=bound;$('mDigitos').onchange=digits;
$('texto').onchange=$('cuerpo').onchange=validate;
render();curve();bound();validate();digits();depth(4);series();
