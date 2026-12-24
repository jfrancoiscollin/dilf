// MTDP: smooth graded regret, calibrated for stochastic and greedy choices
let seed=24122026;
function ri(n){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return Math.floor(seed/4294967296*n)}
const stats={states:0,actions:0,greedy_checks:0,tail_checks:0,violations:0,greedy_bound_tighter:0,greedy_bound_equal:0,greedy_bound_wider:0,mean_greedy_gap_log_n:0,mean_greedy_gap_adaptive:0,mean_expected_slack:0,extremal_checks:0};
const tol=1e-8;
for(let t=0;t<20000;t++){
 const n=1+ri(9), tau=[0.25,0.5,1,2,4][ri(5)], eps=ri(3);
 const Q=Array.from({length:n},()=>ri(21)-10), M=Math.max(...Q), r=Q.map(x=>M-x);
 const c=r.map(x=>Math.max(0,x-eps)), f=Q.map(x=>x+ri(19)-9), fm=Math.max(...f);
 let w=f.map(x=>Math.exp((x-fm)/tau)), Z=w.reduce((a,b)=>a+b),p=w.map(x=>x/Z);
 const E=c.reduce((a,x,i)=>a+x*p[i],0), h=c.reduce((a,x,i)=>a+p[i]*Math.expm1(x/tau),0), loss=tau*Math.log1p(h);
 const exact=Math.max(...f.map((x,i)=>x+c[i]))-fm;
 stats.states++; stats.actions+=n; stats.mean_expected_slack+=loss-E;
 if(loss+tol<E||Math.abs(loss-exact)>tau*Math.log(n)+tol)stats.violations++;
 for(let i=0;i<n;i++)if(f[i]===fm){
   let a=tau*Math.log1p(h/p[i]), b=loss+tau*Math.log(n);
   if(c[i]>a+tol||c[i]>b+tol||r[i]>eps+a+tol) stats.violations++;
   stats.greedy_checks++;
   if(a<b-tol)stats.greedy_bound_tighter++;else if(a>b+tol)stats.greedy_bound_wider++;else stats.greedy_bound_equal++;
   stats.mean_greedy_gap_log_n+=b-c[i];stats.mean_greedy_gap_adaptive+=a-c[i];
   // Extremizer: keep p fixed; all excess cost on this action.
   let he=p[i]*Math.expm1(a/tau);
   if(Math.abs(Math.log1p(he)-Math.log1p(h))>tol)stats.violations++;
   stats.extremal_checks++;
 }
 for(let z=1;z<=20;z++){
   const actual=p.reduce((a,x,i)=>a+(c[i]>=z?x:0),0), bound=Math.min(1,h/Math.expm1(z/tau));
   if(actual>bound+tol)stats.violations++;
   stats.tail_checks++;
 }
}
stats.mean_expected_slack/=stats.states;
stats.mean_greedy_gap_log_n/=stats.greedy_checks;
stats.mean_greedy_gap_adaptive/=stats.greedy_checks;
console.log(JSON.stringify(stats,null,2));