// Bounded DBE development fixture; no external dependencies or network.
function trial003(){
  const assert=(v,m)=>{if(!v)throw Error(m)};
  const range=n=>Array.from({length:n},(_,i)=>i);
  function layout(n){const edges=[],ix=Array.from({length:n},()=>Array(n).fill(-1));for(let i=0;i<n;i++)for(let j=i+1;j<n;j++){ix[i][j]=ix[j][i]=edges.length;edges.push([i,j])}return {edges,ix}}
  function permutations(n,root=null){const out=[];function rec(a){if(a.length===n){if(root===null||a[root]===root)out.push(a);return}for(const i of range(n))if(!a.includes(i))rec([...a,i])}rec([]);return out}
  function relabel(mask,perm,L){let m=0;L.edges.forEach(([a,b],i)=>{if(mask&(1<<i))m|=1<<L.ix[perm[a]][perm[b]]});return m}
  const graphMask=(n,edges)=>edges.reduce((m,[a,b])=>m|(1<<layout(n).ix[a][b]),0);
  function canon(mask,perms,L){let best=Infinity;for(const p of perms)best=Math.min(best,relabel(mask,p,L));return best}
  function graphOrbit(n,root){
    const L=layout(n),N=1<<L.edges.length,perms=permutations(n,root),keys=range(N).map(m=>canon(m,perms,L));
    const gens=[];for(let i=root===0?1:0;i<n-1;i++){const p=range(n);[p[i],p[i+1]]=[p[i+1],p[i]];gens.push(p)}
    const cls=Array(N).fill(-1);let classes=0,steps=0;
    for(let m=0;m<N;m++)if(cls[m]===-1){const q=[m];cls[m]=classes;for(let i=0;i<q.length;i++)for(const p of gens){steps++;const z=relabel(q[i],p,L);if(cls[z]===-1){cls[z]=classes;q.push(z)}}classes++}
    const a=new Map(),b=new Map();for(let i=0;i<N;i++){if(a.has(keys[i]))assert(a.get(keys[i])===cls[i],"false merge");if(b.has(cls[i]))assert(b.get(cls[i])===keys[i],"false split");a.set(keys[i],cls[i]);b.set(cls[i],keys[i])}
    return {n,root,labeled_graphs:N,distinct_classes:classes,canonical_permutation_calls:N*perms.length,native_orbit_relabels:steps,false_merges:0,false_splits:0};
  }
  const graphs=[graphOrbit(5,null),graphOrbit(5,0)];assert(graphs[0].distinct_classes===34,"known finite graph count");
  const six=layout(6),C6=graphMask(6,[[0,1],[1,2],[2,3],[3,4],[4,5],[5,0]]),triangles=graphMask(6,[[0,1],[1,2],[0,2],[3,4],[4,5],[3,5]]);
  function degrees(m,L,n){const d=Array(n).fill(0);L.edges.forEach(([a,b],i)=>{if(m&(1<<i)){d[a]++;d[b]++}});return d.sort((a,b)=>a-b)}
  const degreeMatch=JSON.stringify(degrees(C6,six,6))===JSON.stringify(degrees(triangles,six,6));
  const sixPerm=permutations(6);assert(degreeMatch&&canon(C6,sixPerm,six)!==canon(triangles,sixPerm,six),"degree counterexample");
  const four=layout(4),G=graphMask(4,[[0,1],[1,2],[2,3]]),swap=[1,0,2,3],H=relabel(G,swap,four);
  assert(canon(G,permutations(4),four)===canon(H,permutations(4),four)&&canon(G,permutations(4,0),four)!==canon(H,permutations(4,0),four),"root counterexample");
  function checkGraph(c,ctx){
    if(!c||c.kind!=="graph"||c.context!==ctx.context||c.n!==ctx.n||c.root!==ctx.root)return false;
    const L=layout(ctx.n),max=1<<L.edges.length;
    if(![c.from,c.to].every(x=>Number.isInteger(x)&&x>=0&&x<max)||!Array.isArray(c.perm)||c.perm.length!==ctx.n||!c.perm.every(x=>Number.isInteger(x)&&x>=0&&x<ctx.n)||new Set(c.perm).size!==ctx.n)return false;
    return (ctx.root===null||c.perm[ctx.root]===ctx.root)&&relabel(c.from,c.perm,L)===c.to;
  }
  const I=[1,0,0,1],zero=[0,0,0,0];
  const mul=(a,b)=>[a[0]*b[0]+a[1]*b[2],a[0]*b[1]+a[1]*b[3],a[2]*b[0]+a[3]*b[2],a[2]*b[1]+a[3]*b[3]];
  function independentMul(a,b){const z=[];for(let r=0;r<2;r++)for(let c=0;c<2;c++){let s=0;for(let k=0;k<2;k++)s+=a[2*r+k]*b[2*k+c];z.push(s)}return z}
  const key=m=>m.join(",");
  const families=[{context:"matrix-nilpotent-swap-v1",gens:[[0,1,0,0],[0,1,1,0]],depth:6},{context:"matrix-invertible-shears-v1",gens:[[1,1,0,1],[1,0,1,1]],depth:6}];
  const matrixResults=families.map(f=>{
    const oracle=new Map();let words=0,oracleMult=0;
    function visit(w,m){words++;const k=key(m);if(!oracle.has(k)||oracle.get(k)>w.length)oracle.set(k,w.length);if(w.length===f.depth)return;for(let i=0;i<f.gens.length;i++){oracleMult++;visit([...w,i],independentMul(m,f.gens[i]))}}
    visit([],I);
    const seen=new Map([[key(I),{m:I,w:[]}]]),q=[seen.get(key(I))];let transitions=0;
    for(let j=0;j<q.length;j++){const {m,w}=q[j];if(w.length===f.depth)continue;for(let i=0;i<f.gens.length;i++){transitions++;const z=mul(m,f.gens[i]),k=key(z);if(!seen.has(k)){const item={m:z,w:[...w,i]};seen.set(k,item);q.push(item)}}}
    assert(oracle.size===seen.size&&Array.from(seen).every(([k,v])=>oracle.get(k)===v.w.length),"matrix reachability disagreement");
    return {...f,exhaustive_words:words,exhaustive_multiplications:oracleMult,distinct_products:seen.size,native_bfs_transitions:transitions,zero_reachable:seen.has(key(zero)),shortest_zero_word:seen.get(key(zero))?.w??null};
  });
  function checkMatrix(c,f){
    if(!c||c.kind!=="matrix"||c.context!==f.context||!Array.isArray(c.word)||c.word.length>f.depth||!c.word.every(i=>Number.isInteger(i)&&i>=0&&i<f.gens.length)||!Array.isArray(c.target)||c.target.length!==4||!c.target.every(Number.isSafeInteger))return false;
    const m=c.word.reduce((z,i)=>mul(z,f.gens[i]),I);return key(m)===key(c.target);
  }
  const ctx={context:"simple-graph-n4-v1",n:4,root:null},rootCtx={context:"rooted-graph-n4-v1",n:4,root:0},ctx6={context:"simple-graph-n6-v1",n:6,root:null};
  const gGood={kind:"graph",...ctx,from:G,to:H,perm:swap},rootGood={kind:"graph",...rootCtx,from:G,to:G,perm:range(4)},mGood={kind:"matrix",context:families[0].context,word:[0,0],target:zero};
  const controls=[["valid-relabel",checkGraph(gGood,ctx)],["valid-root-identity",checkGraph(rootGood,rootCtx)],["valid-zero-witness",checkMatrix(mGood,families[0])],["valid-identity",checkMatrix({kind:"matrix",context:families[1].context,word:[],target:I},families[1])]];
  const invalid=[
    ["duplicate-permutation",checkGraph({...gGood,perm:[0,0,2,3]},ctx)],["wrong-graph-context",checkGraph({...gGood,context:"unknown"},ctx)],["out-of-range-mask",checkGraph({...gGood,from:64},ctx)],
    ["degree-only-equivalence",checkGraph({kind:"graph",...ctx6,from:C6,to:triangles,perm:range(6)},ctx6)],["root-context-change",checkGraph({...gGood,...rootCtx},rootCtx)],["truncated-permutation",checkGraph({...gGood,perm:[1,0,2]},ctx)],
    ["wrong-matrix-context",checkMatrix({...mGood,context:families[1].context},families[0])],["invalid-generator",checkMatrix({...mGood,word:[2]},families[0])],["over-depth-word",checkMatrix({...mGood,word:Array(7).fill(0)},families[0])],["false-target",checkMatrix({...mGood,target:I},families[0])],["string-target",checkMatrix({...mGood,target:["0",0,0,0]},families[0])],["sign-blind-equality",checkMatrix({kind:"matrix",context:families[1].context,word:[],target:[-1,0,0,-1]},families[1])]
  ];
  assert(controls.every(([,ok])=>ok)&&invalid.every(([,ok])=>!ok),"certificate controls failed");
  return {schema:"SDBES.ShadowTrial003.1",label:"DEVELOPMENT_FIXTURES",graphs,matrix_families:matrixResults,adverse_examples:{same_degree_not_isomorphic:{cycle:C6,two_triangles:triangles},root_changed_not_equivalent:{from:G,to:H},matrix_sign_not_equal:true},certificates:{positive_controls:controls.map(([id,accepted])=>({id,accepted})),adverse_controls:invalid.map(([id,accepted])=>({id,accepted}))},summary:{graph_contexts:graphs.length,graph_inputs_per_context:1024,graph_classes:graphs.map(g=>g.distinct_classes),matrix_families:matrixResults.length,adverse_rejected:invalid.filter(([,ok])=>!ok).length,adverse_total:invalid.length,positive_accepted:controls.filter(([,ok])=>ok).length,positive_total:controls.length,false_merges:0,false_splits:0},limitations:["Graph isomorphism for all sizes and general matrix mortality are not solved. Bounded words only; zero not found within depth is not undecidability or proof of no longer word.","Orbit method assumes an exhaustively enumerated finite universe; no complexity claim for arbitrary graph pairs.","Root/consumer and generator contexts must match. Matrix equality is exact integer equality, not quantum global-phase equivalence.","Separate algorithms, same author; independent contributor review pending. Counts are not measured runtime.","No Lean proof, production engine execution or scientific promotion."]};
}
console.log(JSON.stringify(trial003(), null, 2));
