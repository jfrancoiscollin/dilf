// Exact worst-case post-query robust regret for independent boxes.
let seed=24121700; function ri(n){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return Math.floor(seed/4294967296*n)}
function regret(L,U){return L.map((v,i)=>Math.max(0,...U.filter((_,j)=>j!==i).map(x=>x-v)))}
function best(L,U){return Math.min(...regret(L,U))}
function after(L,U,k,x){let l=L.slice(),u=U.slice();l[k]=u[k]=x;return best(l,u)}
// For each b!=k define C_b=max(0, max other upper excluding k,b-L_b).
// Crossing of M-x and max(C_b,x-L_b) occurs at min(M-C_b,(M+L_b)/2).
// First crossing with minimum competitor envelope occurs at the MAX of per-b thresholds.
function worst(L,U,k){
 if(L.length===1)return {value:0,x:L[k]};
 let M=Math.max(...U.filter((_,i)=>i!==k)),t=-Infinity;
 for(let b=0;b<L.length;b++)if(b!==k){
  let C=Math.max(0,...U.filter((_,i)=>i!==k&&i!==b).map(v=>v-L[b]));
  t=Math.max(t,Math.min(M-C,(M+L[b])/2));
 }
 let x=Math.max(L[k],Math.min(U[k],t));
 return {value:after(L,U,k,x),x};
}
let stats={states:0,queries:0,half_grid_checks:0,violations:0,strict_vs_widest:0,strict_vs_optimistic:0,strict_vs_incumbent:0,certified_before:0,certified_after_minimax:0,certified_after_widest:0,certified_after_optimistic:0,certified_after_incumbent:0,mean_before:0,worst_minimax:0,worst_widest:0,worst_optimistic:0,worst_incumbent:0,observed_minimax:0,observed_widest:0,observed_optimistic:0,observed_incumbent:0};
function argmin(X){return X.indexOf(Math.min(...X))}function argmax(X){return X.indexOf(Math.max(...X))}
for(let t=0;t<15000;t++){
 const n=2+ri(7),q=Array.from({length:n},()=>ri(21)-10),L=q.map(x=>x-ri(9)),U=q.map(x=>x+ri(9)),W=L.map((v,i)=>U[i]-v),r=regret(L,U);
 const prev=Math.min(...r),w=L.map((_,k)=>worst(L,U,k).value);
 stats.states++; stats.queries+=n; stats.mean_before+=prev;
 for(let k=0;k<n;k++){
  let exact=-Infinity;
  for(let x=L[k];x<=U[k];x+=0.5){exact=Math.max(exact,after(L,U,k,x));stats.half_grid_checks++}
  if(Math.abs(exact-w[k])>1e-9||w[k]>prev+1e-9||after(L,U,k,q[k])>w[k]+1e-9)stats.violations++;
 }
 const choices={minimax:argmin(w),widest:argmax(W),optimistic:argmax(U),incumbent:argmin(r)};
 for(const [name,k] of Object.entries(choices)){
  stats["worst_"+name]+=w[k];stats["observed_"+name]+=after(L,U,k,q[k]);if(w[k]<=0)stats["certified_after_"+name]++;
  if(name!=="minimax"&&w[choices.minimax]<w[k])stats["strict_vs_"+name]++;
 }
 if(prev<=0)stats.certified_before++;
}
for(const k of Object.keys(stats))if(k.startsWith("worst_")||k.startsWith("observed_")||k==="mean_before")stats[k]/=stats.states;
console.log(JSON.stringify(stats,null,2));