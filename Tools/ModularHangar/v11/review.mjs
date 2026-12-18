// Render the complete fleet and compare the same areas of four airframes.
import {chromium} from "playwright-core";
import assert from "node:assert/strict";
import {fileURLToPath} from "node:url";
import {createHash} from "node:crypto";
import {readFileSync} from "node:fs";

import {launchHangar} from "../gpu.mjs";
const browser=await launchHangar(chromium);
const errors=[];
const v12=process.argv.includes("--v12");
const base=process.env.HANGAR_URL||import.meta.url;
const fleet=[],details=[],mixed=[];
async function sheet(file,title,columns,images,width,ratio){
  const page=await browser.newPage({viewport:{width,height:320}});
  await page.setContent(`<style>
    *{box-sizing:border-box}body{margin:0;padding:26px;background:#060f11;color:#ccfce4;font:15px Consolas}
    header{display:flex;justify-content:space-between;font:600 21px Segoe UI;letter-spacing:.06em;color:#61fac0}
    main{display:grid;grid-template-columns:repeat(${columns.length},1fr);gap:10px}
    h2{font:16px Consolas;letter-spacing:.13em;margin:18px 0 0;text-transform:uppercase}
    section{position:relative;aspect-ratio:${ratio};overflow:hidden;background:radial-gradient(#334645,#101a1e);border:1px solid #26443c}
    img{width:100%;height:100%;object-fit:contain}b{position:absolute;bottom:0;left:0;color:#ddffef;background:#031813e6;padding:5px 10px;font-weight:400;text-transform:uppercase}
  </style><header>HANGAR//SYS &nbsp; ${v12?12:11} <span>${title}</span></header>
  <main>${columns.map(s=>"<h2>"+s+"</h2>").join("")}${images.map(([name,url])=>'<section><img src="'+url+'"><b>'+name+'</b></section>').join("")}</main>`);
  await page.evaluate(()=>Promise.all([...document.images].map(x=>x.decode())));
  await page.screenshot({path:fileURLToPath(new URL((v12?"../v12/":"")+file+".jpg",import.meta.url)),quality:95,fullPage:true});
  await page.close();
}
try{
  if(process.argv.includes("--cockpits")){
    assert(v12);
    const names={scoutcab:"Corvid Scout glass",needlecab:"Vanta Needle",wispcab:"Arcus Wisp",
      turnstilecab:"Switchyard Turnstile",scoutclosed:"Corvid Scout",
      tandem:"Arcus Lance",visor:"Switchyard Third Rail",gunshipcab:"Corvid Gunship glass",
      harrowcab:"Vanta Harrow / mixed","harrowcab-joined":"Vanta Harrow / matched",gunshipclosed:"Corvid Gunship",
      assaultcab:"Corvid Assault glass",lockgatecab:"Switchyard Lockgate",aegiscab:"Arcus Aegis",
      citadelcab:"Vanta Citadel",assaultclosed:"Corvid Assault",nightfreightcab:"Switchyard Nightfreight",
      liftercab:"Corvid Lifter",cargocab:"Vanta Cargo",halocab:"Arcus Halo",lifterglass:"Corvid Lifter glass"};
    const catalog=JSON.parse(readFileSync(new URL("../v12/pilot/catalog.json",import.meta.url)));
    assert.deepEqual(Object.keys(catalog).sort(),Object.keys(names).sort());
    const check=await browser.newPage();
    const classes={};
    for(const [id,{classId,folder}] of Object.entries(catalog)){
      const prefix="pilot-"+folder.slice("pilot/".length).replace("/","-");
      const pair=["original","reloaded"].map(pass=>"data:image/jpeg;base64,"+readFileSync(
        new URL("../v12/"+prefix+pass+".jpg",import.meta.url)).toString("base64"));
      // Check the decoded, matched-camera renders. Ignore the flat studio
      // background so empty space cannot conceal a failed material reload.
      const {pixels,mae}=await check.evaluate(async urls=>{
        const [a,b]=await Promise.all(urls.map(async src=>{
          const image=new Image(); image.src=src; await image.decode();
          const ctx=new OffscreenCanvas(image.width,image.height).getContext("2d");
          ctx.drawImage(image,0,0);
          return ctx.getImageData(0,0,image.width,image.height).data;
        }));
        let pixels=0,sum=0;
        for(let j=0;j<a.length;j+=4){
          if(Math.abs(a[j]-a[0])+Math.abs(a[j+1]-a[1])+Math.abs(a[j+2]-a[2])<12)continue;
          pixels++;
          for(let k=j;k<j+3;k++)sum+=Math.abs(a[k]-b[k]);
        }
        return {pixels,mae:sum/(3*pixels)};
      },pair);
      console.log(id,pixels,mae.toFixed(3));
      assert(pixels>50000&&mae<5,id);
      (classes[classId]??=[]).push(...pair.map(data=>[names[id],data]));
    }
    await check.close();
    for(const [cls,frames] of Object.entries(classes))
      await sheet("bakes-"+cls,"V13 / "+cls.toUpperCase()+" COCKPITS",["MaterialWorks","Reloaded 2K normal"],frames,1760,1056/620);
  }else if(process.argv.includes("--finishes")){
    assert(v12);
    const frames={gunship:"Corvid Gunship",cargo:"Vanta Cargo",aegis:"Arcus Aegis",nightfreight:"Switchyard Nightfreight"};
    const shots=Object.entries(frames).flatMap(([id,label])=>["finish","paint"].flatMap(tag=>
      ["before-",""].map(p=>[label,"data:image/jpeg;base64,"+readFileSync(
        new URL("../v12/"+p+id+"-"+tag+".jpg",import.meta.url)).toString("base64")])));
    await sheet("finishes","V13 / MANUFACTURER FINISHES",["Earlier finish","Revised finish"],shots,1680,864/490);
  }else if(process.argv.includes("--freight-fit")){
    assert(v12);
    const shot=(name,file)=>[name,"data:image/jpeg;base64,"+readFileSync(new URL("../v12/"+file+".jpg",import.meta.url)).toString("base64")];
    const views={"corvid-panel":"Forward hatch","corvid-rear":"Aft hatch","corvid-pod":"Pod wall",
      "corvid-inlet":"Corvid compressor","corvid-side":"Corvid Lifter","duct-freight":"Nightfreight",
      "duct-shoulder":"Nightfreight side","duct-lockgate":"Lockgate","duct-turnstile":"Turnstile"};
    await sheet("lifter-hardware","CORVID / SWITCHYARD INLETS AND PODS",["Before","Current"],
      Object.entries(views).flatMap(([id,label])=>["before-",""].map(prefix=>shot(label,prefix+id))),1440,864/490);
    await sheet("corvid-bakes","CORVID / SURFACE NORMALS",["MaterialWorks","Baked normal"],
      ["scout","gunship","assault","lifter"].flatMap(cls=>["original","reloaded"].map(pass=>
        shot(cls,"pilot-"+(cls==="gunship"?"":cls+"-")+pass))),1710,1056/620);
  }else if(process.argv.includes("--stern")){
    assert(v12);
    const jpg=(label,file)=>[label,"data:image/jpeg;base64,"+readFileSync(new URL("../v12/"+file+".jpg",import.meta.url)).toString("base64")];
    await sheet("cargo-join","CARGO / AFT FUSELAGE",["Before","Current"],
      ["quarter","socket","cargo"].flatMap((id,i)=>["before-",""].map(prefix=>
        jpg(["Shoulders","Tail socket","Cargo tail"][i],prefix+"cargo-stern-"+id))),1730,864/490);
  }else if(process.argv.includes("--proofs")){
    assert(v12);
    const jpg=(name,path)=>[name,"data:image/jpeg;base64,"+readFileSync(new URL("../v12/"+path+".jpg",import.meta.url)).toString("base64")];
    await sheet("cargo-wall","CARGO / PRESSURE WALL",["Before","Current"],
      [0,2,3].flatMap(i=>["before-",""].map(prefix=>jpg("Cargo",prefix+"cargo-bulkhead-"+i))),1690,864/490);
    await sheet("normal-proof","GUNSHIP / SURFACE NORMALS",["MaterialWorks","Baked normal"],
      [jpg("Authoring graph","pilot-original"),jpg("2K / reloaded","pilot-reloaded")],2120,1056/620);
  }else if(process.argv.includes("--glass")){
    assert(v12);
    for(const [name,ids] of Object.entries({
      scout:["wisp","turnstile","needle","scout"],gunship:["lance","thirdrail","harrow","gunship"],
      assault:["aegis","lockgate","citadel","assault"],lifter:["halo","nightfreight","cargo","lifter"]
    })){
      const shots=ids.flatMap(id=>["before-",""].map(prefix=>[
        id,"data:image/jpeg;base64,"+readFileSync(new URL("../v12/"+prefix+id+"-glass-orbit.jpg",import.meta.url)).toString("base64")
      ]));
      await sheet("glass-"+name,name.toUpperCase()+" / GLAZING",["Before","Current"],shots,1540,864/490);
    }
  }else if(process.argv.includes("--skin-review")){
    assert(v12,"Use --v12 for the crew and wing reviews");
    for(const [file,title,view,parts] of [
      ["wing-service","WING ACCESS","panel",{halowings:"Halo",wispwings:"Wisp",harrowwings:"Harrow",aegiswings:"Aegis"}],
      ["crew-systems","CREW SENSORS","cheek",{wisp:"Wisp",needle:"Needle",harrow:"Harrow",citadel:"Citadel"}],
      ["crew-armour","PROTECTED EQUIPMENT","cheek",{turnstile:"Turnstile",nightfreight:"Nightfreight",gunship:"Gunship",assault:"Assault"}]
    ]){
      const pairs=Object.entries(parts).flatMap(([id,name])=>["before-",""].map(prefix=>{
        const path=new URL("../v12/"+prefix+id+"-"+view+".jpg",import.meta.url);
        return [name,"data:image/jpeg;base64,"+readFileSync(path).toString("base64")];
      }));
      await sheet(file,title,["Before","Current"],pairs,1540,view==="panel"?2:864/490);
    }
  }else if(process.argv.includes("--surfaces")){
    for(const [file,title,shots] of [
      ["rim-review","COCKPIT SEALS",["lance-surface","scout-surface","wisp-surface","aegis-surface"]],
      ["fit-review","HOUSINGS AND PANELS",["turnstile-surface","nightfreight-surface","aegis-join","lance-join"]]
    ]){
      const comparisons=shots.flatMap(shot=>["before-",""].map(prefix=>[
        shot.split("-")[0],"data:image/jpeg;base64,"+readFileSync(new URL(prefix+shot+".jpg",import.meta.url)).toString("base64")
      ]));
      await sheet(file,title,["Before","After"],comparisons,1794,864/490);
    }
  }else{
  const page=await browser.newPage({viewport:{width:1500,height:880}});
  page.on("pageerror",e=>errors.push(e.message));
  page.on("console",m=>{if(m.type()==="error"){errors.push(m.text());console.error(m.text().slice(0,900))}});
  async function open(id,old=false){
    const folder=v12?(old?"../v11/":"../v12/"):(old?"../v10.4/":"./");
    await page.goto(new URL(folder+"index.html?class="+id,base).href);
    await page.waitForSelector(".slot");
    await page.addStyleTag({content:"#viewport{position:fixed!important;inset:0!important;width:1560px!important;height:936px!important;pointer-events:none!important}"});
  }
  async function factory(i){
    const buttons=page.locator("[data-preset]:not(.skid)");
    if(await buttons.count()){
      await buttons.nth(i).click();
      return buttons.nth(i).textContent();
    }
    const option=page.locator('[aria-label="Build preset"] optgroup[label=Factory] option').nth(i);
    await page.selectOption('[aria-label="Build preset"]',await option.getAttribute("value"));
    return option.textContent();
  }
  async function capture(wear,detail=false){
    if(wear!==undefined)await page.locator("[data-wear]").evaluate((input,n)=>{
      input.value=n;input.dispatchEvent(new Event("input",{bubbles:true}));
    },wear);
    const img=await page.locator("#viewport canvas").evaluate(async (el,detail)=>{
      await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
      const c=document.createElement("canvas");
      c.width=detail?800:780;c.height=detail?400:468;
      const w=el.width*(detail?.49:1), h=w*c.height/c.width;
      c.getContext("2d").drawImage(el,el.width*(detail?.39:.5)-w/2,el.height*(detail?.552:.5)-h/2,w,h,0,0,c.width,c.height);
      return c.toDataURL("image/png");
    },detail);
    assert(img.length>30000);
    return img;
  }
  async function nose(view){
    await page.click('[data-view="'+view+'"]');
    return page.locator("#viewport canvas").evaluate(async (el,view)=>{
      await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
      const c=document.createElement("canvas");
      c.width=760;c.height=420;
      const w=el.width*(view==="Front"?.43:.49), h=w*c.height/c.width;
      const x=view==="Front"?.53:.28, y=view==="Orbit"?.63:view==="Top"?.5:.535;
      c.getContext("2d").drawImage(el,el.width*x-w/2,el.height*y-h/2,w,h,0,0,c.width,c.height);
      return c.toDataURL();
    },view);
  }
  if(process.argv.includes("--windows")){
    for(const id of process.argv.slice(3).length?process.argv.slice(3):["scout","gunship","assault","lifter"]){
      await open(id);
      const windows=[];
      for(const i of [2,3,0,1]){
        const name=await factory(i);
        windows.push([name,await nose("Side")],[name,await nose("Orbit")]);
      }
      await sheet(id+"-windows","WINDOWS   /   "+id.toUpperCase(),["Profile","Three-quarter"],windows,1580,76/42);
      console.log(id,"windows checked");
      if(id==="scout"){
        await factory(2);
        const roots=[];
        await page.click('[data-view="Side"]');
        await page.locator(".slot").nth(4).click();
        for(const i of [2,3,0,1]){
          const choice=page.locator(".option").nth(i);
          const name=await choice.locator("strong").textContent();
          await choice.click();
          roots.push([name,await capture(undefined,true)]);
        }
        await sheet("roots","SCOUT   /   WING FIT",["Corvid and Arcus","Vanta and Switchyard"],roots,1670,2);
        const hosts=[];
        for(const i of [2,3,0,1]){
          const name=await factory(i);
          await page.locator(".slot").nth(4).click();
          await page.locator(".option").nth(2).click();
          assert.equal(await page.locator(".slot strong").nth(4).textContent(),"Tabs");
          await page.click('[data-view="Orbit"]');
          hosts.push([name,await capture(undefined,true)]);
        }
        await sheet("scout-hosts","CORVID TABS   /   M1 CORES",["Corvid and Arcus","Vanta and Switchyard"],hosts,1670,2);
      }
      assert.deepEqual(errors,[]);
    }
  }else if(process.argv.includes("--cargo")){
    await open("lifter");
    const name=await factory(3),images=[];
    for(const view of ["Side","Orbit","Front","Top"])images.push([view,await nose(view)]);
    await sheet("cargo-nose","VANTA   /   CARGO",["Profile and front","Three-quarter and plan"],images,1580,76/42);
    assert.deepEqual(errors,[]);
  }else if(process.argv.includes("--cockpits")){
    const freight=[],corvid=[],roof=[];
    await open("lifter");
    for(const i of [1,3]){
      const name=await factory(i);
      for(const view of ["Front","Orbit"])freight.push([name,await nose(view)]);
    }
    await sheet("windscreens","FRONT GLAZING",["Front","Three-quarter"],freight,1580,76/42);
    for(const old of [true,false]){
      await open("assault",old);
      roof.push([await factory(3),await nose("Side")]);
    }
    await sheet("roof","VANTA   /   CITADEL",["V10.4","V11"],roof,1580,76/42);
    for(const id of ["scout","gunship","assault","lifter"]){
      await open(id);
      const name=await factory(2);
      const chosen=()=>page.locator(".slot strong").allTextContents();
      const before=await chosen();
      assert.equal(before[1],"Enclosed");
      const closed=await nose("Orbit");
      await page.locator(".slot").nth(1).click();
      await page.locator(".option").nth(4).click();
      const after=await chosen();
      assert.match(after[1],/glass/i);
      assert.deepEqual(after,before.map((v,i)=>i===1?after[1]:v));
      const glass=await nose("Orbit");
      assert.notEqual(closed,glass);
      corvid.push([name,closed],[name,glass]);
      console.log(id,"cockpit options checked");
    }
    await sheet("corvid","CORVID   /   CREW DECKS",["Factory enclosed","Optional glass"],corvid,1580,76/42);
    assert.deepEqual(errors,[]);
  }else{
  for(const [id,focus] of [["scout",0],["gunship",1],["assault",2],["lifter",3]]){
    await open(id,true);
    const title=await factory(focus);
    details.push([title,await capture(1,true)]);
    await open(id);
    for(let i=0;i<4;i++){
      const name=await factory(i);
      fleet.push([name,await capture()]);
      const clean=await capture(0,true),worn=await capture(1,true);
      assert.notEqual(createHash("sha256").update(clean).digest("hex"),createHash("sha256").update(worn).digest("hex"),name);
      if(i===focus)details.push([title,clean],[title,worn]);
    }
    for(const [slot,part] of [[0,2],[1,0],[3,1],[4,3]]){
      await page.locator(".slot").nth(slot).click();
      await page.locator(".option").nth(part).click();
    }
    mixed.push([id,await capture(.8)]);
    console.log(id,"factory, mixed and wear endpoints",errors.length,"errors");
    assert.deepEqual(errors,[]);
  }
  await sheet("fleet","MATERIALWORKS   /   FACTORY",["Arcus","Switchyard","Corvid","Vanta"],fleet,2020,5/3);
  await sheet("detail","SURFACE REVIEW",v12?["V11   /   100%","V12   /   clean","V12   /   100%"]:
    ["V10.4   /   100%","V11   /   clean","V11   /   100%"],details,2320,2);
  await sheet("mixed","MIXED ASSEMBLIES",["Scout","Gunship","Assault","Lifter"],mixed,2160,5/3);
  }
  }
}finally{await browser.close()}
