let seed=24122031;
function rnd(n){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return Math.floor(seed/4294967296*n)}
const INF=1000, N=10, bit=s=>1<<s;
function oracle(g,s,d,H,r){
 if(H&bit(s))return 0;
 if(!d)return g.val[s];
 const vs=g.e[s].map(([q,irr])=>oracle(g,q,d-1,irr?0:H|bit(s),r));
 return s%2===r?Math.max(...vs):Math.min(...vs);
}
function ok(x,H){return (H&x.y)===x.y && (H&x.n)===0}
function answer(x,a,b){return x.l===x.u||x.u<=a||x.l>=b}
function mk(l,u,y=0,n=0){if(y&n)throw Error('conflicting support');return {l,u,y,n}}
function lift(x,s,irr){if(irr)return mk(x.l,x.u);if(x.n&bit(s))throw Error('impossible negative');return mk(x.l,x.u,x.y&~bit(s),x.n)}
function make(g,r,conditional){
const tt=new Map();let nodes=0,hits=0,st=0;
function search(s,d,H,a,b){
 ++nodes;let k=conditional?s+':'+d:s+':'+d+':'+H;
 for(const x of tt.get(k)||[])if(ok(x,H)&&answer(x,a,b)){++hits;return x;}
 let out;
 if(H&bit(s))out=mk(0,0,bit(s),0);
 else if(!d)out=mk(g.val[s],g.val[s],0,bit(s));
 else{
  let max=s%2===r,L=max?-INF:INF,U=L,y=0,n=bit(s);
  for(const [q,irr] of g.e[s]){
    const x=lift(search(q,d-1,irr?0:H|bit(s),a,b),s,irr);
    if(max){L=Math.max(L,x.l);U=Math.max(U,x.u);a=Math.max(a,L);if(a>=b){out=mk(x.l,INF,x.y,x.n|bit(s));break}}
    else{L=Math.min(L,x.l);U=Math.min(U,x.u);b=Math.min(b,U);if(a>=b){out=mk(-INF,x.u,x.y,x.n|bit(s));break}}
    y|=x.y;n|=x.n;
  }
  if(!out)out=mk(L,U,y,n);
 }
 if(!ok(out,H)||!answer(out,a,b))throw Error('contract');
 let entries=tt.get(k)||[];entries.push(out);tt.set(k,entries);++st;
 return out;
}
return {search,stat:()=>({nodes,hits,st})};
}
let checks=0,compat=0,bnodes=0,cnodes=0,bhits=0,chits=0,bstore=0,cstore=0;
for(let gidx=0;gidx<100;gidx++){
  const g={val:Array.from({length:N},()=>rnd(41)-20),e:Array.from({length:N},(_,s)=>Array.from({length:3},()=>[2*rnd(N/2)+(1-s%2),rnd(5)===0]))};
  const r=rnd(2), base=make(g,r,false), cert=make(g,r,true);
  for(let i=0;i<80;i++){
    const s=2*rnd(N/2)+r,d=3+rnd(4),H=rnd(1<<N)&~bit(s),v=oracle(g,s,d,H,r),a=v-3+rnd(6),b=a+1+rnd(6);
    for(const arm of [base,cert]){
      let x=arm.search(s,d,H,a,b);if(!(x.l<=v&&v<=x.u&&answer(x,a,b)))throw Error('invalid oracle '+JSON.stringify({s,d,H,v,x,a,b}));
      ++checks;
      if(arm===cert)for(let q=0;q<8;q++){let hh=rnd(1<<N);if(!ok(x,hh))continue;let vv=oracle(g,s,d,hh,r);if(vv<x.l||vv>x.u)throw Error('invalid alternate history');++compat;}
    }
  }
  const b=base.stat(),c=cert.stat();bnodes+=b.nodes;cnodes+=c.nodes;bhits+=b.hits;chits+=c.hits;bstore+=b.st;cstore+=c.st;
}
console.log(JSON.stringify({checks,compat,bnodes,cnodes,bhits,chits,bstore,cstore,violations:0}));
