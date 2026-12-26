function experiment(){
 const assert=(v,m)=>{if(!v)throw Error(m)};
 function det(a){if(a.length===1)return a[0][0];return a[0].reduce((v,x,j)=>v+(j%2?-1:1)*x*det(a.slice(1).map(r=>r.filter((_,k)=>k!==j))),0)}
 const triples=[[0,1,2],[0,1,3],[0,2,3],[1,2,3]];
 function rank2(a){return a[0][2]*a[1][3]-a[0][3]*a[1][2]!==0&&triples.every(r=>triples.every(c=>det(r.map(i=>c.map(j=>a[i][j])))===0))}
 const make=(x,y,z,w)=>[[x,1,1,0],[1,y,0,1],[z*x+1,z+y,z,1],[x+w,w*y+1,1,w]];
 const jac=(x,y,z,w)=>det([[z,0,x,0],[0,1,1,0],[1,0,0,1],[0,w,0,y]]);
 let counts={cases:0,two_distinct:0,repeated_root:0,regular_two_solution:0,rank_checks:0,offdiagonal_agreement:0,extra_diagonal_resolves:0,cross_mask_unique:0,cross_minor_checks:0,quotient_multiplication_failures:0};let example;
 for(let x=1;x<=4;x++)for(let y=1;y<=4;y++)for(let z=1;z<=4;z++)for(let w=1;w<=4;w++){
  let a=make(x,y,z,w),s=z+y,t=x+w,L=s*t,aa=a.map(r=>r.map(v=>v*L)),b=aa.map(r=>r.slice());
  [b[0][0],b[1][1],b[2][2],b[3][3]]=[t*t*z,s*s*w,s*s*x,t*t*y];
  assert(rank2(aa)&&rank2(b),"rank");counts.rank_checks+=2;
  assert(aa.every((r,i)=>r.every((v,j)=>i===j||v===b[i][j])),"observations");counts.offdiagonal_agreement++;
  let distinct=b[0][0]!==aa[0][0];assert(distinct===(x*y!==z*w),"root multiplicity");
  let jb=jac(b[0][0],b[1][1],b[2][2],b[3][3]);
  assert((jac(x,y,z,w)!==0)===distinct&&(jb!==0)===distinct,"Jacobian");
  if(distinct){counts.two_distinct++;counts.regular_two_solution++;assert(b[0][0]!==aa[0][0],"extra entry");counts.extra_diagonal_resolves++;
   const swap=a=>a.map(r=>[r[1],r[0],r[2],r[3]]);
   assert(swap(aa)[0][1]!==swap(b)[0][1],"quotient congruence failure");counts.quotient_multiplication_failures++;
  }else counts.repeated_root++;
  for(let i=2;i<4;i++)for(let j=0;j<2;j++){
   let minor=(v)=>[[a[0][2],a[0][3],a[0][j]],[a[1][2],a[1][3],a[1][j]],[a[i][2],a[i][3],v]];
   let c=det(minor(0)),coef=det(minor(1))-c;
   assert(coef===1&&-c===a[i][j],"cross recovery");counts.cross_minor_checks++;
  }
  counts.cross_mask_unique++;counts.cases++;
  if(x===1&&y===2&&z===3&&w===4)example={first:a,second:b.map(r=>r.map(v=>v/L)),jacobians:[jac(x,y,z,w),jb/(L*L)],common_scale:L};
 }
 return {id:"MLE-002-ATTEMPT-003",status:"PASS",counts,example,integer_domain:"all x,y,z,w in {1,2,3,4}; exact bounded safe integer arithmetic; alternate rational entries represented by scale L=(z+y)(x+w)"};
}
console.log(JSON.stringify(experiment(),null,2));
