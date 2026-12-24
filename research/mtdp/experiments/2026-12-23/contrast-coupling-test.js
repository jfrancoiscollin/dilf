// Synthetic finite minimax contrast propagation; seed and generator fixed before computing scores.
let seed=20261224;
const rnd=n=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed%n};
const max=a=>Math.max(...a),min=a=>Math.min(...a);
function make(h,turn,path,latent){
 if(h===0){if(!latent.has(path)) latent.set(path,rnd(41)-20); const d=rnd(13)-6;return{path,d,v:latent.get(path)+d,l:-20+d,u:20+d}}
 const labels=[0,1,2].filter(()=>rnd(5)!==0);if(!labels.length)labels.push(rnd(3));
 const c=labels.map(i=>make(h-1,-turn,path+i,latent)),f=turn===1?max:min;
 return {path,turn,c,v:f(c.map(x=>x.v)),l:f(c.map(x=>x.l)),u:f(c.map(x=>x.u))}
}
function contrast(x,y,cnt) { // bounds X-Y
 cnt.pairs++;
 let lo=x.l-y.u,hi=x.u-y.l;
 if(!x.c){if(x.path===y.path){cnt.shared++;lo=hi=x.d-y.d}}
 else {
  const b=x.c.map(a=>y.c.map(z=>contrast(a,z,cnt)));
  if(x.turn===1){hi=Math.min(hi,max(b.map(row=>min(row.map(z=>z[1])))));lo=Math.max(lo,min(y.c.map((_,j)=>max(b.map(row=>row[j][0])))))}
  else {hi=Math.min(hi,max(y.c.map((_,j)=>min(b.map(row=>row[j][1])))));lo=Math.max(lo,min(b.map(row=>max(row.map(z=>z[0])))))}
 }
 if(x.v-y.v<lo||x.v-y.v>hi||lo>hi)throw Error('invalid contrast');
 return [lo,hi]
}
function sparse(x,y,cnt) {
 cnt.pairs++;
 let lo=x.l-y.u,hi=x.u-y.l;
 if(!x.c){if(x.path===y.path){cnt.shared++;lo=hi=x.d-y.d}}
 else {
  const match=new Map();
  for(const a of x.c){let z=y.c.find(q=>q.path===a.path); if(z)match.set(a.path,sparse(a,z,cnt))}
  if(x.turn===1){
   hi=Math.min(hi,max(x.c.map(a=>Math.min(a.u-max(y.c.map(z=>z.l)),match.get(a.path)?.[1]??Infinity))));
   lo=Math.max(lo,min(y.c.map(z=>Math.max(max(x.c.map(a=>a.l))-z.u,match.get(z.path)?.[0]??-Infinity))));
  } else {
   hi=Math.min(hi,max(y.c.map(z=>Math.min(min(x.c.map(a=>a.u))-z.l,match.get(z.path)?.[1]??Infinity))));
   lo=Math.max(lo,min(x.c.map(a=>Math.max(a.l-min(y.c.map(z=>z.u)),match.get(a.path)?.[0]??-Infinity))));
  }
 }
 if(x.v-y.v<lo||x.v-y.v>hi||lo>hi)throw Error('invalid sparse contrast');
 return [lo,hi]
}
let C={instances:0,pairs:0,shared:0,topEdges:0,topImproved:0,box0:0,pair0:0,box2:0,pair2:0,strictRegret:0}, S={pairs:0,shared:0,topEdges:0,topImproved:0,cert0:0,cert2:0,strictRegret:0}, N=4000;
for(let k=0;k<N;k++){
 const latent=new Map(), h=2+rnd(2), n=2+rnd(2);
 const a=Array.from({length:n},()=>make(h,-1,'',latent)); C.instances++;
 const box=a.map((x,i)=>max([0,...a.filter((_,j)=>j!==i).map(y=>y.u-x.l)]));
 const r=a.map((x,i)=>max([0,...a.flatMap((y,j)=>{if(j===i)return[];let u=contrast(y,x,C)[1]; C.topEdges++;if(u<y.u-x.l)C.topImproved++;return[u]})]));
 const sr=a.map((x,i)=>max([0,...a.flatMap((y,j)=>{if(j===i)return[];let u=sparse(y,x,S)[1]; S.topEdges++;if(u<y.u-x.l)S.topImproved++;return[u]})])); S.cert0+=min(sr)<=0; S.cert2+=min(sr)<=2; for(let i=0;i<n;i++){if(sr[i]<r[i]||sr[i]>box[i]||sr[i]<max(a.map(x=>x.v))-a[i].v)throw Error('invalid sparse regret');if(sr[i]<box[i])S.strictRegret++;if(r[i]>box[i]||r[i]<max(a.map(x=>x.v))-a[i].v)throw Error('invalid regret');if(r[i]<box[i])C.strictRegret++}
 C.box0+=min(box)<=0;C.pair0+=min(r)<=0;C.box2+=min(box)<=2;C.pair2+=min(r)<=2;
}
console.log(JSON.stringify({dense:C,sparse:S},null,2));