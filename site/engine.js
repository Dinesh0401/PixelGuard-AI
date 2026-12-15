/* Browser-local RGB differencing and selective geometry evidence.
   No uploads, no network, no learned model. */
(function(root){
"use strict";
function check(w,h,a,b){
  if(!Number.isInteger(w)||!Number.isInteger(h)||w<1||h<1||w*h>2073600||a.length!==4*w*h||b.length!==4*w*h)throw Error("Invalid or oversized image pair");
}
function analyze(a,b,w,h,threshold=24,minPixels=12){
  check(w,h,a,b);
  if(!Number.isInteger(threshold)||threshold<0||threshold>255||!Number.isInteger(minPixels)||minPixels<1)throw Error("Invalid thresholds");
  const n=w*h,mask=new Uint8Array(n),queue=new Int32Array(n);
  let changed=0;
  for(let i=0;i<n;i++){
    const j=4*i;
    if(Math.max(Math.abs(a[j]-b[j]),Math.abs(a[j+1]-b[j+1]),Math.abs(a[j+2]-b[j+2]))>threshold){mask[i]=1;changed++;}
  }
  const regions=[];
  for(let i=0;i<n;i++){
    if(!mask[i])continue;
    let tail=1,head=0,x0=w,y0=h,x1=0,y1=0;
    queue[0]=i;mask[i]=0;
    while(head<tail){
      const p=queue[head++],x=p%w,y=Math.floor(p/w);
      x0=Math.min(x0,x);y0=Math.min(y0,y);x1=Math.max(x1,x);y1=Math.max(y1,y);
      const push=q=>{if(mask[q]){mask[q]=0;queue[tail++]=q;}};
      if(x>0)push(p-1);if(x<w-1)push(p+1);if(y>0)push(p-w);if(y<h-1)push(p+w);
    }
    if(tail>=minPixels)regions.push({x:x0,y:y0,width:x1-x0+1,height:y1-y0+1,changed_pixels:tail});
  }
  regions.sort((a,b)=>b.changed_pixels-a.changed_pixels||a.y-b.y||a.x-b.x);
  return {changed_fraction:changed/n,regions};
}
function intersection(a,b){
  return Math.max(0,Math.min(a.x+a.width,b.x+b.width)-Math.max(a.x,b.x))*Math.max(0,Math.min(a.y+a.height,b.y+b.height)-Math.max(a.y,b.y));
}
function findings(elements,w,h){
  const out=[],ordered=[...elements].sort((a,b)=>a.key<b.key?-1:a.key>b.key?1:0),vp={x:0,y:0,width:w,height:h};
  if(new Set(ordered.map(e=>e.key)).size!==ordered.length)throw Error("Duplicate element key");
  for(const e of ordered){
    const b=e.box;
    if(![b.x,b.y,b.width,b.height].every(Number.isFinite)||b.width<=0||b.height<=0)throw Error("Invalid element box");
    const score=1-intersection(b,vp)/(b.width*b.height);
    if(score>=.1)out.push({kind:"off_viewport",keys:[e.key],score,boxes:[b]});
  }
  for(let i=0;i<ordered.length;i++)for(let j=i+1;j<ordered.length;j++){
    const a=ordered[i],b=ordered[j];
    if((a.group??"default")!==(b.group??"default")||a.allow_overlap||b.allow_overlap)continue;
    const score=intersection(a.box,b.box)/Math.min(a.box.width*a.box.height,b.box.width*b.box.height);
    if(score>=.1)out.push({kind:"peer_overlap",keys:[a.key,b.key],score,boxes:[a.box,b.box]});
  }
  return out;
}
function triage(a,b,w,h,prior,current,threshold=24,minPixels=12){
  const visual=analyze(a,b,w,h,threshold,minPixels);
  const scope=es=>JSON.stringify(es.map(e=>[e.key,e.group??"default",Boolean(e.allow_overlap)]).sort((a,b)=>a[0]<b[0]?-1:a[0]>b[0]?1:0));
  if(!prior?.length||!current?.length||scope(prior)!==scope(current))return {...visual,status:"review",findings:[],reason:"Missing comparable geometry"};
  const previous=new Map(findings(prior,w,h).map(f=>[JSON.stringify([f.kind,f.keys]),f.score]));
  const next=findings(current,w,h).filter(f=>{const v=previous.get(JSON.stringify([f.kind,f.keys]));return v===undefined||f.score>v+.05;});
  const supported=next.filter(f=>f.boxes.some(b=>visual.regions.some(r=>intersection(b,r)>0)));
  if(supported.length)return {...visual,status:"suspected_defect",findings:supported,reason:"New or worsened geometry violation intersects visual change"};
  if(next.length||visual.changed_fraction>0)return {...visual,status:"review",findings:next,reason:"Uncorroborated geometry or visual change"};
  return {...visual,status:"no_detected_regression",findings:[],reason:"No qualifying changes or geometry regressions"};
}
function heatmap(a,b,w,h,threshold=24){
  check(w,h,a,b);
  if(!Number.isInteger(threshold)||threshold<0||threshold>255)throw Error("Invalid threshold");
  const output=new Uint8ClampedArray(a.length);
  for(let j=0;j<a.length;j+=4){
    const d=Math.max(Math.abs(a[j]-b[j]),Math.abs(a[j+1]-b[j+1]),Math.abs(a[j+2]-b[j+2]));
    if(d>threshold){output[j]=255;output[j+1]=Math.round(190*(1-d/255));output[j+2]=25;}
    else {const gray=Math.round((b[j]+b[j+1]+b[j+2])/3*.35+140);output[j]=output[j+1]=output[j+2]=gray;}
    output[j+3]=255;
  }
  return output;
}
const api={analyze,triage,heatmap};
if(typeof module!=="undefined"&&module.exports)module.exports=api;else root.PixelGuard=api;
})(typeof globalThis!=="undefined"?globalThis:this);
