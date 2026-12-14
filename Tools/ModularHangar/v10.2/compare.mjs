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
   await p.goto(new URL((old?"../v10.1/":"./")+"index.html?class="+id,import.meta.url).href);
   await p.waitForSelector(".slot");
 };
 async function factory(index){
   const group=index<4?"Factory":"Skid builds";
   const option=p.locator(`[aria-label="Build preset"] optgroup[label="${group}"] option`).nth(index%4);
   await p.selectOption('[aria-label="Build preset"]',await option.getAttribute("value"));
   return option.textContent();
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
 const wide=mode==="mixed"||mode==="silhouette";
 const render=async (view,cut)=>{
   await p.click('[data-view="'+(view==="Rear"?"Side":view)+'"]');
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
 const wear=mode==="wear",mixed=mode==="mixed";
 const before=mode==="base";
 const shade=["clay","wire","silhouette"].includes(mode)?mode:"livery";
 const views=(before||wide||wear||shade==="wire")?[["Orbit",[.416,.537,.725]]]:[["Orbit",[.416,.537,.725]],["Side",[.418,.494,.695]]];
 for (const [col,old] of (before?[true]:[true,false]).entries()){
   await open("gunship",old&&!wear&&!mixed);
   await p.addStyleTag({content:"#viewport{position:fixed!important;inset:0!important;width:1720px!important;height:1034px!important;pointer-events:none!important}"});
   let row=0;
   for(const j of [2,3,0,1,4,5]){
     let title=await factory(j);
     if(wear){
       await p.click("#livery-open");
       await p.locator("[data-wear]").fill(col?"1":"0");
       await p.click("[data-close]");
     }
     if(mixed){
       for(const k of (col?[0,5]:[1,4])){
         await p.locator(".slot").nth(k).click();
         await p.locator(".option").nth(k<2?[3,2,1,0,3,2][j]:[5,4,1,0,5,4][j]).click();
       }
       title=await p.locator(".slot strong").nth(0).textContent()+" / "+await p.locator(".slot strong").nth(1).textContent();
     }
     await p.selectOption('[aria-label="Review shading mode"]',shade);
     if(shade==="wire")await p.waitForSelector('#viewport[data-wires=ready]');
     for(const [view,cut] of views){
       images[row++*(before?1:2)+col]=[title+" / "+view,await render(view,wide?null:cut)];
     }
   }
 }
 await sheet(mode,"M2  /  "+mode.toUpperCase(),wear?["Factory fresh","100% wear"]:mixed?["Cockpit + wing swap","Core + housing swap"]:before?["V10.1"]:["V10.1","V10.2"],images,before?1080:2110);
 assert.deepEqual(errors,[]);
}finally{await browser.close()}
