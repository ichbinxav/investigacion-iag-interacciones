"use strict";
// H66: two-hop reuse of certified group elements. No models or weights.
// Independently implemented H65-style benchmark and matched-cache controls.
const {performance}=require("perf_hooks");
function rng(seed){return ()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}}
function shuffle(a,r){for(let i=a.length-1;i;i--){let j=Math.floor(r()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a}
function comp(x,g){let z='';for(let j=0;j<x.length;j++)z+=x[g.charCodeAt(j)-48];return z}
function inverseWord(s){let out='';for(let i=s.length-1;i>=0;i--)out+=s[i]^1;return out}
function joinWords(a,b){let i=a.length-1,j=0;while(i>=0&&j<b.length&&(a.charCodeAt(i)^1)===b.charCodeAt(j)){i--;j++}return a.slice(0,i+1)+b.slice(j)}
function joinInverse(a,b){let i=a.length-1,j=b.length-1;while(i>=0&&j>=0&&a[i]===b[j]){i--;j--}return a.slice(0,i+1)+inverseWord(b.slice(0,j+1))}
function inv(x){let z=Array(x.length);for(let i=0;i<x.length;i++)z[x.charCodeAt(i)-48]=String(i);return z.join('')}
function world(n,seed){
 let r=rng(seed),id='0123456789'.slice(0,n),g=[];
 while(g.length<6){let a=shuffle([...id],r).join(''),b=inv(a);if(a!==b&&!g.includes(a))g.push(a,b)}
 let ts=new Set();
 for(let trials=0;ts.size<50;trials++){
  if(trials>1000)throw Error('small group');
  let x=id;for(let k=0;k<30+(trials%2);k++)x=comp(x,g[Math.floor(6*r())]);if(x!==id)ts.add(x)
 }
 return {id,g,ts:[...ts]}
}
class Cache{
 constructor(w,reduced=false){this.w=w;this.reduced=reduced;this.m=new Map;this.keys=[];this.work={compose:0,inverse:0,lookups:0,proof:0};this.add(w.id,'')}
 add(x,p){let v=this.m.get(x);if(v===undefined){this.m.set(x,p);this.keys.push(x)}else if(p.length<v.length)this.m.set(x,p)}
 c(a,b){this.work.compose++;return comp(a,b)}
 i(a){this.work.inverse++;return inv(a)}
 get(x){this.work.lookups++;return this.m.get(x)}
 verify(p,t){let x=this.w.id;for(let j of p){x=comp(x,this.w.g[+j]);this.work.proof++}if(x!==t)throw Error('bad solution');return p}
 payload(){let total=0;for(let [x,p] of this.m)total+=x.length+p.length;return total}
 buildBytes(budget){
  let used=this.w.id.length,front=[this.w.id];outer:while(front.length){
   let next=[];for(let x of front)for(let j=0;j<6;j++){
    let z=this.c(x,this.w.g[j]);if(this.get(z)===undefined){
     let p=this.m.get(x)+j;let bytes=z.length+p.length
     if(used+bytes>budget)break outer;
     this.add(z,p);used+=bytes;next.push(z)
    }
   }front=next
  }
  if(this.payload()>budget)throw Error('byte quota');
 }
 build(d,cap=Infinity){let front=[this.w.id];outer:for(let k=0;k<d;k++){let next=[];for(let x of front)for(let j=0;j<6;j++){let z=this.c(x,this.w.g[j]);if(this.get(z)===undefined){this.add(z,this.m.get(x)+j);next.push(z);if(this.m.size>=cap)break outer}}front=next}}
 bfs(t,learn=false){
  let p=this.get(t),q=[t],rev=new Map([[t,'']])
  for(let head=0;p===undefined;head++){
   let x=q[head];if(x===undefined)throw Error('unreachable');
   for(let j=0;j<6;j++){let z=this.c(x,this.w.g[j^1]);if(rev.has(z))continue;
    let s=j+rev.get(x);rev.set(z,s);q.push(z);
    let known=this.get(z);if(known!==undefined){p=this.reduced?joinWords(known,s):known+s;break}
   }
  }
  this.verify(p,t)
  if(learn){
   this.add(t,p)
   for(let [z,s] of rev){
    let u=this.reduced?joinInverse(p,s):p+inverseWord(s);this.add(z,u)
   }
  }
  return p;
 }
 // Compose two already-known transformations x,y and check x*y==target.
 // Sampling cached prefixes changes search distribution versus local BFS.
 twoprobe(t,limit,seed,kind){
  let direct=this.get(t);if(direct!==undefined)return {p:this.verify(direct,t),hit:'direct',probes:0}
  let r=rng(seed),N=this.keys.length;
  for(let k=0;k<limit;k++){
   let x;
   if(kind==='short')x=this.keys[k%N];
   else x=this.keys[Math.floor(r()*N)];
   let y=this.c(this.i(x),t),q=this.get(y)
   if(q!==undefined){
    // explicit local certificate composed from cached endpoints and independent path replay.
    if(this.c(x,y)!==t)throw Error('endpoint certificate error')
    const p=this.reduced?joinWords(this.m.get(x),q):this.m.get(x)+q;return {p:this.verify(p,t),hit:'pair',probes:k+1}
   }
  }
  return {p:this.bfs(t),hit:'fallback',probes:limit}
 }
 quotient(t,limit){
  let p=this.get(t);if(p!==undefined)return {p:this.verify(p,t),hit:'direct',probes:0}
  const kmax=Math.min(limit,this.keys.length)
  for(let k=1;k<kmax;k++){
   let u=this.keys[k],x=this.c(t,u),r=this.get(x)
   if(r!==undefined){
    const upath=this.m.get(u),invpath=inverseWord(upath)
    // x=t*u, so x*u^-1=t by associativity. Full independent path replay.
    return {p:this.verify(this.reduced?joinInverse(r,upath):r+invpath,t),hit:'pair',probes:k}
   }
  }
  return {p:this.bfs(t),hit:'fallback',probes:kmax-1}
 }
 snapshot(){return {m:new Map(this.m),keys:this.keys.slice(),work:{...this.work}}}
 resetWork(){this.work={compose:0,inverse:0,lookups:0,proof:0}}
}
function prepare(w,n,type,quota){
 let a=new Cache(w,type!=='learned');
 if(type==='learned'||type==='learned_reduced'){a.build(n===7?3:4);for(let j=0;j<39;j++)a.bfs(w.ts[j],true)}
 else if(type==='equal'){a.build(12,quota);if(a.m.size!==quota)throw Error('quota');for(let j=0;j<39;j++)a.bfs(w.ts[j])}
 else if(type==='equal_bytes'){a.buildBytes(quota);for(let j=0;j<39;j++)a.bfs(w.ts[j])}
 return a
}
function copycache(w,a){let b=new Cache(w,a.reduced);b.m=a.m;b.keys=a.keys;b.resetWork();return b}
function cost(w){return w.compose+w.inverse+w.proof}
function runTail(w,a,method,seed){
 let b=copycache(w,a),out=[],start=performance.now();
 for(let j=39;j<50;j++){
  const t=w.ts[j];let v=(method==='bfs')?{p:b.bfs(t),hit:'bfs',probes:0}:(method.startsWith('scan:')?b.quotient(t,+method.split(':')[1]):b.twoprobe(t,+method.split(':')[1],seed+7919*j,method.split(':')[0]))
  out.push({hit:v.hit,length:v.p.length,probes:v.probes})
 }
 return {ms:performance.now()-start,work:{...b.work},operations:cost(b.work),length:out.reduce((s,v)=>s+v.length,0),pairHits:out.filter(v=>v.hit==='pair').length,directHits:out.filter(v=>v.hit==='direct').length,solutions:out.length}
}
function median(a){return a.sort((x,y)=>x-y)[Math.floor(a.length/2)]}
function trial(n,seed,methods,reps){
 let w=world(n,seed),t0=performance.now(),l=prepare(w,n,'learned'),learnms=performance.now()-t0;t0=performance.now();let eq=prepare(w,n,'equal',l.m.size),eqms=performance.now()-t0;
 t0=performance.now();let eb=prepare(w,n,'equal_bytes',l.payload()),ebms=performance.now()-t0;
 t0=performance.now();let lr=prepare(w,n,'learned_reduced'),lrms=performance.now()-t0;
 if(lr.m.size!==l.m.size)throw Error('state set mismatch')
 t0=performance.now();let rb=prepare(w,n,'equal_bytes',lr.payload()),rbms=performance.now()-t0;
 let variants=[];for(let [type,a,prep] of [['learned',l,learnms],['learned_reduced',lr,lrms],['equal',eq,eqms],['equal_bytes',eb,ebms],['equal_reduced_bytes',rb,rbms]])for(let method of methods)variants.push({type,a,prep,method});
 // Warm JIT once for every variant. Repeated random ordering. Cache copies outside measured tail.
 for(let v of variants)runTail(w,v.a,v.method,seed)
 let rr=rng(seed+33),runs=variants.map(()=>[]);
 for(let r=0;r<reps;r++)for(let idx of shuffle(variants.map((_,i)=>i),rr)){
  let v=variants[idx];runs[idx].push(runTail(w,v.a,v.method,seed))
 }
 return variants.map((v,i)=>{let a=runs[i][0];return {n,seed,type:v.type,method:v.method,entries:v.a.m.size,payload_bytes:v.a.payload(),prep_ms:v.prep,prep_ops:cost(v.a.work),tail_ms:median(runs[i].map(x=>x.ms)),...a,ms:undefined}})
}
if(require.main===module){
const mode=process.argv[2]||'pilot',nseeds=+(process.argv[3]||8),offset=+(process.argv[4]||120000),reps=+(process.argv[5]||5);
let methods=mode==='pilot'?['bfs','scan:64','scan:256','scan:1024']:['bfs',...process.argv.slice(6)];
let out=[];for(let n of (process.env.N_ONLY?[+process.env.N_ONLY]:[7,8,9]))for(let i=0;i<nseeds;i++){let seed=offset+101*i;out.push(...trial(n,seed,methods,reps));console.error(mode,n,i);if(global.gc)global.gc()}
console.log(JSON.stringify({version:process.version,mode,nseeds,offset,reps,methods,out}));

}
module.exports={rng,shuffle,comp,inv,world,Cache,prepare,runTail,joinWords,joinInverse,inverseWord};
