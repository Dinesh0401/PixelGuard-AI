const test=require("node:test");
const assert=require("node:assert/strict");
const {analyze,triage}=require("../site/engine.js");
const w=20,h=20;
const image=()=>new Uint8ClampedArray(w*h*4).fill(255);
const paint=(a,x,y,width,height)=>{for(let j=y;j<y+height;j++)for(let i=x;i<x+width;i++)a[(j*w+i)*4]=0;return a;};
const el=(key,x)=>({key,group:"g",box:{x,y:2,width:6,height:6}});
test("threshold, components and counts",()=>{
 const a=image(),b=paint(image(),2,2,4,3);
 const r=analyze(a,b,w,h);
 assert.equal(r.changed_fraction,12/400);
 assert.deepEqual(r.regions,[{x:2,y:2,width:4,height:3,changed_pixels:12}]);
 assert.equal(analyze(a,b,w,h,255).regions.length,0);
 assert.throws(()=>analyze(a,b,19,20));
});
test("geometry corroboration and abstention",()=>{
 const a=image(),b=paint(image(),4,2,6,6);
 const p=[el("a",0),el("b",10)],c=[el("a",0),el("b",4)];
 assert.equal(triage(a,b,w,h,p,c).status,"suspected_defect");
 assert.equal(triage(a,b,w,h,p,p).status,"review");
 assert.equal(triage(a,a,w,h,p,p).status,"no_detected_regression");
 assert.equal(triage(a,a,w,h,null,null).status,"review");
 assert.equal(triage(a,a,w,h,p,c).status,"review");
});

test("empty geometry, policy drift and sparse differences require review",()=>{
 const a=image(),p=[el("a",0),el("b",10)];
 assert.equal(triage(a,a,w,h,[],[]).status,"review");
 assert.equal(triage(a,a,w,h,p,p.map(e=>({...e,group:"other"}))).status,"review");
 assert.equal(triage(a,a,w,h,p,p.map(e=>({...e,allow_overlap:true}))).status,"review");
 const b=paint(image(),1,1,1,1);
 assert.equal(triage(a,b,w,h,p,p).status,"review");
});

test("heatmap and adjustable threshold",()=>{
 const a=image(),b=image();b[0]=225;
 const api=require("../site/engine.js");
 assert.equal(api.analyze(a,b,w,h,20,1).regions.length,1);
 assert.equal(api.analyze(a,b,w,h,30,1).regions.length,0);
 const heat=api.heatmap(a,b,w,h,20);
 assert.equal(heat[0],255);
 assert.equal(heat[2],25);
 assert.equal(heat[3],255);
 assert.equal(heat[4],heat[5]);
 assert.throws(()=>api.heatmap(a,b,w,h,256));
});
