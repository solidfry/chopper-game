// Inspect the actual material and geometry payload in isolation. No UI or rotor obstruction.
import {chromium} from "playwright-core";
import {build} from "esbuild";
import {writeFileSync} from "node:fs";
import {fileURLToPath} from "node:url";
import assert from "node:assert/strict";

const directory=fileURLToPath(new URL(".",import.meta.url));
const v12=process.argv.includes("--v12");
const code=await build({stdin:{resolveDir:directory,contents:`
${v12?'import "../v12/relief.js";':""}
import * as T from "three";
import {studio,factoryFinish} from "./src/finish.js";
import {kitLoader} from "./src/kits.js";
${process.argv.includes("--glass")&&process.argv.includes("--before")?'import {useLegacyGlass} from "./src/materialworks.js"; useLegacyGlass();':""}
const scene=new T.Scene();
scene.background=new T.Color(0x17292c);
const renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true,powerPreference:"high-performance"});
renderer.toneMapping=T.AgXToneMapping;
renderer.toneMappingExposure=1.03;
studio(renderer,scene);
${process.argv.includes("--optics")?"scene.add(new T.HemisphereLight(0xdceaff,0x8d99af,.74));":""}
const load=kitLoader(scene.environment);
for(const [x,y,z,tint,n] of [[-9,15,8,0xfff4e9,2.42],[2,3,-5,0xbaddff,2.35],[-4,1,-2,0x8bd3ff,.64]]){
  const light=new T.DirectionalLight(tint,n);
  light.position.set(x,y,z); scene.add(light);
}
window.capture=async ([cls,part,view,cab,focus])=>{
  const {catalog,models,finish}=await load(cls);
  // "core+part+part" shows the core's first preset with those parts swapped
  // in, for mixed-build reviews.
  const [core,...swaps]=part.split("+");
  part=core;
  const group=new T.Group();
  scene.add(group);
  const topology=view==="mesh", clay=view==="clay";
  const single=view==="panel"||topology||clay;
  const preset=catalog.presets.find(p=>p.build.core===part);
  const freight=view.startsWith("freight");
  const buildParts={...preset?.build};
  for(const id of swaps)buildParts[catalog.parts.find(p=>p.id===id).slot]=id;
  if(view==="canopy"&&cab)buildParts.cab=cab;
  if(view==="mount")Object.assign(buildParts,{cab,rotor:"lifterrotor"});
  if(view==="freightglass")buildParts.cab="lifterglass";
  const records=view==="freightFit"?[part]:view==="stern"?[part,...(cab?[cab]:[])]:single?[part]:Object.values(buildParts);
  const brand=catalog.parts.find(p=>p.id===part).brand;
  finish(factoryFinish(brand,catalog),buildParts);
  for(const key of records){
    const obj=models[key].clone();
    if(single){
      if(obj.children.length===2)obj.children[1].visible=false;
      if(clay||topology){
        const geometry=[];
        obj.traverseVisible(o=>{if(o.isMesh)geometry.push(o)});
        for(const o of geometry){
          o.material=new T.MeshStandardMaterial({color:topology?0x344849:0xb0b9b8,roughness:.9,
            polygonOffset:true,polygonOffsetUnits:2,polygonOffsetFactor:1});
          if(topology){
            const line=new T.LineSegments(new T.WireframeGeometry(o.geometry),
              new T.LineBasicMaterial({color:0xb5f5dd,transparent:true,opacity:.66}));
            o.add(line);
          }
        }
      }
    }else{
      const {slot}=catalog.parts.find(p=>p.id===key);
      obj.position.fromArray(catalog.slots.find(s=>s.id===slot).mountGltf);
    }
    group.add(obj);
  }
  const camera=new T.OrthographicCamera(-1,1,1,-1,.01,100);
  if(focus){
    const [x,y,z,w,angle,tilt]=focus;
    const target=new T.Vector3(x,y,z);
    camera.position.set(angle,tilt,1).normalize().multiplyScalar(25).add(target);
    camera.lookAt(target);
    Object.assign(camera,{left:-w/2,right:w/2,top:w*.284,bottom:-w*.284});
    camera.updateProjectionMatrix();
    renderer.setSize(864,490);
    renderer.render(scene,camera);scene.remove(group);
    return renderer.domElement.toDataURL("image/jpeg",.96);
  }
  const root=view.startsWith("root");
  const direction={freightglass:[-.8,.28,-1],freightnose:[-.8,.28,-1],freightside:[.14,.12,-1],freightrail:[-.24,.34,1],root:[.34,.148,-1],rootplan:[-.43,.93,-.57],rootbelow:[-.35,-.44,1],rootprofile:[0,0,-1],mesh:[-.55,.38,1],clay:[-.55,.38,1],panel:[0,1,0],front:[-1,0,0],rear:[1,0,0],side:[0,0,1],top:[0,1,0]}[view];
  if(view==="mount")return renderMount(group);
  if(direction[1]===1)camera.up.set(0,0,-1);
  camera.position.fromArray(direction).multiplyScalar(30);
  camera.lookAt(0,0,0);camera.updateMatrixWorld();
  group.updateMatrixWorld(true);
  const box=new T.Box3(),transform=new T.Matrix4(),v=new T.Vector3();
  group.traverseVisible(o=>{
    if(!o.isMesh)return;
    transform.multiplyMatrices(camera.matrixWorldInverse,o.matrixWorld);
    const a=o.geometry.attributes.position;
    for(let i=0;i<a.count;i++)box.expandByPoint(v.fromBufferAttribute(a,i).applyMatrix4(transform));
  });
  const center=box.getCenter(new T.Vector3()), size=box.getSize(new T.Vector3());
  const width=root?1060:clay||topology?1320:single?1080:view==="side"?1536:1024;
  const height=root?640:clay||topology?840:single?540:view==="side"?768:1024;
  const big=part==="assault";
  if(root) center.set(big?.36:.61,big?.06:-.05,(view==="rootbelow"?1:-1)*(big?1.88:1.39)).applyMatrix4(camera.matrixWorldInverse);
  if(freight){
    const target=view==="freightside"?[-.35,.18,-1.04]:view==="freightrail"?[-1.56,.83,1]:[-3.62,.35,-.42];
    center.set(...target).applyMatrix4(camera.matrixWorldInverse);
  }
  const h=freight?(view==="freightside"?2.35:view==="freightrail"?1.04:1.65):root?(big?1.17:1.01)*(view==="rootplan"?1.33:1):Math.max(size.y,size.x*height/width)*.565,w=h*width/height;
  Object.assign(camera,{left:center.x-w,right:center.x+w,top:center.y+h,bottom:center.y-h});
  camera.updateProjectionMatrix();renderer.setSize(width,height);
  renderer.render(scene,camera);
  scene.remove(group);
  return renderer.domElement.toDataURL("image/jpeg",.96);
};
function renderMount(group){
  const camera=new T.OrthographicCamera(-2.4,2.4,1.2,-1.2,.01,100);
  camera.position.set(-2.36,1.18,30);
  camera.lookAt(-2.36,1.18,0);
  renderer.setSize(640,320);
  renderer.render(scene,camera);
  scene.remove(group);
  return renderer.domElement.toDataURL("image/jpeg",.96);
}
window.mounts=async ()=>{
  const {catalog}=await load("lifter");
  const cores=catalog.slots.find(s=>s.id==="core").parts;
  const cabs=catalog.slots.find(s=>s.id==="cab").parts;
  const sheet=document.createElement("canvas");
  sheet.width=cores.length*400;sheet.height=cabs.length*230;
  const ctx=sheet.getContext("2d");
  ctx.fillStyle="#102023";ctx.fillRect(0,0,sheet.width,sheet.height);
  ctx.fillStyle="#e2eee5";ctx.font="15px sans-serif";
  for(const [j,cab] of cabs.entries())for(const [i,core] of cores.entries()){
    const image=new Image();
    image.src=await window.capture(["lifter",core.id,"mount",cab.id]);
    await image.decode();
    ctx.drawImage(image,i*400,j*230,398,199);
    ctx.fillText(core.name+"  /  "+cab.name,i*400+12,j*230+220);
  }
  return sheet.toDataURL("image/jpeg",.96);
};`},write:false,bundle:true,loader:{".png":"dataurl",".glb":"binary",".bin":"binary"}});
import {launchHangar} from "../gpu.mjs";
const browser=await launchHangar(chromium);
try{
  const page=await browser.newPage();
  const errors=[];
  page.on("pageerror",e=>errors.push(e.message));
  page.on("console",m=>{if(m.type()==="error")errors.push(m.text())});
  // Use the viewer's own local file base for the deferred classic scripts.
  await page.route("**/hangar.js",route=>route.fulfill({body:"",contentType:"text/javascript"}),{times:1});
  await page.goto(new URL("index.html",import.meta.url).href);
  await page.addScriptTag({content:code.outputFiles[0].text});
  const prefix=(v12?"../v12/":"")+(process.argv.includes("--before")?"before-":"");
  const decks=process.argv.includes("--decks");
  const shots=process.argv.filter(a=>a.startsWith("--shot="));
  if(shots.length){
    // --shot=name:class,core,x,h,z,width,azimuth,elevation[,view] for any
    // one-off review view; writes <name>.jpg next to the other captures.
    for(const shot of shots){
      const [name,spec]=shot.slice(7).split(":");
      const [cls,key,...rest]=spec.split(",");
      const view=isNaN(+rest.at(-1))?rest.pop():"canopy";
      const url=await page.evaluate(a=>window.capture(a),[cls,key,view,null,rest.map(Number)]);
      assert.deepEqual(errors,[]);
      writeFileSync(new URL(prefix+name+".jpg",import.meta.url),Buffer.from(url.split(",")[1],"base64"));
      console.log(prefix+name+".jpg");
    }
  }else if(process.argv.includes("--vanta")){
    assert(v12);
    for(const [cls,key,x,h,z,w] of [["scout","needle",.48,.51,.8,2.14],["gunship","harrow",.85,.62,.8,3.05],
       ["assault","citadel",.54,.88,1.34,3.06],["lifter","cargo",.44,1.04,1.31,5.05]]){
      // "deck" shows the core alone from above, so the rotor does not hide the
      // roof seams. Pass --tags=deck to capture only some views.
      const tags=process.argv.find(a=>a.startsWith("--tags="))?.slice(7).split(",");
      for(const [tag,focus,view] of [["duct",[x,h,z,w,-.61,.63]],["roof",[x-.37,h,0,w*1.35,-.01,12]],
          ["side",[x+.29,h-.41,z,w*1.31,.16,.04]],["deck",[x,h+.3,0,w*1.2,0,12],"panel"]]){
        if(tags&&!tags.includes(tag))continue;
        const url=await page.evaluate(a=>window.capture(a),[cls,key,view??"canopy",null,focus]);
        assert.deepEqual(errors,[]);
        writeFileSync(new URL(prefix+key+"-vanta-"+tag+".jpg",import.meta.url),Buffer.from(url.split(",")[1],"base64"));
      }
    }
  }else if(process.argv.includes("--finishes")){
    assert(v12);
    for(const [cls,key,close,wide] of [
      ["gunship","gunship",[-2.25,.35,.53,3.25,-.45,.24],[-.8,.19,.46,6.9,-.3,.23]],
      ["lifter","cargo",[-2.08,.39,.92,3.78,-.54,.18],[-.71,.35,.96,9.8,-.42,.23]],
      ["assault","aegis",[-2.05,.29,.79,3.27,.14,.04],[-.62,.25,.78,8.15,-.27,.21]],
      ["lifter","nightfreight",[-.22,.18,1.28,3.95,-.31,.16],[-.63,.35,1.06,9.8,-.47,.24]]
    ]){
      for(const [tag,focus] of [["finish",close],["paint",wide]]){
        const url=await page.evaluate(args=>window.capture(args),[cls,key,tag,null,focus]);
        assert.deepEqual(errors,[]);
        writeFileSync(new URL(prefix+key+"-"+tag+".jpg",import.meta.url),Buffer.from(url.split(",")[1],"base64"));
      }
    }
  }else if(process.argv.includes("--ducts")){
    assert(v12);
    for(const [label,cls,key,x,h,z,w,angle,tilt] of [
      ["freight","lifter","nightfreightboost",-1.32,1.07,1.36,1.77,-1.85,.44],
      ["shoulder","lifter","nightfreightboost",-.68,1.07,1.45,2.8,-.85,.26],
      ["lockgate","assault","lockgateboost",-.40,.88,1.29,1.38,-1.85,.44],
      ["turnstile","scout","turnstileboost",-.23,.51,.76,.90,-1.85,.44]
    ]){
      const url=await page.evaluate(args=>window.capture(args),[cls,key,"freightFit",null,[x,h,z,w,angle,tilt]]);
      assert.deepEqual(errors,[]);
      writeFileSync(new URL(prefix+"duct-"+label+".jpg",import.meta.url),Buffer.from(url.split(",")[1],"base64"));
    }
  }else if(process.argv.includes("--freight-fit")){
    assert(v12);
    for(const [label,key,x,y,z,width,a,t] of [
      ["inlet","lifterboost",-1.24,1.11,1.39,1.26,-2.15,.55],
      ["face","lifterboost",-1.39,1.105,1.24,1.42,-14,1],
      ["cowl","lifterboost",-.64,1.11,1.37,2.43,-.68,.32],
      ["panel","lifterwings",-.76,-.35,1.72,1.84,-.54,1.39],
      ["rear","lifterwings",1.68,-.35,1.72,1.84,.45,1.42],
      ["pod","lifterwings",-1.024,-.73,1.89,1.55,-.41,.08],
      ["side","lifterwings",.7,-.755,1.92,4.85,-.24,.51]
    ]){
      const url=await page.evaluate(args=>window.capture(args),["lifter",key,"freightFit",null,[x,y,z,width,a,t]]);
      assert.deepEqual(errors,[]);
      writeFileSync(new URL(prefix+"corvid-"+label+".jpg",import.meta.url),Buffer.from(url.split(",")[1],"base64"));
    }
  }else if(process.argv.includes("--stern")){
    assert(v12);
    for(const [label,tail,x,h,z,w,a,t] of [
      ["quarter",null,1.98,.31,.49,4.55,.68,.17],
      ["socket",null,3.23,.245,0,3.6,12,.3],
      ["profile",null,2.22,.20,.65,4.66,.06,.07],
      ["roof",null,2.23,.63,0,4.93,.55,2.4],
      ...["cargo","halo","nightfreight","lifter"].map(k=>[k,k+"tail",3.14,.27,.68,3.96,.43,.13])
    ]){
      const url=await page.evaluate(a=>window.capture(a),["lifter","cargo","stern",tail,[x,h,z,w,a,t]]);
      assert.deepEqual(errors,[]);
      writeFileSync(new URL(prefix+"cargo-stern-"+label+".jpg",import.meta.url),Buffer.from(url.split(",")[1],"base64"));
    }
  }else if(process.argv.includes("--bulkhead")){
    assert(v12);
    for(const [i,angle] of [-8,-3.3,-2.2,-1.6].entries()){
      const url=await page.evaluate(a=>window.capture(a),["lifter","cargo","canopy",null,[-3.07,.19,0,2.55,angle,.01]]);
      assert.deepEqual(errors,[]);
      writeFileSync(new URL(prefix+"cargo-bulkhead-"+i+".jpg",import.meta.url),Buffer.from(url.split(",")[1],"base64"));
    }
  }else if(process.argv.includes("--glass")||process.argv.includes("--optics")){
    for(const [cls,keys,x,y,z,width] of [
      ["scout",["wisp","turnstile","needle","scout"],-2.04,.35,.51,3.55],
      ["gunship",["lance","thirdrail","harrow","gunship"],-2.47,.42,.42,4.3],
      ["assault",["aegis","lockgate","citadel","assault"],-2.43,.5,.64,4.13],
      ["lifter",["halo","nightfreight","cargo","lifter"],-3.19,.53,.78,4.32]
    ]){
      for(const key of keys){
        const alt=key===cls?(cls==="lifter"?"lifterglass":cls+"cab"):null;
        const shots=process.argv.includes("--sample")?["wisp","citadel","nightfreight","cargo"].includes(key)?[["orbit",-.74,.23]]:[]:
          [["orbit",-.74,.23],["profile",.13,.035],["nose",-3.9,.13]];
        for(const [tag,angle,tilt] of shots){
          const url=await page.evaluate(a=>window.capture(a),[cls,key,"canopy",alt,[x,tag==="nose"?y*.64:y,tag==="nose"?0:z,width,angle,tilt]]);
          assert.deepEqual(errors,[]);
          writeFileSync(new URL((process.argv.includes("--optics")&&process.argv.includes("--before")?"../v12/v133-":prefix)+key+"-glass-"+tag+".jpg",import.meta.url),Buffer.from(url.split(",")[1],"base64"));
        }
      }
    }
  }else if(process.argv.includes("--skin-review")){
    for(const [cls,keys,x,z,w] of [
      ["scout",["wisp","turnstile","scout","needle"],-1.94,.77,3.72],
      ["gunship",["lance","thirdrail","gunship","harrow"],-2.12,.8,4.30],
      ["assault",["aegis","lockgate","assault","citadel"],-2.31,1.04,4.42],
      ["lifter",["halo","nightfreight","lifter","cargo"],-3.16,1.16,4.55]
    ]){
      const shots=keys.map(key=>[key,"cheek",[x,-.04,z,w,-.33,-.14]]);
      for(const key of ({
        scout:["wispwings","needlewings"],gunship:["foil","kite","cleat","harrowwings"],
        assault:["aegiswings","citadelwings"],lifter:["halowings","cargowings","lifterwings"]
      })[cls]) shots.push([key,"panel",null]);
      for(const [key,view,focus] of shots){
        const url=await page.evaluate(args=>window.capture(args),[cls,key,view,null,focus]);
        assert.deepEqual(errors,[]);
        writeFileSync(new URL(prefix+key+"-"+view+".jpg",import.meta.url),Buffer.from(url.split(",")[1],"base64"));
      }
    }
  }else if(process.argv.includes("--coachwork")){
    for(const [cls,key,x,h,z,width] of [
      ["scout","wisp",-.65,.18,.7,4.7],["scout","turnstile",.12,.12,1,4.4],
      ["gunship","lance",-.85,.17,.8,5.85],["gunship","thirdrail",.28,.17,1.2,5.45],
      ["assault","aegis",-.9,.14,.9,6.35],["assault","lockgate",.25,.19,1.58,5.93],
      ["lifter","halo",-1.23,-.04,1.13,6.36],["lifter","nightfreight",.15,.03,1.86,5.6]
    ]){
      for(const [view,angle,tilt] of [["flank",0,0],["quarter",-.53,.32]]){
        const url=await page.evaluate(args=>window.capture(args),[cls,key,view,null,[x,h,z,width,angle,tilt]]);
        assert.deepEqual(errors,[]);
        writeFileSync(new URL(prefix+key+"-"+view+".jpg",import.meta.url),Buffer.from(url.split(",")[1],"base64"));
      }
    }
  }else if(process.argv.includes("--harrow")){
    for(const [view,angle] of [["side",-.18],["forward",-.67],["rear",.53]]){
      const url=await page.evaluate(args=>window.capture(args),["gunship","harrow","join",null,[-.54,.54,.57,1.84,angle,.16]]);
      assert.deepEqual(errors,[]);
      writeFileSync(new URL(prefix+"harrow-"+view+".jpg",import.meta.url),Buffer.from(url.split(",")[1],"base64"));
    }
  }else if(process.argv.includes("--surfaces")||decks){
    const shots=decks?[
      ["scout","scout",[-1.94,.34,.42,3.5,-.69,.34],"deck"],
      ["gunship","gunship",[-2.34,.39,.32,4.34,-.57,.3],"deck"],
      ["assault","assault",[-2.34,.56,.52,4.4,-.6,.33],"deck"],
      ["assault","lockgate",[-2.42,.28,.67,4.25,-.91,.3],"deck"],
      ["assault","citadel",[-2.41,.54,.74,3.68,-.29,.17],"deck"],
      ["lifter","cargo",[-2.37,1.05,.52,3.6,-.13,-.12],"deck"]
    ]:[
      ["gunship","lance",[-2.19,.29,.53,3.55,-.37,.215]],
      ["scout","wisp",[-2,.14,.47,3.37,-.23,.13]],
      ["assault","aegis",[-2.44,.25,.67,4.84,.18,.02]],
      ["scout","scout",[-2.03,.32,.48,3.01,-.35,.15]],
      ["scout","turnstile",[.23,-.15,1.05,2.17,-.26,.07]],
      ["gunship","thirdrail",[.05,-.2,1.41,3.55,-.27,.02]],
      ["assault","lockgate",[.49,-.24,1.28,3.75,-.18,-.24]],
      ["lifter","nightfreight",[.27,-.13,1.32,5.55,.22,-.12]],
      ["scout","wisp",[1.25,.06,.45,2.65,.43,-.17],"join"],
      ["gunship","lance",[1.56,.03,.47,2.81,.44,-.15],"join"],
      ["assault","aegis",[1.77,.04,.69,3.38,.44,-.15],"join"],
      ["lifter","halo",[2.52,.13,.7,3.95,.4,-.21],"join"]
    ];
    for(const [cls,part,focus,tag="surface"] of shots){
      const url=await page.evaluate(args=>window.capture(args),[cls,part,tag,null,focus]);
      assert.deepEqual(errors,[]);
      writeFileSync(new URL(prefix+part+"-"+tag+".jpg",import.meta.url),Buffer.from(url.split(",")[1],"base64"));
    }
  }else if(process.argv.includes("--mounts")){
    const url=await page.evaluate(()=>window.mounts());
    assert.deepEqual(errors,[]);
    writeFileSync(new URL("lifter-mounts.jpg",import.meta.url),Buffer.from(url.split(",")[1],"base64"));
    console.log("lifter-mounts.jpg");
  }else{
  const roots=process.argv.includes("--roots");
  const freight=process.argv.includes("--freight");
  for(const [cls,part,name] of freight?[["lifter","lifter","lifter"]]:roots?["gunship","assault","scout"].map(c=>[c,c,c]):[["assault","lockgatewings","lockgate"],["assault","aegisboost","aegis"],
    ["lifter","lifterwings","lifter"],["lifter","nightfreightboost","nightfreight"],
    ["gunship","gunshipwings","gunship"],["assault","assaultwings","assault"],["scout","scout","scout"],
    ["lifter","cargocab","cargo"],["scout","scoutclosed","enclosed"]]){
    for(const view of freight?["freightnose","freightglass","freightside","freightrail"]:roots?["root","rootprofile","rootplan","rootbelow"]:part==="scout"?["front","rear","side","top"]:["cargocab","scoutclosed"].includes(part)?["clay","mesh"]:["panel"]){
      const url=await page.evaluate(args=>window.capture(args),[cls,part,view]);
      assert.deepEqual(errors,[]);
      assert(url.length>14000);
      const path=prefix+name+"-"+(view==="panel"?"panels":view)+".jpg";
      writeFileSync(new URL(path,import.meta.url),Buffer.from(url.split(",")[1],"base64"));
      console.log(path);
    }
  }
  }
}finally{await browser.close()}
