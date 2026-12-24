// MTDP: sparse differential gradients for decision-only smooth regret.
// Synthetic categorical sibling states, not engine benchmark.
let seed=24121844;
function u(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296;}
function ri(n){return Math.floor(u()*n)}
function softmax(a,t){const m=Math.max(...a);const q=a.map(x=>Math.exp((x-m)/t));let z=q.reduce((x,y)=>x+y,0);return q.map(x=>x/z);}
function add(m,i,v){m.set(i,(m.get(i)||0)+v);}
const stats={states:0,actions:0,full_feature_visits:0,delta_feature_visits:0,delta_pairs:0,common_motif_slots:0,motif_slots:0,violations:0,max_abs_error:0,smaller:0,equal:0,larger:0};
for(let t=0;t<20000;t++){
 const n=2+ri(8),m=32,K=64,base=Array.from({length:m},()=>ri(K));
 const phi=Array.from({length:n},()=>base.slice());for(let a=1;a<n;a++){const changes=1+ri(8),slots=new Set();while(slots.size<changes)slots.add(ri(m));for(const j of slots)phi[a][j]=(base[j]+1+ri(K-1))%K;}
 const w=Array.from({length:m*K},()=>u()*2-1),f=phi.map(v=>v.reduce((s,k,j)=>s+w[j*K+k],0));
 const costs=Array.from({length:n},()=>ri(8));let mn=Math.min(...costs);for(let a=0;a<n;a++)costs[a]-=mn;
 const tau=[.25,.5,1,2,4][ri(5)],p=softmax(f,tau),pp=softmax(f.map((x,a)=>x+costs[a]),tau),d=p.map((v,a)=>pp[a]-v);
 const g=new Map(),h=new Map();let steps=0;
 for(let a=0;a<n;a++)for(let j=0;j<m;j++)add(g,j*K+phi[a][j],d[a]);
 for(let a=1;a<n;a++)for(let j=0;j<m;j++)if(phi[a][j]!==base[j]){add(h,j*K+phi[a][j],d[a]);add(h,j*K+base[j],-d[a]);steps+=2;}
 for(let j=0;j<m;j++)if(phi.every(v=>v[j]===base[j]))stats.common_motif_slots++;
 let err=0;for(let i of new Set([...g.keys(),...h.keys()]))err=Math.max(err,Math.abs((g.get(i)||0)-(h.get(i)||0)));
 stats.max_abs_error=Math.max(stats.max_abs_error,err);if(err>1e-12)stats.violations++;
 stats.states++;stats.actions+=n;stats.full_feature_visits+=n*m;stats.delta_feature_visits+=steps;stats.delta_pairs+=steps/2;stats.motif_slots+=m;
 if(steps<n*m)stats.smaller++;else if(steps===n*m)stats.equal++;else stats.larger++;
}
stats.reduction=1-stats.delta_feature_visits/stats.full_feature_visits;
console.log(JSON.stringify(stats,null,2));