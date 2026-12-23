'use strict';
const el=id=>document.getElementById(id);
const fmt=(x,n=2)=>Number(x).toLocaleString('es-ES',{maximumFractionDigits:n,minimumFractionDigits:n});
const names={full:'Bosque completo',serial:'Parada por votos',demand:'Píxel más solicitado',reachable:'Píxel y clases posibles'};
const types=Object.keys(names);
const nodes=data.forest;
for(const tree of nodes){
 for(let j=tree.length-1;j>=0;j--){
  const [f,b,l,r,c]=tree[j];
  tree[j].push(f<0?1<<c:tree[l][5]|tree[r][5]);
 }
}
function analyze(index){
 const {x}=data.examples[index];
 const known=new Set(),track=[];
 while(true){
  let low=Array(10).fill(0),upper=Array(10).fill(0),demand=Array(64).fill(0);
  for(const tree of nodes){
   let j=0;
   while(tree[j][0]>=0&&known.has(tree[j][0])){
    const [f,t,l,r]=tree[j];j=x[f]<=t?l:r;
   }
   const [f,t,l,r,c,mask]=tree[j];
   if((mask&(mask-1))===0)low[31-Math.clz32(mask)]++;
   else demand[f]++;
   for(let c=0;c<10;c++)upper[c]+=(mask>>c)&1;
  }
  let w=low.indexOf(Math.max(...low));
  let rival=Math.max(...upper.filter((v,j)=>j!==w));
  let safe=upper.every((v,j)=>j===w||low[w]>v||(low[w]===v&&w<j));
  let next=demand.indexOf(Math.max(...demand));
  track.push({low,upper,w,rival,safe,known:[...known]});
  if(safe)break;
  if(!demand[next]||known.has(next))throw new Error('Secuencia inválida');
  known.add(next);
 }
 return track;
}
let group=data.examples.map((v,i)=>i),pos=0,scene=[],revealed=false;
function render(){
 let i=group[pos],ex=data.examples[i],s=+el('step').value;
 let {low,upper,w,rival,safe,known}=scene[s];
 el('num').textContent=(pos+1)+' de '+group.length;
 el('read').textContent=s+' de 64';
 el('pixels').replaceChildren();
 for(let j=0;j<64;j++){
  const t=document.createElement('span'),a=known.includes(j);
  if(a||revealed){
   const b=Math.round(ex.x[j]*255/16); t.style.background='rgb('+b+','+b+','+b+')';
   if(!a)t.className='extra';else if(known[s-1]===j)t.className='recent';
   t.title='Píxel '+(j+1)+' · '+ex.x[j]+' de 16';
  }else t.textContent='·';
  el('pixels').append(t);
 }
 el('legend').textContent=revealed?'Verde indica datos fuera del cálculo.':'Los puntos marcan píxeles ocultos.';
 el('reveal').textContent=revealed?'Ocultar los píxeles restantes':'Ver imagen completa';
 el('answer').textContent=safe?'Decisión garantizada · '+w:'Todavía hay varias opciones';
 el('bars').innerHTML=low.map((v,j)=>'<div class="row '+(w===j&&v>0?'leader':'')+'"><span>'+j+'</span><div class="track"><span style="width:'+upper[j]*100/101+'%"></span><span style="width:'+v*100/101+'%"></span></div><div class="r">'+v+' – '+upper[j]+'</div></div>').join('');
 const judge=w===ex.y?'Acierto. La etiqueta real es '+ex.y+'.':'Error del modelo. La etiqueta real es '+ex.y+'.';
 el('status').style.background=safe?(ex.y===w?'#dfefeb':'#f5e8ca'):'#edf1f0';
 el('status').innerHTML=safe?'<b>El '+w+' tiene al menos '+low[w]+' votos.</b> Su rival más fuerte puede lograr '+rival+' como máximo. '+(rival===low[w]?'El desempate favorece al '+w+'. ':'')+judge:
 'Faltan votos por determinar. El siguiente paso consulta el píxel que necesitan más árboles en ese momento. Puedes avanzar o saltar hasta la decisión.';
 el('one').disabled=safe;el('reset').disabled=!s;
}
function choose(j){
 pos=(j+group.length)%group.length;scene=analyze(group[pos]);revealed=false;
 el('step').max=scene.length-1;el('step').value=scene.length-1;render();
}
el('choice').onchange=()=>{
 const rule=el('choice').value;
 group=data.examples.map((v,i)=>i);
 if(rule==='wrong')group=group.filter(i=>data.examples[i].y!==data.examples[i].pred);
 if(rule==='few'||rule==='many')group.sort((i,j)=>(rule==='few'?1:-1)*(data.examples[i].n-data.examples[j].n));
 choose(0);
};
el('prev').onclick=()=>choose(pos-1);el('next').onclick=()=>choose(pos+1);
el('reveal').onclick=()=>{revealed=!revealed;render()};
el('step').oninput=render;
el('reset').onclick=()=>{revealed=false;el('step').value=0;render()};
el('one').onclick=()=>{el('step').value=+el('step').value+1;render()};
el('stop').onclick=()=>{el('step').value=scene.length-1;render()};
function price(){
 const unit=+el('price').value;el('rate').textContent=fmt(unit,1);
 let rates=types.map(b=>[names[b],data.cost[b].median_cpu_us+unit*data.cost[b].mean]).sort((a,b)=>a[1]-b[1]);
 el('fastest').textContent=rates[0][0];
 el('times').textContent=rates.map(([k,a])=>k+' '+fmt(a,1)+' µs').join('  ·  ');
}
function degree(){
 const d=+el('degree').value;el('order').textContent=d;
 let ok=true;for(const [tag,id] of [['cal','cErr'],['test','tErr']]){
  const a=data.curve[tag],v=a.tail[d]/a.observations;
  el(id).textContent=fmt(v*100,3);ok=ok&&v<=.05;
 }
 el('pass').textContent=ok?'Se cumple el límite de 5 puntos en las dos muestras.':'Se supera el límite de 5 puntos en al menos una muestra.';
}
el('costs').innerHTML=types.map(k=>{const r=data.cost[k];return '<tr class="'+(k==='reachable'?'hl':'')+'"><td>'+names[k]+'</td><td>'+fmt(r.mean)+'</td><td>'+fmt(r.resolved)+'</td><td>'+fmt(r.median_cpu_us)+'</td></tr>'}).join('');
el('nets').innerHTML=[['full','Red original',64],['maxcov','Máxima covarianza retenida',41],['var41','Mayor varianza individual',41],['kl41','Ajuste a las predicciones',41],['random99','Selección al azar',41],['mandatory32','Píxeles obligatorios del estudio anterior',32]].map(([k,name,n])=>{const r=data.networks[k];return '<tr class="'+(k==='maxcov'?'hl':'')+'"><td>'+name+'</td><td>'+n+'</td><td>'+fmt(r.correct/3.6)+' %</td><td>'+fmt(r.agree/3.6)+' %</td></tr>'}).join('');
el('price').oninput=price;el('degree').oninput=degree;price();degree();choose(0);
