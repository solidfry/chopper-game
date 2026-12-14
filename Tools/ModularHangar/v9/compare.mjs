// Capture the actual offline viewer for each release. Run from this folder.
import {chromium} from "playwright-core";
import assert from "node:assert/strict";

const browser=await chromium.launch({channel:"msedge",args:["--enable-unsafe-swiftshader","--use-angle=swiftshader"]});
try{
 const p=await browser.newPage({viewport:{width:1520,height:860}});
 const errors=[];
 p.on("pageerror",e=>errors.push(e));
 const open=async (id,old=false)=>{
   await p.goto(new URL((old?"../v8.5/":"./")+"index.html?class="+id,import.meta.url).href);
   await p.waitForSelector(".slot");
 };
 async function factory(index){
   await p.selectOption('[aria-label="Build preset"]',String(index));
   return p.locator("#title").textContent();
 }
 async function shot(rear=false,top=false){
   await p.click(top?'[data-view="Top"]':'[data-view="Side"]');
   const canvas=p.locator("#viewport canvas");
   if(rear){
     const {x,y,width,height}=await canvas.boundingBox();
     await p.mouse.move(x+width*.6,y+height*.48);
     await p.mouse.down();
     await p.mouse.move(x+width*.6-height*.119,y+height*.534,{steps:5});
     await p.mouse.up();
   }
   return canvas.evaluate(async el=>{
     await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)));
     return el.toDataURL("image/png");
   });
 }
 async function sheet(out,title,labels,images,width=1480){
   const s=await browser.newPage({viewport:{width,height:900}});
   await s.setContent(`<style>
   *{box-sizing:border-box}body{margin:0;padding:22px 26px 26px;background:#030b09;color:#dcfff0;font:16px Consolas}
   h1{margin:0 0 20px;font:600 23px Segoe UI;color:#00ff94;letter-spacing:.05em}
   main{display:grid;grid-template-columns:repeat(${labels.length},1fr);gap:10px}
   header{text-transform:uppercase;letter-spacing:.14em;color:#8afed1;background:#10261f;padding:9px;text-align:center}
   section{position:relative;aspect-ratio:${process.argv.includes("wire")||process.argv.includes("highfin")?1.62:2.12};overflow:hidden;background:radial-gradient(#24362f,#0f1a19);border:1px solid #254f41}
   img{width:100%;height:100%;object-fit:${(process.argv.includes("top")||process.argv.includes("wire")||process.argv.includes("highfin"))?"contain":"cover"}}b{position:absolute;bottom:0;left:0;background:#001b13e6;padding:5px 10px;text-transform:uppercase;font:14px Consolas;letter-spacing:.06em}
   </style><h1>HANGAR//SYS &nbsp; / &nbsp; ${title}</h1><main>${labels.map(x=>'<header>'+x+'</header>').join('')}${images.map(([name,url])=>'<section><img src="'+url+'"><b>'+name+'</b></section>').join('')}</main>`);
   await s.screenshot({path:out+".jpg",quality:94,fullPage:true});
   await s.close();
 }
 if(process.argv.includes("mix")){
   await open("assault");
   const images=[];
   for(const i of [0,1,2,3]){
     const title=await factory(i);
     for(const j of [0,1,2,3]){
       await p.locator(".slot").nth(1).click();
       await p.locator(".option").nth(j).click();
       images.push([title+" core",await shot()]);
     }
   }
   await sheet("Cabins","ASSAULT   /   COCKPIT FIT",["Arcus cab","Switchyard cab","Corvid cab","Vanta cab"],images,2120);
 }else if(process.argv.includes("joint")||process.argv.includes("detail")){
   const detail=process.argv.includes("detail");
   const images=[];
   for(const old of [true,false]){
     await open('assault',old);
     const choices=detail?[3,1,0,2]:["Side","Orbit","Top"];
     for(const [i,pick] of choices.entries()){
       const title=await factory(detail?pick:3);
       const view=detail?"Orbit":pick;
       await p.click('[data-view="'+view+'"]');
       const data=await p.locator("#viewport canvas").evaluate(async (el,view)=>{
         await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)));
         const dst=document.createElement("canvas");
         dst.width=900;dst.height=448;
         const w=el.width*(view==="Side"?.53:view==="Top"?.436:.582),h=w*448/900;
         dst.getContext("2d").drawImage(el,el.width*(view==="Side"?.321:view==="Top"?.382:.351)-w/2,el.height*.506-h/2,w,h,0,0,900,448);
         return dst.toDataURL();
       },view);
       images[2*i+(old?0:1)]=[title+" / "+view,data];
     }
   }
   await sheet(detail?"Detail":"Citadel",detail?"ASSAULT CLASS   /   DETAIL":"CITADEL   /   COCKPIT JOINT",["V8.5","V9"],images,1660);
 }else if(process.argv.includes("wire")){
   const images=[];
   for(const [id,choice] of [["scout",3],["gunship",5],["assault",2],["lifter",3]]){
     await open(id);
     const title=await factory(choice);
     await p.selectOption('[aria-label="Review shading mode"]',"wire");
     await p.waitForSelector('#viewport[data-wires="ready"]');
     await p.locator(".slot").nth(3).click();
     images.push([title+" / Tail",await shot()]);
     await p.locator(".slot").nth(0).click();
     await p.click("#explode");
     await p.waitForFunction(()=>document.querySelector("#explode").getAttribute("aria-pressed")==="true");
     await p.evaluate(()=>new Promise(resolve=>{
       let i=0;
       const frame=()=>++i<36?requestAnimationFrame(frame):resolve();
       requestAnimationFrame(frame);
     }));
     images.push([title+" / Chassis",await shot(true)]);
   }
   await sheet("Wireframe","FEATURE LINES   /   SELECTED PART IN AMBER",["Assembled","Exploded"],images);
 }else if(process.argv.includes("highfin")){
   const builds=[],trims=[];
   await open("assault");
   for(const i of [2,0,1,3]){
     const title=await factory(i);
     if(i!==2){
       await p.locator(".slot").nth(3).click();
       const option=p.locator(".option").nth(2);
       assert.match(await option.textContent(),/high fin/i);
       await option.click();
     }
     builds.push([title,await shot()],[title,await shot(true)]);
     for(const trim of ["factory","sport","utility"]){
       await p.click("#livery-open");
       await p.selectOption("[data-trim]",trim);
       await p.click("[data-close]");
       trims.push([title,await shot(true)]);
     }
   }
   await sheet("HighFin","CORVID HIGH FIN   /   M3",["Side","Rear three-quarter"],builds);
   await sheet("Trims","HIGH FIN   /   TRIM FIT",["Factory","Sport","Utility"],trims,1872);
 }else{
   const focus=process.argv.includes("focus");
   const top=process.argv.includes("top");
   const rows=focus?[["scout",3],["gunship",5],["assault",2],["assault",1],["lifter",3]]:
     [["assault",3],["assault",0],["gunship",4],["gunship",1],["gunship",0],["scout",2],["scout",0]];
   const images=[];
   for(const old of [true,false]){
     let current;
     for(const [i,[id,choice]] of rows.entries()){
       if(id!==current){await open(id,old);current=id}
       const title=await factory(choice);
       images[2*i+(old?0:1)]=[title,await shot(false,top)];
     }
   }
   await sheet((focus?"Profiles":"Fleet")+(top?"Top":""),"TAIL STUDIES   /   "+(top?"TOP":"SIDE"),["V8.5","V9"],images,1350);
 }
 assert.deepEqual(errors,[]);
}finally{await browser.close()}

