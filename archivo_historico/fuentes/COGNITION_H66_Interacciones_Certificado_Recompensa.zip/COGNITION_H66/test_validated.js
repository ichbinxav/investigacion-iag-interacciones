const assert=require('node:assert/strict')
const {comp,inv,world,Cache,prepare,runTail}=require('./h66_scan_validated')
let permutations=[''];for(let c of '0123'){let next=[];for(let p of permutations)for(let k=0;k<=p.length;k++)next.push(p.slice(0,k)+c+p.slice(k));permutations=next}
for(let t of permutations)for(let u of permutations){
 const x=comp(t,u);
 assert.equal(comp(x,inv(u)),t);assert.equal(comp(u,inv(u)),'0123')
}
for(let n of [7,8,9]){
 let w=world(n,3201),a=prepare(w,n,'learned'),size=a.m.size,keys=a.keys.length;
 // Independent deterministic replay of every stored learned certificate.
 for(let [state,p] of a.m){let x=w.id;for(let j of p)x=comp(x,w.g[+j]);assert.equal(x,state)}
 for(let type of ['bfs','scan:1024','random:16'])assert.equal(runTail(w,a,type,4).solutions,11)
 assert.equal(a.m.size,size);assert.equal(a.keys.length,keys)
 assert.throws(()=>a.verify('',w.ts[0]),/bad solution/)
 let b=prepare(w,n,'equal_bytes',a.payload());assert(b.payload()<=a.payload());
}
console.log('PASS: 576 quotient identities, inverses; all learned cache paths in 3 worlds replayed; 99 tail solutions; byte quota; corrupted route rejected.')
