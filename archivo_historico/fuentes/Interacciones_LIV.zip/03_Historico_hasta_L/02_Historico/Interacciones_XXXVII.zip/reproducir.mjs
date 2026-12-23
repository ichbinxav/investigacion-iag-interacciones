import fs from 'node:fs'
const datos=Array.from({length:39},(_,i)=>JSON.parse(fs.readFileSync('data/'+String(i).padStart(4,'0')+'.json','utf8'))).flat()
const prueba=(rows)=>{
const results=[],bad={};let good=0,keys=new Set,variations=0;
for(let row of rows){
let x=JSON.parse(row.c),t=JSON.parse(row.d),n=x.length,key=row.c+row.d;
let fail=keys.has(key)?'duplicate':n!==t.length||n<2?'size':t.some((v,i)=>!Number.isFinite(v)||!Number.isFinite(x[i])||i&&v<t[i-1])?'time':Math.max(...x)-Math.min(...x)<1?'range':null
keys.add(key);if(fail){bad[fail]=(bad[fail]||0)+1;continue}
good++
let area=(i,j)=>(x[i]+x[j])*(t[j]-t[i])/7200000;
let a=x.map((_,j)=>j?area(j-1,j):0),q=a.reduce((s,v)=>s+v,0)
if(!(q>0))throw Error('q')
if(Math.max(...x.slice(2,-2))-Math.min(...x.slice(2,-2))>=1)variations++
let add=(mode,m,v,bytes=16*m)=>results.push({mode,n,m,q,bytes,err:100*Math.abs(q-v)/q})
for(let k of [5,6,8,10]){
let v=0,m=1
for(let i=0;i<n-1;i+=k){v+=area(i,Math.min(n-1,i+k));m++}add('paso'+k,m,v)
}
for(let k of [8,10,12]){
let v=0,m=1,step=1;
for(let i=0;i<n-1;){let j=Math.min(n-1,i+step);v+=area(i,j);m++;step=Math.abs(x[j]-x[i])>Math.max(1,Math.abs(x[j])*.02)?1:k;i=j}add('adapt'+k,m,v)
}
for(let k of [8,10,12,16]){
let m=0,v=0,w=0,extra=0
for(let i=1;i<n;i+=k){
let b=a.slice(i,i+k).reduce((s,z)=>s+z,0);v+=b;w+=Math.round(b*1e4)/1e4;m++;
let z=x.slice(i-1,i+k);if(Math.max(...z)-Math.min(...z)>10)extra+=z.length-1
}
add('sum'+k,m,v);add('round'+k,m,w);add('event'+k,m+extra,w,16*(m+extra)+16)
}
}
let out={good,bad,variations}
for(let mode of new Set(results.map(r=>r.mode))){
let rr=results.filter(r=>r.mode==mode),sum=k=>rr.reduce((s,r)=>s+r[k],0),errors=rr.map(r=>r.err).sort((a,b)=>a-b),p=f=>errors[Math.ceil(f*rr.length)-1]
out[mode]=[sum('n'),sum('m'),100*(1-sum('m')/sum('n')),sum('err')/rr.length,p(.5),p(.95),p(1),rr.filter(r=>r.err<.1).length,rr.filter(r=>r.err<.1&&r.m<=.2*r.n).length,100*(1-sum('bytes')/(16*sum('n')))].map(v=>+v.toPrecision(6))
}return out}
const codec=(rows,k)=>{
let bytes=0,base=0,ok=0,worst=0,E=0,B=0
for(let r of rows){
let t=JSON.parse(r.d).map(v=>v/1000),x=JSON.parse(r.c).map(v=>Math.round(v*10)),n=x.length,q=0,b=[],e=[],last=-1,z=12,u=[],v=[]
function two(a,z){if(z<0||z>=65536||z%1)throw Error('range');a.push(z>>8,z&255)}
for(let j=1;j<n;j++){
let dt=t[j]-t[j-1],d=x[j]-x[j-1];z+=2+(dt>=128)+(d>=64||d< -64)
q+=(x[j]+x[j-1])*dt/72000
if(j%k===0||j===n-1){
let y=x.slice(j-1-((j-1)%k),j+1),c=Math.round(q*10000);if(c<0||c>=2**24)throw Error('q')
two(b,t[j]-t[0]);b.push(c>>16,c>>8&255,c&255);two(b,Math.min(...y)+32768);two(b,Math.max(...y)+32768);B++}
if(Math.abs(d)>100){
if(j!==last+1){two(e,t[j-1]-t[0]);two(e,x[j-1]+32768)}
let more=j+1<n&&Math.abs(x[j+1]-x[j])>100
e.push((more?128:0)+Math.min(127,dt));if(dt>=127)two(e,dt)
two(e,x[j]+32768);u.push([t[j-1],x[j-1],t[j],x[j]]);last=j;E++
}}
let i=0,read=()=>e[i++]*256+e[i++];while(i<e.length){let a=read()+t[0],h=read()-32768,f;do{f=e[i++];let dt=(f&127)===127?read():f&127,g=read()-32768;v.push([a,h,a+dt,g]);a+=dt;h=g}while(f>=128)}
if(JSON.stringify(u)!==JSON.stringify(v))throw Error('event')
let l=b.length,Q=(b[l-7]*65536+b[l-6]*256+b[l-5])/10000;worst=Math.max(worst,100*Math.abs(q-Q)/q)
let size=12+b.length+e.length;bytes+=size;base+=z;ok+=size<=z*.2
}return {bytes,base,ok,worst,E,B,save:100*(1-bytes/base)}}
for(const [nombre,filas] of Object.entries({total:datos,estricto:datos.filter(r=>{let t=JSON.parse(r.d);return t.every((v,i)=>!i||v>t[i-1])}),septiembre_en_adelante:datos.filter(r=>r.time>='2025-09-01')})){
console.log(JSON.stringify({nombre,metricas:prueba(filas),formatos:[40,60,80].map(k=>codec(filas,k))}))
}
