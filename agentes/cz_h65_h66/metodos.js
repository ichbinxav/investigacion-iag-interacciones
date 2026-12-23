"use strict"
// Rivales clasicos en la moneda comun: composiciones + inversiones + pasos de ejecucion.
// Uso: node metodos.js RUTA_h66_scan_validated.js e1cal|e1|e2|e3 ...
const {comp,inv,world,Cache,prepare,rng,shuffle}=require(process.argv[2])
class Base{
 constructor(w){this.w=w;this.ops=0;this.chars=0;this.map=new Map([[w.id,'']]);this.nodes=[[w.id,-1]];this.head=0}
 c(a,b){this.ops++;return comp(a,b)}
 i(a){this.ops++;return inv(a)}
 replay(p,t){let x=this.w.id;for(const j of p){x=comp(x,this.w.g[+j]);this.ops++}if(x!==t)throw Error('mala')}
 put(z,p){this.map.set(z,p);this.chars+=z.length+p.length}
}
// un nodo hacia delante; devuelve los estados nuevos
function forward(o,sr,cap,cb){
 if(o.head>=o.nodes.length)return false
 const [x,m]=o.nodes[o.head++]
 for(let j=0;j<6;j++){
  if(sr&&m>=0&&j===(m^1))continue
  const z=o.c(x,o.w.g[j]);if(o.map.has(z))continue
  o.put(z,o.map.get(x)+j);o.nodes.push([z,j]);if(cb)cb(z);if(o.map.size>=cap)break
 }
 return true
}
function backward(o,t,sr,learn){
 let p=o.map.get(t),q=[t],last=[-1],rev=new Map([[t,'']])
 for(let h=0;p===undefined;h++){
  const x=q[h];if(x===undefined)throw Error('sin ruta')
  for(let j=0;j<6;j++){
   if(sr&&last[h]>=0&&j===(last[h]^1))continue
   const z=o.c(x,o.w.g[j^1]);if(rev.has(z))continue
   const s=j+rev.get(x);rev.set(z,s);q.push(z);last.push(j)
   if(o.map.has(z)){p=o.map.get(z)+s;break}
  }
 }
 o.replay(p,t)
 if(learn){
  if(!o.map.has(t))o.put(t,p)
  for(const [z,s] of rev){let u=p;for(let k=s.length-1;k>=0;k--)u+=s[k]^1
   const v=o.map.get(z);if(v===undefined||v.length>u.length)o.put(z,u)}
 }
 return p.length
}
function indexed(w,cap,sr,learn){
 const o=new Base(w);while(o.map.size<cap&&forward(o,sr,cap));
 return fin(w,o,(t,i)=>backward(o,t,sr,learn&&i<39),()=>o.map.size)
}
function lazy(w,ratio){
 const o=new Base(w);let credit=0
 return fin(w,o,t=>{
  let p=o.map.get(t),q=[t],last=[-1],rev=new Map([[t,'']]),h=0
  while(p===undefined){
   credit+=ratio
   while(credit>=1&&p===undefined){credit--;let hit;forward(o,true,Infinity,z=>{if(hit===undefined&&rev.has(z))hit=z});if(hit!==undefined)p=o.map.get(hit)+rev.get(hit)}
   if(p!==undefined)break
   if(h>=q.length)throw Error('agotado')
   const x=q[h];for(let j=0;j<6;j++){
    if(last[h]>=0&&j===(last[h]^1))continue
    const z=o.c(x,w.g[j^1]);if(rev.has(z))continue
    const s=j+rev.get(x);rev.set(z,s);q.push(z);last.push(j);if(o.map.has(z)){p=o.map.get(z)+s;break}
   }h++
  }
  o.replay(p,t);return p.length
 },()=>o.map.size)
}
const cancel=(a,b)=>{let i=a.length,k=0;while(i&&k<b.length&&(a[i-1]^1)==b[k]){i--;k++}return a.slice(0,i)+b.slice(k)}
const invw=s=>{let r='';for(let i=s.length-1;i>=0;i--)r+=s[i]^1;return r}
function table(o,fan){ // Schreier-Sims por bloques de 2 y resto final de hasta 5, como el modo 72
 const n=o.w.id.length;let gs=o.w.g.map((p,j)=>({p,inv:o.w.g[j^1],w:''+j})),levels=[],off=0
 while(off<n-1&&gs.length){
  const rem=n-off,k=rem<=5?rem-1:Math.min(2,rem-1);let count=1;for(let j=0;j<k;j++)count*=rem-j
  const key=p=>p.slice(off,off+k),nodes=[{p:o.w.id,inv:o.w.id,w:''}],t=new Map([[key(o.w.id),0]]),next=[],of=off
  ext:for(let i=0;i<nodes.length;i++)for(const g of gs){
   const u=nodes[i],y=o.c(g.p,u.p),x=t.get(key(y))
   if(x===undefined){t.set(key(y),nodes.length);const v={p:y,inv:o.c(u.inv,g.inv),w:cancel(g.w,u.w)};nodes.push(v);o.chars+=2*n+v.w.length}
   else if(rem>k+1&&next.length<fan){
    const r=nodes[x],z=o.c(r.inv,y);if(z===o.w.id||next.some(h=>h.p===z))continue
    const v={p:z,inv:o.c(o.c(u.inv,g.inv),r.p),w:cancel(invw(r.w),cancel(g.w,u.w))};next.push(v);o.chars+=2*n+v.w.length
   }
   if(nodes.length===count&&(rem===k+1||next.length>=fan))break ext
  }
  levels.push({key:p=>p.slice(of,of+k),t,nodes});gs=next;off+=k
 }
 return levels
}
function factor(w){
 const o=new Base(w),n=w.id.length,size=l=>l.reduce((s,x)=>s*x.nodes.length,1)
 let goal=1;for(let i=2;i<=n;i++)goal*=i
 const odd=w.g.some(p=>{let z=0;for(let i=0;i<n;i++)for(let j=0;j<i;j++)z+=p[j]>p[i];return z&1});if(!odd)goal/=2
 let L=table(o,16);if(size(L)!==goal){const b=table(o,48);const s=l=>l.reduce((a,x)=>a+x.nodes.length,0);if(s(b)>=s(L))L=b}
 let miss=0,rescue
 const r=fin(w,o,t=>{let x=t,p='';for(const l of L){const i=l.t.get(l.key(x));if(i===undefined){x=null;break}x=o.c(l.nodes[i].inv,x);p+=l.nodes[i].w}
  if(x!==w.id){miss++;if(!rescue){rescue=new Base(w);while(rescue.map.size<512&&forward(rescue,true,512));o.ops+=rescue.ops}
   const a=rescue.ops,len=backward(rescue,t,true,false);o.ops+=rescue.ops-a;return len}
  o.replay(p,t);return p.length},()=>L.reduce((a,x)=>a+x.nodes.length,0))
 r.miss=miss;return r
}
function fin(w,o,solve,size){
 const prep=o.ops;let cut=0,len=0,tl=0
 w.ts.forEach((t,i)=>{if(i===39)cut=o.ops;const l=solve(t,i);len+=l;if(i>=39)tl+=l})
 return {total:o.ops,tail:o.ops-cut,prep,len,tl,entries:size(),chars:o.chars}
}
const F={fijo_sr:(w,a)=>indexed(w,a,true,false),todo_sr:(w,a)=>indexed(w,a,true,true),
 todo:(w,a)=>{const n=w.id.length,o=new Base(w);let front=1;for(let d=0;d<(n===7?3:4);d++){const e=o.nodes.length;while(o.head<e)forward(o,false,Infinity)}
  return fin(w,o,(t,i)=>backward(o,t,false,i<39),()=>o.map.size)},perezoso:(w,a)=>lazy(w,a),factor:w=>factor(w)}
