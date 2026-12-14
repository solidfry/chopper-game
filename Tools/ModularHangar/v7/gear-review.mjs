// Low-angle comparison of the running gear with factory and swapped parts.
import {chromium} from 'playwright-core';
import {fileURLToPath} from 'node:url';
import {join} from 'node:path';
import {tmpdir} from 'node:os';
const browser=await chromium.launch({channel:'msedge',args:['--enable-unsafe-swiftshader','--use-angle=swiftshader']});
try{
  const page=await browser.newPage({viewport:{width:1720,height:970}});
  page.on('pageerror',err=>console.error(err));
  const cards=[];
  for(const id of ['assault','lifter']){
    await page.goto(new URL('./index.html?class='+id,import.meta.url).href);
    const bar=page.locator('[aria-label="Build preset"]');
    for(const i of [0,1]){
      await bar.selectOption(String(i));
      const title=await page.locator('#title').textContent();
      await page.locator('.slot').last().click();
      const canvas=page.locator('#viewport canvas');
      const {x,y,width,height}=await canvas.boundingBox();
      const cx=x+width/2, cy=y+height/2;
      await page.mouse.move(cx,cy);
      await page.mouse.down();
      await page.mouse.move(cx-width*.03,cy-height*.08,{steps:5});
      await page.mouse.up();
      for(const j of [0,1]){
        await page.locator('.option').nth(j).click();
        const gear=await page.locator('.slot strong').last().textContent();
        const url=await canvas.evaluate(async el=>{
          await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
          return el.toDataURL();
        });
        cards.push('<section><strong>'+title+' &nbsp; / &nbsp; '+gear+'</strong><img src="'+url+'"></section>');
      }
    }
  }
  const sheet=await browser.newPage({viewport:{width:1540,height:900}});
  await sheet.setContent(`<style>
  *{box-sizing:border-box}body{margin:0;background:#020806;padding:18px;color:#ccffea;font:18px Consolas}
  main{display:grid;grid-template-columns:repeat(2,1fr);gap:10px}section{height:348px;overflow:hidden;position:relative;background:radial-gradient(#344740,#101c1b);border:1px solid #214838}
  img{width:100%;position:absolute;top:50%;transform:translateY(-55%)}strong{background:#051c12;color:#ccffea;position:absolute;top:0;left:0;padding:5px 10px;z-index:1;text-transform:uppercase;font:15px Consolas}
  h2{margin:0 0 10px;color:#00ff94;font:600 20px Segoe UI}
  </style><main><h2>ARCUS AERODYNE &nbsp; / &nbsp; GEAR</h2><h2>SWITCHYARD FLIGHT WORKS &nbsp; / &nbsp; GEAR</h2>${cards.join("")}</main>`);
  await sheet.screenshot({path:process.argv.includes('--temp')?join(tmpdir(),'gunship-v7-before.jpg'):fileURLToPath(new URL('Gear.jpg',import.meta.url)),quality:94,fullPage:true});
}finally{await browser.close()}

