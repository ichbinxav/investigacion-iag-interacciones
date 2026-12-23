"use strict";
const {world,Cache,rng,shuffle}=require('./h66_scan_validated')
const arms=['bfs','scan64','scan1024']
function operations(w){return w.compose+w.inverse+w.proof}
function evaluate(n,depth,seed){
 let w=world(n,seed),c=new Cache(w);c.build(depth);
 let rows=[];
 for(let i=39;i<50;i++){
  const t=w.ts[i],costs=[];
  for(let a of arms){c.resetWork();if(a==='bfs')c.bfs(t);else c.quotient(t,a==='scan64'?64:1024);costs.push(operations(c.work))}
  rows.push({n,depth,seed,task:i,costs,entries:c.m.size})
 }
 return rows
}
let train=[],test=[]
for(let n of [7,8])for(let depth of [1,4])for(let w=0;w<12;w++){
 train.push(...evaluate(n,depth,310000+101*w));test.push(...evaluate(n,depth,370000+101*w));if(global.gc)global.gc()
}
shuffle(train,rng(143));shuffle(test,rng(144))
const context=r=>r.n+':'+r.depth;
let table={},random=rng(881),trainCost=0,trainSelections=[0,0,0];
for(let r of train){
 let k=context(r);if(!table[k])table[k]={values:[0,0,0],counts:[0,0,0]}
 let q=table[k],a=q.counts.indexOf(0);
 if(a===-1)a=random()<.15?Math.floor(random()*3):q.values.indexOf(Math.max(...q.values));
 let cost=r.costs[a],reward=-cost,delta=reward-q.values[a]
 q.counts[a]++;q.values[a]+=delta/q.counts[a]
 trainCost+=cost;trainSelections[a]++
}
let summary={},total={n:0,learned:0,bfs:0,scan64:0,scan1024:0,oracle:0,fullInfo:0};
for(let r of test){
 let k=context(r),q=table[k],a=q.values.indexOf(Math.max(...q.values)),t=train.filter(x=>context(x)===k);
 let best=arms.map((_,i)=>t.reduce((s,x)=>s+x.costs[i],0));let full=best.indexOf(Math.min(...best));
 if(!summary[k])summary[k]={n:0,learned:0,bfs:0,scan64:0,scan1024:0,oracle:0,fullInfo:0,choice:arms[a],fullInfoChoice:arms[full]};
 let s=summary[k];for(let z of [s,total]){
  z.n++;z.learned+=r.costs[a];z.bfs+=r.costs[0];z.scan64+=r.costs[1];z.scan1024+=r.costs[2];z.oracle+=Math.min(...r.costs);z.fullInfo+=r.costs[full]
 }
}
console.log(JSON.stringify({arms,trainN:train.length,testN:test.length,trainCost,trainSelections,table,summary,total,train,test},null,2))
