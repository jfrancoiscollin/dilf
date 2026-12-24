// Cost-aware importance sampling, analytical moments over synthetic finite datasets.
let seed=24121911;
function u(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return (seed+0.5)/4294967296;}
function norm(a){return Math.sqrt(a.reduce((s,x)=>s+x*x,0));}
function normalized(q){let z=q.reduce((s,x)=>s+x,0);return q.map(x=>x/z);}
function metrics(g,c,p){
 let N=g.length,d=g[0].length,mu=Array(d).fill(0),C=0,M=0;
 for(let i=0;i<N;i++){C+=p[i]*c[i];M+=norm(g[i])**2/(N*N*p[i]);for(let j=0;j<d;j++)mu[j]+=g[i][j]/N;}
 const V=Math.max(0,M-norm(mu)**2);
 return {C,M,V,bound:C*M,variance:C*V};
}
let stats={datasets:0,violations:0,cost_bound_better_uniform:0,cost_bound_better_norm:0,cost_variance_better_uniform:0,cost_variance_better_norm:0,cost_variance_worse_norm:0,uniform_cost_bound:0,norm_cost_bound:0,optimal_cost_bound:0,mixed_cost_bound:0,uniform_cost_variance:0,norm_cost_variance:0,optimal_cost_variance:0,mixed_cost_variance:0};
for(let t=0;t<4000;t++){
 const N=32+Math.floor(u()*97),d=8,g=[],c=[];
 for(let i=0;i<N;i++){let size=Math.exp((u()-.5)*8);g.push(Array.from({length:d},()=>size*(u()*2-1)+(t%4===0?0.15:0)));c.push(1+Math.exp(u()*4));}
 const un=Array(N).fill(1/N),pn=normalized(g.map(norm)),pc=normalized(g.map((v,i)=>norm(v)/Math.sqrt(c[i]))),pm=pc.map((p,i)=>.9*p+.1/N);
 const a=metrics(g,c,un),b=metrics(g,c,pn),o=metrics(g,c,pc),m=metrics(g,c,pm);
 const lb=(g.reduce((s,v,i)=>s+norm(v)*Math.sqrt(c[i]),0)/N)**2;
 if(Math.abs(o.bound-lb)>1e-8*Math.max(1,lb)||o.bound>a.bound+1e-8||o.bound>b.bound+1e-8)stats.violations++;
 stats.datasets++;if(o.bound<a.bound)stats.cost_bound_better_uniform++;if(o.bound<b.bound)stats.cost_bound_better_norm++;
 if(o.variance<a.variance)stats.cost_variance_better_uniform++;if(o.variance<b.variance)stats.cost_variance_better_norm++;if(o.variance>b.variance)stats.cost_variance_worse_norm++;
 // Normalize per dataset relative to uniform, then average to avoid largest dominating.
 for(const [k,v] of [['uniform',a],['norm',b],['optimal',o],['mixed',m]]){stats[k+'_cost_bound']+=v.bound/a.bound;stats[k+'_cost_variance']+=v.variance/a.variance;}
}
for(const k of Object.keys(stats))if(k.endsWith('_cost_bound')||k.endsWith('_cost_variance'))stats[k]/=stats.datasets;
console.log(JSON.stringify(stats,null,2));