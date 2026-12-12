import {applyPattern,setPattern} from "./pattern.js";
import * as T from "three";
import {RoomEnvironment} from "three/examples/jsm/environments/RoomEnvironment.js";
import {GLTFLoader} from "three/examples/jsm/loaders/GLTFLoader.js";
import {DecalGeometry} from "three/examples/jsm/geometries/DecalGeometry.js";
import assets from "kit:assets";

import kit from "../manifest.json";
export function factoryFinish(index) {
  const [primary,secondary,accent]=kit.factoryColors[index?"Switchyard":"Arcus"].map(v=>"#"+v);
  return {primary,secondary,accent,wear:index ? .34 : 0,number:index?"83":"47",decal:index?"chevron":"bars",overrides:{},pattern:"plain",trim:"factory",finishes:{}};
}

export function studio(renderer,scene){
  const room = new RoomEnvironment();
  const generator = new T.PMREMGenerator(renderer);
  scene.environment=generator.fromScene(room,.04).texture;
  scene.environmentIntensity=.57;
  generator.dispose();
  room.dispose();
}

const tile=512;
function coating(){
  // A repeatable, metre-scale roughness and scuff mask. The GLBs carry UVs and baked contact shading.
  let seed=6432;
  function random(){seed=(Math.imul(1664525,seed)+1013904223)>>>0;return seed/4294967296}
  const surface=document.createElement("canvas");
  surface.width=surface.height=tile;
  const c=surface.getContext("2d");
  const pixels=c.createImageData(tile,tile);
  for(let i=0;i<pixels.data.length;i+=4){
    const n=165+Math.floor(85*random());
    pixels.data.set([n,n,n,255],i);
  }
  c.putImageData(pixels,0,0);
  for(let i=0;i<4500;i++){
    const x=random()*tile,y=random()*tile;
    c.fillStyle=random()>.35?"#140e07a3":"#ffffffb8";
    c.fillRect(x,y,.5+random()**7*16,.4+random()*1.5);
  }
  for(let i=0;i<36;i++){
    const x=64+random()*(tile-128),y=64+random()*(tile-128);
    const grad=c.createRadialGradient(x,y,0,x,y,12+random()*50);
    grad.addColorStop(0,"#18130a37");grad.addColorStop(1,"#26170900");
    c.fillStyle=grad;
    c.fillRect(x-64,y-64,128,128);
  }
  const tex=new T.CanvasTexture(surface);
  tex.wrapS=tex.wrapT=T.RepeatWrapping;
  tex.anisotropy=4;
  return tex;
}
const texture=coating();
const wear={value:0};
const ink=document.createElement("canvas");
ink.width=384;ink.height=256;
const markings=new T.CanvasTexture(ink);
markings.colorSpace=T.SRGBColorSpace;
function stencil(state){
  const c=ink.getContext("2d");
  c.clearRect(0,0,384,256);
  c.fillStyle=new T.Color(state.primary).getHSL({}).l>.44?"#152128":"#f4f2dd";
  c.textAlign="center";
  c.font="italic 900 160px Arial";
  c.fillText(state.number,187,165,340);
  c.fillStyle=state.accent;
  for(let i=0;i<3&&state.decal!=="none";i++){
    const x=37+i*104;
    c.beginPath();
    c.moveTo(x,235);
    c.lineTo(x+31,191);
    if(state.decal==="bars"){c.lineTo(x+94,191);c.lineTo(x+63,235)}
    else{c.lineTo(x+59,191);c.lineTo(x+90,235);c.lineTo(x+64,235);c.lineTo(x+45,209);c.lineTo(x+26,235)}
    c.fill();
  }
  markings.needsUpdate=true;
}

