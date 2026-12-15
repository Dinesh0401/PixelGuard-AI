"use strict";
const $=id=>document.getElementById(id);
let last=null,session=null;
function rect(x,y,width,height){return {x,y,width,height};}
function fixture(canvas,kind){
  canvas.width=320;canvas.height=200;
  const ctx=canvas.getContext("2d");
  ctx.fillStyle="#f1f5f9";ctx.fillRect(0,0,320,200);
  ctx.fillStyle="#182c48";ctx.fillRect(0,0,320,32);
  ctx.fillStyle="white";ctx.font="14px system-ui";ctx.fillText("Checkout",12,21);
  ctx.fillStyle="white";ctx.fillRect(12,44,296,140);
  ctx.fillStyle="#15243b";ctx.font="18px system-ui";ctx.fillText("Review your order",24,75);
  const a=rect(24,105,115,36),b=rect(kind==="overlap"?95:kind==="offscreen"?270:158,105,115,36);
  for(const [box,label,color] of [[a,"Continue","#1649a3"],[b,"Save cart",kind==="color"?"#814a1b":"#1649a3"]]){
    ctx.fillStyle=color;ctx.fillRect(box.x,box.y,box.width,box.height);
    ctx.fillStyle="white";ctx.font="13px system-ui";ctx.fillText(label,box.x+12,box.y+23);
  }
  return [{key:"continue",group:"actions",box:a},{key:"save",group:"actions",box:b}];
}
function pixels(c){return c.getContext("2d").getImageData(0,0,c.width,c.height).data;}
function evaluate(prior,current,source){
  session={prior,current,source};
  const threshold=Number($("threshold").value);
  const a=$("before"),b=$("after"),c=$("overlay");
  const start=performance.now();
  last={...PixelGuard.triage(pixels(a),pixels(b),a.width,a.height,prior,current,threshold),source,threshold,min_pixels:12,width:a.width,height:a.height,analysis_ms:performance.now()-start};
  renderView();
  $("status").textContent=last.status.replaceAll("_"," ");
  $("fraction").textContent=(last.changed_fraction*100).toFixed(2)+"%";
  $("latency").textContent=last.analysis_ms.toFixed(2)+" ms";
  $("reason").textContent=last.reason;
  $("evidence").textContent=JSON.stringify({findings:last.findings,regions:last.regions.slice(0,20),total_regions:last.regions.length},null,2);
  $("export").disabled=false;
}
function renderView(){
  const mode=$("view").value;
  $("wipeControl").hidden=mode!=="wipe";
  if(!last)return;
  const a=$("before"),b=$("after"),c=$("overlay");
  c.width=b.width;c.height=b.height;
  const ctx=c.getContext("2d");
  if(mode==="heatmap"){
    const data=PixelGuard.heatmap(pixels(a),pixels(b),a.width,a.height,last.threshold);
    ctx.putImageData(new ImageData(data,a.width,a.height),0,0);
  }else if(mode==="wipe"){
    ctx.drawImage(b,0,0);
    const x=Math.round(a.width*Number($("wipe").value)/100);
    if(x>0)ctx.drawImage(a,0,0,x,a.height,0,0,x,a.height);
    if(x>0&&x<a.width){ctx.fillStyle="#111827";ctx.fillRect(x,0,2,a.height);}
  }else{
    ctx.drawImage(b,0,0);ctx.strokeStyle="#dc2626";ctx.lineWidth=Math.max(2,b.width/400);
    for(const r of last.regions)ctx.strokeRect(r.x,r.y,r.width,r.height);
  }
}
function invalidate(){
  last=null;session=null;
  $("export").disabled=true;
  for(const id of ["status","fraction","latency"])$(id).textContent="—";
  $("reason").textContent="Run an analysis to generate a new report.";
  $("evidence").textContent="";
  for(const id of ["before","after","overlay"]){const c=$(id);c.getContext("2d").clearRect(0,0,c.width,c.height);}
}
function run(){
  invalidate();
  $("error").textContent="";
  evaluate(fixture($("before"),"clean"),fixture($("after"),$("scenario").value),"controlled_drawn_fixture");
}
async function decode(file){
  if(!file||!["image/png","image/jpeg","image/webp"].includes(file.type)||file.size>12*1024*1024)throw Error("Choose a PNG, JPEG or WebP file up to 12 MB.");
  const image=await createImageBitmap(file);
  if(image.width>1920||image.height>1080||image.width<1||image.height<1){image.close();throw Error("Images must fit within 1920 × 1080.");}
  return image;
}
$("run").addEventListener("click",run);
$("view").addEventListener("change",renderView);
$("wipe").addEventListener("input",renderView);
$("threshold").addEventListener("input",()=>{
  $("thresholdValue").textContent=$("threshold").value;
});
$("threshold").addEventListener("change",()=>{
  if(session)evaluate(session.prior,session.current,session.source);
});
for(const id of ["scenario","fileA","fileB"])$(id).addEventListener("change",invalidate);
$("compare").addEventListener("click",async()=>{
  let a,b;
  invalidate();
  for(const id of ["scenario","fileA","fileB","threshold"])$(id).disabled=true;
  $("compare").disabled=true;$("run").disabled=true;$("error").textContent="";
  try{
    a=await decode($("fileA").files[0]);b=await decode($("fileB").files[0]);
    if(a.width!==b.width||a.height!==b.height)throw Error("Images must have identical dimensions.");
    for(const [canvas,image] of [[$("before"),a],[$("after"),b]]){
      canvas.width=image.width;canvas.height=image.height;
      const ctx=canvas.getContext("2d");ctx.fillStyle="white";ctx.fillRect(0,0,canvas.width,canvas.height);ctx.drawImage(image,0,0);
    }
    evaluate(null,null,"local_images_without_geometry");
  }catch(e){invalidate();$("error").textContent=e.message;}
  finally{if(a)a.close();if(b)b.close();$("compare").disabled=false;$("run").disabled=false;for(const id of ["scenario","fileA","fileB"])$(id).disabled=false;}
});
$("export").addEventListener("click",()=>{
  if(!last)return;
  const url=URL.createObjectURL(new Blob([JSON.stringify(last,null,2)],{type:"application/json"}));
  const link=document.createElement("a");link.href=url;link.download="pixelguard-report.json";link.click();
  setTimeout(()=>URL.revokeObjectURL(url),1000);
});
run();
