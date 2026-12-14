// Render actual GLBs using the offline viewer. The sheet keeps the same camera angle per column.
import {chromium} from "playwright-core";
import {fileURLToPath} from "node:url";
import {tmpdir} from "node:os";
import {join} from "node:path";
const browser=await chromium.launch({channel:"msedge",args:["--enable-unsafe-swiftshader","--use-angle=swiftshader"]});
try{
  const p=await browser.newPage({viewport:{width:1520,height:860}});
  p.on("pageerror",e=>console.error(e));
  const rows=[];
  for(const id of ["scout","gunship","assault","lifter"]){
    await p.goto(new URL("./index.html?class="+id,import.meta.url).href);
    await p.waitForSelector(".slot");
    const shots=[];
    for(const choice of [0,1,2,3,4]){
      if(choice<4){
        const option=p.locator('[aria-label="Build preset"] optgroup[label=Factory] option').nth(choice);
        await p.selectOption('[aria-label="Build preset"]',await option.getAttribute("value"));
      }else for(const [i,part] of [[0,2],[1,0],[3,1],[4,0],[7,1]]){
        await p.locator(".slot").nth(i).click();
        await p.locator(".option").nth(part).click();
      }
      const title=choice===4?"Mixed / "+id:await p.locator("h1").textContent();
      const capture=async(view,mode)=>{
        await p.selectOption('[aria-label="Review shading mode"]',mode);
        await p.click('[data-view="'+view+'"]');
        return p.locator("#viewport canvas").evaluate(async el=>{
          await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)));
          return el.toDataURL();
        });
      };
      const color=await capture("Orbit","livery");
      if(choice===3)await p.screenshot({path:join(tmpdir(),"hangar-v922-"+id+".jpg"),quality:92});
      const side=await capture("Side","silhouette");
      shots.push({title,color,side});
    }
    rows.push(shots);
    console.log(id,shots.map(s=>s.title));
  }
  const sheet=await browser.newPage({viewport:{width:2110,height:940}});
  for(const key of ["color","side"]){
    const card=({title,...imgs})=>'<section><img src="'+imgs[key]+'"><b>'+title+'</b></section>';
    await sheet.setContent(`<style>
      *{box-sizing:border-box}body{margin:0;padding:22px 28px 28px;background:#020806;color:#ccffea;font:17px Consolas}
      header{display:flex;justify-content:space-between;color:#00ff94;margin-bottom:20px;font:600 23px Segoe UI}
      main{display:grid;grid-template-columns:repeat(5,1fr);gap:10px}h2{font:16px Consolas;letter-spacing:2px;margin:0}
      section{position:relative;height:285px;overflow:hidden;background:radial-gradient(#344740,#101c1b);border:1px solid #214838}
      img{width:100%;height:100%;object-fit:cover}b{position:absolute;bottom:0;left:0;color:#ccffea;background:#051c12;padding:4px 10px;font-weight:400;text-transform:uppercase}
    </style><header>HANGAR//SYS &nbsp; 9.2.2 <span>CHASSIS CLASSES</span></header>
    <main><h2>ARCUS AERODYNE</h2><h2>SWITCHYARD FLIGHT WORKS</h2><h2>CORVID HEAVY INDUSTRIES</h2><h2>VANTA DYNAMICS</h2><h2>MIXED ASSEMBLY</h2>${rows.flat().map(card).join("")}</main>`);
    await sheet.screenshot({path:fileURLToPath(new URL(key==="color"?"Lineup.jpg":"Silhouettes.jpg",import.meta.url)),quality:93,fullPage:true});
  }
}finally{await browser.close()}