export async function loadKit(catalog,environment){
  const loader=new GLTFLoader();
  const models={};
  await Promise.all(catalog.parts.map(async record=>{
    const bytes=assets[record.id];
    const gltf=await loader.parseAsync(bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength),"");
    const body=gltf.scene;
    const mount=catalog.slots.find(s=>s.id===record.slot).mountGltf;
    for(const kit of catalog.trims.filter(t=>t.host===record.id)){
      const buffer=assets[kit.id];
      const trim=await loader.parseAsync(buffer.buffer.slice(buffer.byteOffset,buffer.byteOffset+buffer.byteLength),"");
      trim.scene.userData.trimChoice=kit.style;
      body.add(trim.scene);
    }
    body.traverse(o=>{
      if(!o.isMesh)return;
      const m=o.material;
      if(!["metal","ice","hot","glass","rubber","black"].includes(m.name)){
        m.userData.stockRoughness=m.roughness;
        m.userData.stockColor=m.color.getHex();
        m.customProgramCacheKey=()=>m.name==="shell"?"painted":"coated";
        m.bumpMap=texture;
        m.bumpScale=.0013;
        m.roughnessMap=texture;
        m.onBeforeCompile=shader=>{
          if(m.name==="shell")applyPattern(shader,mount);
          shader.uniforms.fieldWear=wear;
          shader.fragmentShader="uniform float fieldWear;\n"+shader.fragmentShader.replace("#include <color_fragment>",`
            #include <color_fragment>
            float mask = texture2D(roughnessMap,vRoughnessMapUv).r;
            float dirt = 1.0 - smoothstep(.24,.91,mask);
            vec3 scuffed = mix(diffuseColor.rgb,vec3(.095,.072,.046),dirt*.76);
            scuffed = mix(scuffed, vec3(.46,.43,.40),1.0-smoothstep(.09,.26,mask));
            diffuseColor.rgb = mix(diffuseColor.rgb,scuffed,fieldWear);
          `);
        };
      }
      if(m.name==="glass"){
        // An explicit PMREM lets glass use its own reflection strength.
        m.envMap=environment;
        m.envMapIntensity=record.brand==="Switchyard"?.055:.22;
        m.roughness=.26;
        m.metalness=.62;
      }
    });
    if(record.id==="pusher"){
      // The Lance fin's angled safety bands sit on the actual foil surface.
      const canvas=document.createElement("canvas");
      canvas.width=canvas.height=256;
      const ctx=canvas.getContext("2d");
      ctx.fillStyle="#ce9e46";
      for(let i=-5;i<10;i++){
        ctx.beginPath();
        ctx.moveTo(i*48,256);ctx.lineTo(i*48+144,0);
        ctx.lineTo(i*48+164,0);ctx.lineTo(i*48+20,256);ctx.fill();
      }
      const map=new T.CanvasTexture(canvas);
      map.colorSpace=T.SRGBColorSpace;
      const panels=[];
      const mount=catalog.slots.find(s=>s.id===record.slot).mountGltf;
    for(const kit of catalog.trims.filter(t=>t.host===record.id)){
      const buffer=assets[kit.id];
      const trim=await loader.parseAsync(buffer.buffer.slice(buffer.byteOffset,buffer.byteOffset+buffer.byteLength),"");
      trim.scene.userData.trimChoice=kit.style;
      body.add(trim.scene);
    }
    body.traverse(o=>{if(o.isMesh && o.material.name==="shell")panels.push(o)});
      for(const side of [-1,1])for(const p of panels){
        const geo=new DecalGeometry(p,new T.Vector3(3.98,1.04,side*.06),
          new T.Euler(0,side>0?0:Math.PI,0),new T.Vector3(.56,1.04,.119));
        if(!geo.attributes.position.count)continue;
        const stripes=new T.Mesh(geo,new T.MeshBasicMaterial({map,transparent:true,
          depthWrite:false,polygonOffset:true,polygonOffsetUnits:-3,polygonOffsetFactor:-3}));
        stripes.userData.marking=true;
        body.add(stripes);
      }
    }
    if(record.slot==="tail"){
      for(const side of [-1,1]){
        const centre=new T.Vector3(.90,record.id==="duct" ? .27 : .239,side*.32);
        const rotation=new T.Euler(0,side>0?0:Math.PI,0);
        const panels=[];
        const mount=catalog.slots.find(s=>s.id===record.slot).mountGltf;
    for(const kit of catalog.trims.filter(t=>t.host===record.id)){
      const buffer=assets[kit.id];
      const trim=await loader.parseAsync(buffer.buffer.slice(buffer.byteOffset,buffer.byteOffset+buffer.byteLength),"");
      trim.scene.userData.trimChoice=kit.style;
      body.add(trim.scene);
    }
    body.traverse(o=>{
          if(o.isMesh && ["shell","dark"].includes(o.material.name))panels.push(o);
        });
        for(const panel of panels){
          const geo=new DecalGeometry(panel,centre,rotation,new T.Vector3(.53,.257,.54));
          if(!geo.attributes.position.count)continue;
          const sign=new T.Mesh(geo,new T.MeshBasicMaterial({map:markings,transparent:true,
            polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-2,depthWrite:false}));
          sign.userData.marking=true;
          body.add(sign);
        }
      }
    }
    const obj=models[record.id]=new T.Group();
    obj.add(body);
    if(catalog.slots.find(s=>s.id===record.slot).paired){
      const twin=body.clone();
      twin.scale.z=-1;
      obj.add(twin);
    }
  }));
  function finish(state){
    setPattern(state);
    wear.value=state.wear;
    stencil(state);
    for(const record of catalog.parts){
      const primary=state.overrides[record.slot]||state.primary;
      const palette={shell:primary,dark:state.secondary,paint:state.accent};
      models[record.id].children[0].traverse(o=>{
        if(o.userData.trimChoice)o.visible=state.trim===o.userData.trimChoice;
        if(!o.isMesh||o.userData.marking)return;
        const m=o.material;
        if(m.userData.stockRoughness!==undefined){
          m.color.setHex(m.userData.stockColor);
          m.roughness=({matte:.98,satin:.56,gloss:.21})[state.finishes[record.slot]]??m.userData.stockRoughness;
        }
        const color=palette[o.material.name];
        if(color)o.material.color.set(color);
        if(o.material.name==="paint"&&record.brand==="Arcus")
          o.material.emissive.set(state.accent).multiplyScalar(.42);
        if(["dark","trim"].includes(o.material.name)&&!record.materials.includes("shell")&&state.overrides[record.slot])
          o.material.color.set(primary);
      });
    }
  }
  return {models,finish};
}
