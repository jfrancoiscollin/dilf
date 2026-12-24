let seed=24122035;function rnd(n){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return Math.floor(seed/4294967296*n)}
const INF=1000,N=12,T=50;
function mk(l,u,c0=0,c1=T){if(l>u||c0>c1)throw Error('empty bound');return {l,u,c0,c1}}
function answers(r,a,b){return r.l===r.u||r.u<=a||r.l>=b}
function pull(r,reset){return reset?mk(r.l,r.u,0,T-1):mk(r.l,r.u,Math.max(0,r.c0-1),Math.min(T-1,r.c1-1))}
function ref(g,s,d,c){const k=s+':'+d+':'+c;if(g.memo.has(k))return g.memo.get(k);
 let v;if(c>=T)v=0;else if(!d)v=g.val[s];else {const a=g.e[s].map(([q,reset])=>ref(g,q,d-1,reset?0:c+1));v=s%2===0?Math.max(...a):Math.min(...a)}
 g.memo.set(k,v);return v;
}
function arm(g,cert){
 const tt=new Map();let nodes=0,hits=0,stores=0;
 function ab(s,d,c,a,b){
 ++nodes;const a0=a,b0=b,k=cert?s+':'+d:s+':'+d+':'+c;
 for(const x of tt.get(k)||[])if(x.c0<=c&&c<=x.c1&&answers(x,a,b)){++hits;return x;}
 let out;
 if(c===T)out=mk(0,0,T,T);
 else if(!d)out=mk(g.val[s],g.val[s],0,T-1);
 else{
 let max=s%2===0,L=max?-INF:INF,U=L,c0=0,c1=T-1;
 for(const[q,reset]of g.e[s]){
  let r=pull(ab(q,d-1,reset?0:c+1,a,b),reset);
  if(max){L=Math.max(L,r.l);U=Math.max(U,r.u);a=Math.max(a,L);if(a>=b){out=mk(r.l,INF,r.c0,r.c1);break}}
  else{L=Math.min(L,r.l);U=Math.min(U,r.u);b=Math.min(b,U);if(a>=b){out=mk(-INF,r.u,r.c0,r.c1);break}}
  c0=Math.max(c0,r.c0);c1=Math.min(c1,r.c1);
 }
 if(!out)out=mk(L,U,c0,c1);
 }
 if(!(out.c0<=c&&c<=out.c1&&answers(out,a0,b0)))throw Error('contract');
 let v=tt.get(k)||[];if(v.length>=8)v.shift();v.push(out);tt.set(k,v);++stores;return out;
 }
 return {ab,stats:()=>({nodes,hits,stores})}
}
let checks=0,compat=0,bnodes=0,cnodes=0,bhits=0,chits=0,bstore=0,cstore=0,ws=0;
for(let i=0;i<100;i++){
 let g={val:Array.from({length:N},()=>rnd(81)-40),e:Array.from({length:N},(_,s)=>Array.from({length:3},()=>[2*rnd(N/2)+(1-s%2),rnd(5)===0])),memo:new Map()};
 let base=arm(g,false),cert=arm(g,true);
 let clocks=Array.from({length:51},(_,j)=>j);for(let a=50;a>0;a--){let b=rnd(a+1);[clocks[a],clocks[b]]=[clocks[b],clocks[a]]}
 for(let d of [3,4,5,6])for(let c of clocks){
 let s=2*rnd(N/2),v=ref(g,s,d,c),a=v-3+rnd(6),b=a+1+rnd(6);
 for(let e of [base,cert]){let r=e.ab(s,d,c,a,b);++checks;if(r.l>v||r.u<v||!answers(r,a,b))throw Error('wrong');
 if(e===cert){ws+=r.c1-r.c0+1;for(let q=r.c0;q<=r.c1;q++){const w=ref(g,s,d,q);++compat;if(w<r.l||w>r.u)throw Error('wrong alternative clock')}}
 }
 }
 let a=base.stats(),b=cert.stats();bnodes+=a.nodes;bhits+=a.hits;bstore+=a.stores;cnodes+=b.nodes;chits+=b.hits;cstore+=b.stores;
}
console.log(JSON.stringify({checks,compat,bnodes,cnodes,bhits,chits,bstore,cstore,meanWidth:ws/(checks/2),violations:0}));
