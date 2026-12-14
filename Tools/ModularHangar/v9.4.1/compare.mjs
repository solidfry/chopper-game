// Capture the actual offline viewer for each release. Run from this folder.
import {chromium} from "playwright-core";
import assert from "node:assert/strict";

const browser=await chromium.launch({channel:"msedge",args:["--enable-unsafe-swiftshader","--use-angle=swiftshader"]});
try{
 const p=await browser.newPage({viewport:{width:1520,height:860}});
 const errors=[];
 p.on("pageerror",e=>errors.push(e));
 p.on("console",e=>{if(e.type()==="error")errors.push(e.text())});
 const open=async (id,old=false)=>{
   await p.goto(new URL((old?"../v9.4/":"./")+"index.html?class="+id,import.meta.url).href);
   await p.waitForSelector(".slot");
 };
 async function factory(index){
   const option=p.locator('[aria-label="Build preset"] optgroup[label=Factory] option').nth(index);
   await p.selectOption('[aria-label="Build preset"]',await option.getAttribute("value"));
   return p.locator("#title").textContent();
 }
 async function sheet(out,title,labels,images,width=1480){
   const s=await browser.newPage({viewport:{width,height:900}});
   await s.setContent(`<style>
   *{box-sizing:border-box}body{margin:0;padding:22px 26px 26px;background:#030b09;color:#dcfff0;font:16px Consolas}
   h1{margin:0 0 20px;font:600 23px Segoe UI;color:#00ff94;letter-spacing:.05em}
   main{display:grid;grid-template-columns:repeat(${labels.length},1fr);gap:10px}
   header{text-transform:uppercase;letter-spacing:.14em;color:#8afed1;background:#10261f;padding:9px;text-align:center}
   section{position:relative;aspect-ratio:${wide||mode==="scale"?1.78:2.08};overflow:hidden;background:radial-gradient(#24362f,#0f1a19);border:1px solid #254f41}
   img{width:100%;height:100%;object-fit:${wide||mode==="scale"?"contain":"cover"}}b{position:absolute;bottom:0;left:0;background:#001b13e6;padding:5px 10px;text-transform:uppercase;font:14px Consolas;letter-spacing:.06em}
   </style><h1>HANGAR//SYS &nbsp; / &nbsp; ${title}</h1><main>${labels.map(x=>'<header>'+x+'</header>').join('')}${images.map(([name,url])=>'<section><img src="'+url+'"><b>'+name+'</b></section>').join('')}</main>`);
   await s.screenshot({path:out+".jpg",quality:94,fullPage:true});
   await s.close();
 }
 const mode=process.argv[2]||"detail";
 const wide=false;
 const render=async (view,cut)=>{
   await p.click('[data-view="'+view+'"]');
   return p.locator("#viewport canvas").evaluate(async (el,cut)=>{
     await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)));
     if(!cut)return el.toDataURL();
     const dst=document.createElement("canvas");
     dst.width=1040;dst.height=500;
     const [cx,cy,f]=cut;
     const w=el.width*f,h=w*500/1040;
     dst.getContext("2d").drawImage(el,cx*el.width-w/2,cy*el.height-h/2,w,h,0,0,1040,500);
     return dst.toDataURL();
   },cut);
 };
 const images=[];
 const detail=mode==="repair";
 for(const [id,wire] of (detail?[["gunship",true],["gunship",false],["assault",false],["assault",true]]:[["gunship",false],["scout",false],["assault",false],["lifter",false]])){
   for(const old of [true,false]){
     await open(id,old);
     await p.addStyleTag({content:"#viewport{position:fixed!important;inset:0!important;width:2710px!important;height:1510px!important;pointer-events:none!important}"});
     const name=await factory(detail&&id==="assault"?2:0);
     if(wire){
        await p.locator(".slot").nth(2).click();
        await p.selectOption('[aria-label="Review shading mode"]',"wire");
        await p.waitForSelector('#viewport[data-wires=ready]');
     }
     const cut={gunship:[.452,.484,.37],scout:[.449,.483,.37],assault:[.452,.477,.385],lifter:[.456,.482,.395]};
     const crop=detail?(id==="gunship"?[.489,.574,.216]:[.479,.56,.247]):cut[id];
     images.push([name+(wire?" / WIRE":""),await render("Side",crop)]);
   }
 }
 await sheet(detail?"Repairs":"Arcus",detail?"LANCE + ASSAULT   /   FIT":"ARCUS   /   SIDE PANELS",["V9.4","V9.4.1"],images,2090);
 assert.deepEqual(errors,[]);
}finally{await browser.close()}
