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
   await p.goto(new URL((old?"../v9.5/":"./")+"index.html?class="+id,import.meta.url).href);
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
 const wide=mode==="mixed";
 const render=async (view,cut)=>{
   await p.click('[data-view="'+(view==="Rear"?"Side":view)+'"]');
   if(view==="Rear"){
     const {x,y,width:w,height:h}=await p.locator("#viewport canvas").boundingBox();
     await p.mouse.move(x+w*.57,y+h*.53);
     await p.mouse.down();
     await p.mouse.move(x+w*.57-h*.137,y+h*.53+h*.033,{steps:3});
     await p.mouse.up();
   }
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
 const compare=mode==="detail";
 const wire=mode==="wire";
 const mixed=mode==="mixed";
 const gear=mode==="gear";
 const trim=mode==="trim";
 for(const [id,j] of [["scout",1],["gunship",1],["assault",1],["lifter",1]]){
   for(const old of (compare?[true,false]:[false])){
     await open(id,old);
     let name=await factory(j);
     await p.locator(".slot").nth(3).click();
     const label=await p.locator(".slot strong").nth(3).textContent();
     if(wire){
        await p.selectOption('[aria-label="Review shading mode"]',"wire");
        await p.waitForSelector('#viewport[data-wires=ready]');
     }
     if(gear){
       for(const k of [1,id==="gunship"?4:2]){
         await p.locator(".slot").nth(7).click();
         await p.locator(".option").nth(k).click();
         const under=await p.locator(".slot strong").nth(7).textContent();
         images.push([name+" / "+under,await render("Side",[.666,.532,.651])]);
       }
     }else if(trim){
       for(const style of ["sport","utility"]){
         await p.click("#livery-open");
         await p.selectOption("[data-trim]",style);
         await p.click("[data-close]");
         images.push([name+" / "+style,await render("Rear",[.683,id==="lifter"?.48:.524,.596])]);
       }
     }else if(mixed){
       for(const k of [0,1,2,3]){
         await factory(k);
         await p.locator(".slot").nth(3).click();
         await p.locator(".option").nth(j).click();
         const host=await p.locator(".slot strong").nth(0).textContent();
         images.push([host+" / "+label,await render("Orbit")]);
       }
     }else{
       const side=id==="lifter"?[.72,.45,.553]:[.703,.466,.58];
       for(const [view,cut] of (compare?[["Side",side]]:[["Rear",[.683,id==="lifter"?.48:id==="assault"?.504:.527,.573]],["Top",[.69,.50,.602]]])){
         images.push([name+" / "+label+(compare?"":" / "+view),await render(view,cut)]);
       }
     }
   }
 }
 await sheet(gear?"Gear":trim?"Trim":compare?"Tails":wire?"Wire":mixed?"Swaps":"Plan","SWITCHYARD    /    "+mode.toUpperCase(),
             gear?["Switchyard","Corvid"]:trim?["Sport","Utility"]:compare?["V9.5","V9.6"]:mixed?["Arcus","Switchyard","Corvid","Vanta"]:["Rear quarter","Plan"],images,mixed?2160:1960);
 assert.deepEqual(errors,[]);
}finally{await browser.close()}
