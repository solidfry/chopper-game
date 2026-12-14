// Capture the actual offline viewer for each release. Run from this folder.
import {chromium} from "playwright-core";
import assert from "node:assert/strict";

const browser=await chromium.launch({channel:"msedge",args:["--enable-unsafe-swiftshader","--use-angle=swiftshader"]});
try{
 const p=await browser.newPage({viewport:{width:1520,height:860}});
 const errors=[];
 p.on("pageerror",e=>errors.push(e));
 const open=async (id,old=false)=>{
   await p.goto(new URL((old?"../v9.2/":"./")+"index.html?class="+id,import.meta.url).href);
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
   section{position:relative;aspect-ratio:${wide?1.78:2.08};overflow:hidden;background:radial-gradient(#24362f,#0f1a19);border:1px solid #254f41}
   img{width:100%;height:100%;object-fit:${wide?"contain":"cover"}}b{position:absolute;bottom:0;left:0;background:#001b13e6;padding:5px 10px;text-transform:uppercase;font:14px Consolas;letter-spacing:.06em}
   </style><h1>HANGAR//SYS &nbsp; / &nbsp; ${title}</h1><main>${labels.map(x=>'<header>'+x+'</header>').join('')}${images.map(([name,url])=>'<section><img src="'+url+'"><b>'+name+'</b></section>').join('')}</main>`);
   await s.screenshot({path:out+".jpg",quality:94,fullPage:true});
   await s.close();
 }
 const mode=process.argv[2]||"detail";
 const wide=["wire","mix"].includes(mode);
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
 const classes=['assault','gunship'],images=[];
 if(wide){
   for(const id of classes){
     await open(id);
     if(mode==="wire"){
       await p.selectOption('[aria-label="Review shading mode"]',"wire");
       await p.waitForSelector('#viewport[data-wires=ready]');
     }
     for(const [slot,label] of [[0,"core"],[1,"cab"]]){
       await factory(2);
       for(const j of [2,1,3,0]){
         await p.locator(".slot").nth(slot).click();
         await p.locator(".option").nth(j).click();
         if(mode==="wire")await p.waitForSelector('#viewport[data-wires=ready]');
         images.push([id+" / "+label+" swap",await render("Orbit")]);
       }
     }
   }
   await sheet(mode==="wire"?"Wireframe":"Cabins","CORVID   /   "+mode.toUpperCase(),["Corvid","Switchyard","Vanta","Arcus"],images,2160);
 }else{
   for(const id of classes){
     for(const old of [true,false]){
       await open(id,old);
       const title=await factory(2);
       assert.equal(title.toLowerCase(),id);
       const col=old?0:1,row=classes.indexOf(id)*4;
       images[row+col]=[title+" / Profile",await render("Side",[.382,.514,.696])];
       images[row+col+2]=[title+" / Perspective",await render("Orbit",[.374,.566,.665])];
     }
   }
   await sheet("Detail","CORVID   /   AIRFRAME REVIEW",["V9.2","V9.2.1"],images,1820);
 }
 assert.deepEqual(errors,[]);
}finally{await browser.close()}