module.exports={F,Base,forward,backward,table}
if(require.main===module){
 const [,,,mode,n0,a0,b0,...rest]=process.argv,n=+n0,a=+a0,b=+b0
 if(mode==='e1cal'){
  const caps=[...(n<9?[1,10,30,60,100,160]:[]),250,400,650,1000,1600,2500,4000,6500,10000,16000],R={}
  for(let i=0;i<10;i++){const w=world(n,5400000+101*i)
   for(const m of ['fijo_sr','todo_sr'])for(const c of caps){const r=F[m](w,c);const k=m+':'+c;R[k]=(R[k]||0)+r.total/10}
   for(const c of [.125,.25,.5,1,2,4,8]){const r=F.perezoso(w,c),k='perezoso:'+c;R[k]=(R[k]||0)+r.total/10}
  }console.log(JSON.stringify({n,R}))
 }
 if(mode==='e1'){ // rest = params JSON
  const par=JSON.parse(rest[0])
  for(let i=a;i<b;i++){const seed=5500000+101*i,w=world(n,seed),o={n,seed}
   o.todo=F.todo(w);o.factor=F.factor(w);for(const m in par)o[m]=F[m](w,par[m]);console.log(JSON.stringify(o))}
 }
 if(mode==='e2'){
  for(let i=a;i<b;i++){const seed=5600000+101*i,w=world(n,seed),l=prepare(w,n,'learned')
   const st={learned:l,equal_bytes:prepare(w,n,'equal_bytes',l.payload())},o={n,seed}
   for(const ty in st){const A=st[ty],copy=()=>{const z=new Cache(w);z.m=A.m;z.keys=A.keys;return z}
    const base=()=>{const z=new Base(w);z.map=A.m;return z}
    // arbol sin tabla de repetidos: solo se evita deshacer el ultimo paso
    const tree=(z,t)=>{let p=z.map.get(t);if(p===undefined){const q=[t],par=[-1],mv=[-1];out:for(let h=0;;h++)for(let j=0;j<6;j++){
      if(mv[h]>=0&&j===(mv[h]^1))continue
      const y=z.c(q[h],w.g[j^1]),k=z.map.get(y);if(k!==undefined){p=k+j;for(let e=h;e>0;e=par[e])p+=mv[e];break out}
      q.push(y);par.push(h);mv.push(j)}}z.replay(p,t)}
    const cost=z=>z.work.compose+z.work.inverse+z.work.proof
    const runs={bfs:()=>{const z=copy();for(let j=39;j<50;j++)z.bfs(w.ts[j]);return [cost(z),z.work.compose]},
     scan:()=>{const z=copy();for(let j=39;j<50;j++)z.quotient(w.ts[j],1024);return [cost(z),z.work.compose]},
     bfs_sr:()=>{const z=base();let len=0;for(let j=39;j<50;j++)len+=backward(z,w.ts[j],true,false);return [z.ops,z.ops-len]},
     arbol:()=>{const z=base();for(let j=39;j<50;j++)tree(z,w.ts[j]);return [z.ops]}}
    const ks=Object.keys(runs),tm=ks.map(()=>[]),r=rng(seed);o[ty]={}
    for(const k of ks)o[ty][k]=runs[k]()
    for(let q=0;q<11;q++)for(const v of shuffle([0,1,2,3],r)){const s=performance.now();runs[ks[v]]();tm[v].push(performance.now()-s)}
    ks.forEach((k,v)=>o[ty][k].ms=0);o[ty].ms=Object.fromEntries(ks.map((k,v)=>[k,tm[v].sort((x,y)=>x-y)[5]]))
   }
   // igualdad de bolas: {T*u : u en bola de anchura} = bola atras desde T
   const B=new Cache(w);B.build(3);const T=w.ts[0],X=new Set([...B.m.keys()].map(u=>comp(T,u)));let bk=new Set([T]),fr=[T]
   for(let d=0;d<3;d++){const nx=[];for(const x of fr)for(let j=0;j<6;j++){const z=comp(x,w.g[j^1]);if(!bk.has(z)){bk.add(z);nx.push(z)}}fr=nx}
   o.bolaIgual=X.size===bk.size&&[...X].every(x=>bk.has(x));console.log(JSON.stringify(o))}
 }
 if(mode==='e3'){ // n0 = desde repeticion, a = hasta
  const ev=(n,depth,seed)=>{const w=world(n,seed),c=new Cache(w);c.build(depth);const z=new Base(w);z.map=c.m;const rows=[];for(let i=39;i<50;i++){const t=w.ts[i],co=[]
    for(const L of [0,64,1024]){c.resetWork();if(L)c.quotient(t,L);else c.bfs(t);co.push(c.work.compose+c.work.inverse+c.work.proof)}
    z.ops=0;backward(z,t,true,false);rows.push({k:n+':'+depth,co,sr:z.ops})}return rows}
  for(let rep=n;rep<a;rep++){let tr=[],te=[]
   for(const m of [7,8])for(const d of [1,4])for(let q=0;q<12;q++){tr.push(...ev(m,d,5700000+101*(12*rep+q)));te.push(...ev(m,d,5800000+101*(12*rep+q)))}
   const sum=(rs,f)=>rs.reduce((s,r)=>s+f(r),0),am=v=>v.indexOf(Math.min(...v)),fijo=am([0,1,2].map(i=>sum(tr,r=>r.co[i])))
   const full={};for(const k of ['7:1','7:4','8:1','8:4'])full[k]=am([0,1,2].map(i=>sum(tr.filter(r=>r.k===k),r=>r.co[i])))
   const best=[0,1,2].map(i=>sum(te,r=>r.co[i])),bandit=[],ucb=[]
   for(let s=0;s<20;s++){const r=rng(9000+1000*rep+s*77);for(let q=0;q<9;q++)r();shuffle(tr,r);const T={}
    for(const x of tr){const q=T[x.k]||(T[x.k]={v:[0,0,0],c:[0,0,0]});let i=q.c.indexOf(0);if(i<0)i=r()<.15?Math.floor(r()*3):am(q.v);q.c[i]++;q.v[i]+=(x.co[i]-q.v[i])/q.c[i]}
    bandit.push(sum(te,x=>x.co[am(T[x.k].v)]))}
   console.log(JSON.stringify({rep,fijo,brazos:best,bandit,full:sum(te,r=>r.co[full[r.k]]),orac:sum(te,r=>Math.min(...r.co)),sr:sum(te,r=>r.sr)}))}
 }
}
