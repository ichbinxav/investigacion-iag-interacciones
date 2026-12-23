const small = [[11981,13963],[23842,28492],[2646,239],[1210,207],[27134,33438],[22894,27455],[26967,31713],[24656,29710],[26028,31883],[25548,30005],[25762,30641],[22342,25745],[27458,32049],[26402,30896],[27549,33503],[23105,27513],[19997,23761],[24933,29725],[28097,32917],[21594,26203],[19850,22573],[1306,457],[14310,14103],[2597,2080]]
const big = [[22802,29497],[2575,216],[1254,178],[11781,14837],[23075,30065],[15688,20566],[32268,41497],[31830,40348],[30846,39162],[32212,40221],[31923,39651],[31843,38210],[32342,37922],[34753,41390],[31913,36452],[32720,38636],[32594,38248],[31586,37121],[33537,39941],[27954,33725],[32782,41483],[26830,35390],[24647,34540],[23792,34110],[22118,30791],[23412,30372],[850,209],[2801,2714]]
const smallRatios = [1.165,1.195,0.09,0.171,1.232,1.199,1.176,1.205,1.225,1.174,1.189,1.152,1.167,1.17,1.216,1.191,1.188,1.192,1.172,1.213,1.137,0.35,0.986,0.801]
const sum = a => a.reduce((x,y)=>x+y,0)
function report(raw) {
  const p = raw.filter(Boolean)
  const base = sum(p.map(([a])=>a))
  const candidate = sum(p.map(([,b])=>b))
  const positive = p.filter(([a,b])=>a>b)
  const gain = sum(positive.map(([a,b])=>a-b))
  const limit = (gain + positive.length)/(base - p.length/2)
  function bestPossible(r, rounding) {
    const h = p.map(([a,b])=>Math.max(
      -r*(a-rounding),
      (1-r)*(a+rounding)-(b-rounding)))
    const plus = sum(h.map(x=>Math.max(0,x)))
    const minus = sum(h.map(x=>Math.max(0,-x)))
    return Math.max(1,minus/plus)
  }
  function direct(K) {
    let v=0
    for (let mask=0;mask<2**positive.length;mask++) {
      let A=base, G=0
      positive.forEach(([a,b],i)=>{
        const extra=(mask>>i&1)*(K-1)
        A+=extra*a
        G+=(1+extra)*(a-b)
      })
      v=Math.max(v,G/A)
    }
    return v
  }
  for(const t of [.02,.05,.1]) {
    const k=bestPossible(t,0)
    if(Math.abs(direct(k)-t)>1e-10) throw Error('threshold')
  }
  return {count:p.length, base, candidate, gain, limit,
    oracle:gain/base, naive:sum(p.map(([a,b])=>Math.max(0,1-b/a)))/p.length,
    layers:raw.map((v,i)=>v&&v[0]>v[1]?i:null).filter(x=>x!==null),
    K10:bestPossible(.10,0), K10lower:bestPossible(.10,.5),
    grid:[1,2,5,10,20,50].map(direct)}
}
function medianBounds() {
  const low=[], high=[]
  big.forEach((v,i)=>{
    if(v) {
      const [a,b]=v
      low.push((b-.5)/(a+.5))
      high.push((b+.5)/(a-.5))
    } else if (i===3 || i===4) {
      const q = i===3 ? 1.26 : 1.30
      low.push(q-.005)
      high.push(q+.005)
    } else {
      low.push(0)
      high.push(Infinity)
    }
  })
  function median(v) {
    v.sort((a,b)=>a-b)
    const i=v.length/2
    return .5*(v[i-1]+v[i])
  }
  return [median([...smallRatios]),median(low),median(high)]
}
const audit = [report(small),report(big),medianBounds()]
console.log(JSON.stringify(audit,null,2))
