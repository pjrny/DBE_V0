// Bounded DBE development fixture; no external dependencies or network.
function trial002(){
  const assert=(v,m)=>{if(!v)throw Error(m)};
  const pop=x=>{let n=0;while(x){x&=x-1;n++}return n};
  const bits=(mask,n)=>Array.from({length:n},(_,i)=>i).filter(i=>mask&(1<<i));
  function covers(p,A,shifts){return Array.from({length:p},(_,x)=>x).every(x=>shifts.some(t=>A.includes((x-t+p)%p)))}
  function masks(p,A,S){return S.map(t=>A.reduce((m,a)=>m|(1<<((a+t)%p)),0))}
  function dp(p,A,S,W){
    let d=new Map([[0,[0,1]]]),steps=0;
    const cm=masks(p,A,S);
    for(let j=0;j<S.length;j++){
      const next=new Map(d);
      for(const [k,[v,n]] of d){steps++;const kk=k|cm[j],vv=v+W[j],old=next.get(kk);
        if(!old||vv<old[0])next.set(kk,[vv,n]);else if(vv===old[0])next.set(kk,[vv,old[1]+n]);
      }d=next;
    }const out=d.get((1<<p)-1);
    return {best:out?out[0]:null,ties:out?out[1]:0,transitions:steps,final_states:d.size};
  }
  function oracle(p,A,S,W){
    let feasible=[],best=null,winners=[];
    for(let mask=0;mask<1<<S.length;mask++){
      const ix=bits(mask,S.length),cost=ix.reduce((v,i)=>v+W[i],0);
      if(!covers(p,A,ix.map(i=>S[i])))continue;
      feasible.push([mask,cost]);
      if(best===null||cost<best){best=cost;winners=[mask]}else if(cost===best)winners.push(mask);
    }return {best,winners,feasible,subsets:1<<S.length};
  }
  function search(p,A,S,W,o){
    const C=masks(p,A,S),full=(1<<p)-1;let incumbent=Infinity,winners=[],nodes=0,checks=0,complete=0,prunes=[],audit=0;
    function visit(i,mask,covered,cost){
      nodes++;
      if(covered===full){complete++;if(cost<incumbent){incumbent=cost;winners=[mask]}else if(cost===incumbent)winners.push(mask);return}
      checks++;
      let union=covered,maxGain=0,minW=Infinity;
      for(let j=i;j<S.length;j++){union|=C[j];maxGain=Math.max(maxGain,pop(C[j]&~covered));minW=Math.min(minW,W[j])}
      if(union!==full||maxGain===0){prunes.push([i,mask,null,Number.isFinite(incumbent)?incumbent:null,"infeasible"]);return}
      const lb=cost+Math.ceil(pop(full&~covered)/maxGain)*minW;
      if(lb>incumbent){prunes.push([i,mask,lb,incumbent,"strict_bound"]);return}
      visit(i+1,mask|(1<<i),covered|C[i],cost+W[i]);visit(i+1,mask,covered,cost);
    }visit(0,0,0,0);
    for(const [i,mask,lb,L,reason] of prunes){
      const descendants=o.feasible.filter(([m])=>(m&((1<<i)-1))===mask);audit+=descendants.length;
      assert(reason==="infeasible"?descendants.length===0:lb>L&&descendants.every(([,cost])=>cost>=lb&&cost>L),"invalid prune");
    }
    winners.sort((a,b)=>a-b);
    assert((Number.isFinite(incumbent)?incumbent:null)===o.best&&JSON.stringify(winners)===JSON.stringify(o.winners),"winner disagreement");
    return {best:Number.isFinite(incumbent)?incumbent:null,ties:winners.length,winners,nodes,bound_checks:checks,completed_candidates:complete,prune_decisions:prunes.length,audited_feasible_descendants:audit,prune_receipts:prunes,false_prunes:0};
  }
  const all=p=>Array.from({length:p},(_,i)=>i);
  const fixture=(id,p,A,S=all(p),W=S.map(()=>1))=>({id,p,A,S,W});
  const fixtures=[
    fixture("full-ties",5,all(5)),fixture("objective-old",5,all(5),all(5),[1,2,3,4,5]),fixture("objective-new",5,all(5),all(5),[5,4,3,2,1]),
    fixture("empty-set",5,[]),fixture("no-allowed-shifts",5,[0,1],[]),fixture("infeasible-restricted",7,[0,1],[0,1,2]),
    fixture("unit-singleton",5,[0]),fixture("cyclic-7-3a",7,[0,1,3]),fixture("cyclic-7-3b",7,[0,1,2]),
    fixture("cyclic-7-weighted",7,[0,1,3],all(7),[4,1,3,2,1,3,4]),fixture("cyclic-7-restricted",7,[0,2,4],[0,1,3,5]),
    fixture("cyclic-11-3",11,[0,1,4]),fixture("cyclic-11-4",11,[0,1,4,7]),fixture("cyclic-11-cluster",11,[0,1,2,3]),
    fixture("cyclic-11-weighted",11,[0,2,5,7],all(11),[5,1,4,1,3,2,1,4,2,3,2]),fixture("cyclic-11-restricted",11,[0,1,5],[0,1,2,4,6,8,10])
  ];
  const sourceTests=[];
  for(const [p,k,c,expected] of [[7,4,2,21],[11,3,4,55],[11,4,3,55]]){
    let total=0,yes=0,oracleChecks=0,dpTransitions=0;
    for(let a=0;a<1<<p;a++)if(pop(a)===k){
      const A=bits(a,p),S=all(p),d=dp(p,A,S,S.map(()=>1));dpTransitions+=d.transitions;let found=false;
      for(let t=0;t<1<<p;t++)if(pop(t)===c){oracleChecks++;if(covers(p,A,bits(t,p))){found=true;break}}
      assert(found===(d.best!==null&&d.best<=c),"source finite test disagreement");total++;yes+=Number(found);
    }assert(yes===expected,"source finite proportion disagreement");sourceTests.push({p,k,c,coverable:yes,total,expected_coverable:expected,oracle_cover_checks:oracleChecks,dp_transitions:dpTransitions});
  }
  const cases=fixtures.map(f=>{const {p,A,S,W}=f;const o=oracle(p,A,S,W),d=dp(p,A,S,W),b=search(p,A,S,W,o);assert(d.best===o.best&&d.ties===o.winners.length,"DP disagreement");return {...f,oracle:{best:o.best,ties:o.winners.length,winners:o.winners,subsets:o.subsets},native_dp:d,pruned:b}});
  const old=cases[1],changed=cases[2];const unsafe=old.pruned.prune_receipts.filter(([i,mask])=>changed.oracle.winners.some(m=>(m&((1<<i)-1))===mask)).length;
  assert(unsafe>0,"stale-prune counterexample absent");
  const sum=(f)=>cases.reduce((s,c)=>s+f(c),0);
  return {schema:"SDBES.ShadowTrial002.1",label:"DEVELOPMENT_FIXTURES",source_finite_tests:sourceTests,cases,summary:{source_sets:sourceTests.reduce((s,c)=>s+c.total,0),fixtures:cases.length,exact_agreements:cases.length,oracle_subsets:sum(c=>c.oracle.subsets),branch_nodes:sum(c=>c.pruned.nodes),completed_candidates:sum(c=>c.pruned.completed_candidates),prune_decisions:sum(c=>c.pruned.prune_decisions),bound_checks:sum(c=>c.pruned.bound_checks),native_dp_transitions:sum(c=>c.native_dp.transitions),infeasible_cases:cases.filter(c=>c.oracle.best===null).length,stale_prunes_excluding_new_optimum:unsafe,false_prunes:0},limitations:["Finite cyclic covers only; no asymptotic conjecture proof or Lean execution.","Same author wrote separate algorithms; independent reviewer pending.","All fixtures development-exposed. Counts of different operations are not speedups; total time and resource cost unmeasured.","DP counts optimal subsets; the branch and oracle retain explicit optimal masks. Context change requires reassessment.","No execution of production discovery engine or scientific promotion."]};
}
console.log(JSON.stringify(trial002(), null, 2));
