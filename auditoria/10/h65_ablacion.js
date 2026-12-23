"use strict"
// H65: que parte del ahorro viene de guardar las ramas y cual de guardar solo la solucion. Uso: node X metodos.js h66_scan_validated.js n caps semilla N [mt]
const [,,met,wv,n0,caps,s0,N0,otro]=process.argv
process.argv=[process.argv[0],met,wv]
const {Base,forward,backward}=require(met),{world,comp,inv}=require(wv)
const n=+n0,N=+N0,[cf,ct]=caps.split(',').map(Number)
// generador distinto (xorshift128) por si el sencillo del autor favorece a alguien
function xs(seed){let a=seed^0x9E3779B9,b=0x243F6A88,c=0xB7E15162,d=0xDEADBEEF^seed;const f=()=>{let t=d,s=a;d=c;c=b;b=s;t^=t<<11;t^=t>>>8;a=t^s^(s>>>19);return (a>>>0)/4294967296};for(let i=0;i<30;i++)f();return f}
function world2(n,seed){const r=xs(seed),id='0123456789'.slice(0,n),g=[]
 while(g.length<6){const p=[...id];for(let i=n-1;i;i--){const j=Math.floor(r()*(i+1));[p[i],p[j]]=[p[j],p[i]]}const a=p.join(''),b=inv(a);if(a!==b&&!g.includes(a))g.push(a,b)}
 const ts=new Set();for(let q=0;ts.size<50;q++){if(q>1000)return null;let x=id;for(let k=0;k<30+q%2;k++)x=comp(x,g[Math.floor(6*r())]);if(x!==id)ts.add(x)}return {id,g,ts:[...ts]}}
function run(w,cap,modo){const o=new Base(w);while(o.map.size<cap&&forward(o,true,cap));let cut=0,len=0
 w.ts.forEach((t,i)=>{if(i===39)cut=o.ops;const antes=modo==='camino'&&i<39&&!o.map.has(t)
  if(!antes){len+=backward(o,t,true,modo==='ramas'&&i<39);return}
  // resolver y guardar solo los estados del camino solucion (su coste ya esta en los pasos de ejecutarla)
  let hit;const put=o.replay;o.replay=function(p,z){let x=w.id,u='';for(const j of p){x=comp(x,w.g[+j]);o.ops++;u+=j;const v=o.map.get(x);if(v===undefined||v.length>u.length)o.map.set(x,u)}if(x!==z)throw Error('mala')}
  len+=backward(o,t,true,false);o.replay=put})
 return [o.ops,o.ops-cut,len,o.map.size]}
const M={fijo:[cf,'nada'],camino_cf:[cf,'camino'],camino_ct:[ct,'camino'],ramas:[ct,'ramas'],fijo_ct:[ct,'nada']},R={},T={}
for(let i=0,k=0;k<N;i++){const w=otro?world2(n,+s0+101*i):world(n,+s0+101*i);if(!w)continue;k++;for(const m in M)(R[m]||(R[m]=[])).push(run(w,...M[m]))}
const sum=(a,j,ix)=>ix.reduce((s,i)=>s+a[i][j],0),all=[...Array(N).keys()],rr=xs(5)
const ci=(x,y,j)=>{const v=[];for(let q=0;q<3000;q++){const ix=all.map(()=>Math.floor(rr()*N));v.push(100*(1-sum(x,j,ix)/sum(y,j,ix)))}v.sort((a,b)=>a-b);return (100*(1-sum(x,j,all)/sum(y,j,all))).toFixed(1)+' ['+v[75].toFixed(1)+', '+v[2924].toFixed(1)+']'}
for(const m in M)console.log(n,otro||'autor',m,M[m][0],'total',(sum(R[m],0,all)/N).toFixed(0),'final',(sum(R[m],1,all)/N).toFixed(0),'pasos',(sum(R[m],2,all)/N).toFixed(0),'entradas',(sum(R[m],3,all)/N).toFixed(0),m==='fijo'?'':'| ahorro total frente a fijo '+ci(R[m],R.fijo,0)+' | final '+ci(R[m],R.fijo,1))
