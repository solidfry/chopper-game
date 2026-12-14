import {applyMarks,stencilOn} from "./surface.js";
import {applyPattern,setPattern} from "./pattern.js";
import * as T from "three";
import {RoomEnvironment} from "three/examples/jsm/environments/RoomEnvironment.js";
import {GLTFLoader} from "three/examples/jsm/loaders/GLTFLoader.js";
import {DecalGeometry} from "three/examples/jsm/geometries/DecalGeometry.js";

const identity={
  Arcus:[0,"47","bars"], Switchyard:[.34,"83","chevron"],
  Corvid:[.47,"12","bars"], Vanta:[.12,"09","chevron"]
};
export function factoryFinish(brand,kit) {
  const [primary,secondary,accent]=kit.factoryColors[brand].map(v=>"#"+v);
  const [wear,number,decal]=identity[brand];
  const weather=kit.classId==="lifter"?({Switchyard:.42,Corvid:.29,Vanta:.14}[brand]??wear):wear;
  return {primary,secondary,accent,wear:weather,number,decal,overrides:{},pattern:"plain",trim:"factory",finishes:{}};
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

export async function loadKit(catalog,environment,assets){
  const loader=new GLTFLoader();
  const models={};
  const originals={};
  await Promise.all(["Corvid","Vanta"].map(async brand=>{
    if(!assets[brand])return;
    const t=await new T.TextureLoader().loadAsync(assets[brand]);
    t.flipY=false;
    t.colorSpace=T.SRGBColorSpace;
    t.anisotropy=4;
    originals[brand]=t;
  }));
  await Promise.all(catalog.parts.map(async record=>{
    const detailed=["cab","core","boost","wings"].includes(record.slot);
    const arcus=detailed&&record.brand==="Arcus";
    const vanta=detailed&&record.brand==="Vanta";
    const industrial=detailed&&record.brand==="Switchyard";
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
      if(m.userData.forge){
        m.map=originals[record.brand];
        m.color.set(0xffffff);
        if(m.emissiveIntensity)m.emissiveMap=m.map;
      }
      if(detailed&&["shell","trim","dark","metal","joint"].includes(m.name)){
        const panel=m.name==="shell"||m.name==="dark";
        m.metalness=panel?(arcus?.21:vanta?.48:industrial?.34:.3):m.name==="joint"?.28:.7;
        m.roughness=panel?(arcus?.45:vanta?.51:industrial?.64:.56):m.name==="joint"?.83:.47;
        m.envMap=environment;
        m.envMapIntensity=panel?(arcus?.205:vanta?.37:.32):.47;
      }
      const edges=!!o.geometry.getAttribute('_edge');
      const heavy=catalog.classId==="lifter"&&record.brand!=="Arcus";
      if(heavy && ["shell","trim","dark"].includes(m.name)){
        m.roughness=record.brand==="Vanta"?.47:.61;
        m.metalness=record.brand==="Vanta"?.46:.41;
        m.envMap=environment;
        m.envMapIntensity=record.brand==="Vanta"?.32:.36;
      }
      if(!["metal","ice","hot","glass","rubber","black"].includes(m.name)){
        m.userData.stockRoughness=m.roughness;
        m.userData.stockColor=m.color.getHex();
        m.customProgramCacheKey=()=>(m.name==="shell"?"painted":"coated")+(heavy?"-freight":"")+(edges?"-edge":"")+(detailed?"-"+record.id+"-"+m.name:"");
        m.bumpMap=texture;
        m.bumpScale=arcus?.00065:vanta?.001:.0013;
        m.roughnessMap=texture;
        m.onBeforeCompile=shader=>{
          if(m.name==="shell")applyPattern(shader,mount);
          if(edges){
            shader.vertexShader="attribute vec3 _edge; varying vec3 vEdge;\n"+shader.vertexShader.replace("#include <begin_vertex>","#include <begin_vertex>\nvEdge = _edge;");
            shader.fragmentShader="varying vec3 vEdge;\n"+shader.fragmentShader;
          }
          shader.uniforms.fieldWear=wear;
          shader.fragmentShader="uniform float fieldWear;\n"+shader.fragmentShader.replace("#include <color_fragment>",`
            #include <color_fragment>
            float mask = texture2D(roughnessMap,vRoughnessMapUv).r;
            float dirt = 1.0 - smoothstep(.24,.91,mask);
            ${heavy ? `
            vec2 uvWear=vRoughnessMapUv;
            float streaks=texture2D(roughnessMap,uvWear*vec2(2.4,.37)+vec2(.371,.574)).r;
            float rubbed=texture2D(roughnessMap,uvWear*.436).r;
            float cuts=1.0-smoothstep(.26,.55,mask);
            float ash=clamp(.92-streaks+.46*dirt,0.,.76);
            vec3 scuffed=diffuseColor.rgb*(1.0-.45*ash+.25*(rubbed-.75));
            scuffed=mix(scuffed,vec3(.17,.147,.119),cuts*.58);
            scuffed=mix(scuffed,vec3(.016,.012,.009),.33*smoothstep(.41,.72,ash));
            ` : `
            vec3 scuffed = mix(diffuseColor.rgb,vec3(.095,.072,.046),dirt*.76);
            scuffed = mix(scuffed, vec3(.46,.43,.40),1.0-smoothstep(.09,.26,mask));
            `}
            ${detailed ? `
            // Dust follows the contact mask and the lower surfaces. The
            // streak direction stays fixed in the part's metre-scale UVs.
            vec2 uv=vRoughnessMapUv;
            float residue=texture2D(roughnessMap,uv*vec2(1.91,.32)+vec2(.11,.21)).r;
            float flats=texture2D(roughnessMap,uv*.37+vec2(.207,.03)).r;
            float pocket=0.;
            #ifdef USE_COLOR
              pocket=1.-smoothstep(.34,.96,vColor.r);
            #endif
            float residueMask=1.-smoothstep(.38,.88,residue);
            float seams=clamp(.7*pocket+.35*residueMask+.14*dirt,0.,1.);
            float graphite=1.-.57*seams+.42*(flats-.74);
            // Retain the freight grime and streaks beneath local edge wear.
            scuffed=${heavy?"mix(scuffed,diffuseColor.rgb*graphite,.38)":"diffuseColor.rgb*graphite"};
            scuffed=mix(scuffed,${industrial?"vec3(.187,.123,.066)":"vec3(.118,.104,.086)"},${heavy?".12":".25"}*dirt);
            scuffed=mix(scuffed,vec3(.32,.31,.27),.63*(1.-smoothstep(.09,.28,mask)));
            ` : ""}
            ${edges ? `
            // Wear follows machined creases. Break it up in tiled local UVs
            // to leave stretches of clean paint between scuffs.
            float edgeD=min(vEdge.x,min(vEdge.y,vEdge.z));
            float grain=texture2D(roughnessMap,vRoughnessMapUv*.357).r;
            float edgeWidth=mix(.002,${detailed?(arcus?".011":vanta?".014":industrial?".019":".016"):".014"},fieldWear)*(.48+1.8*dirt);
            float exposed=(1.0-smoothstep(.0003,edgeWidth,edgeD))*smoothstep(.08,.49,1.0-grain+dirt*.35);
            scuffed=mix(scuffed,vec3(.46,.421,.346),exposed*.87);
            ` : ""}
            diffuseColor.rgb = mix(diffuseColor.rgb,scuffed,fieldWear);
          `);
          if(detailed&&m.name==="shell")applyMarks(shader,record);
        };
      }
      if((["lifter","scout"].includes(catalog.classId) && ["green","hot","red"].includes(m.name)) ||
         (catalog.classId==="assault" && record.id==="assaultcab" && m.name==="red"))
        m.emissiveIntensity=m.name==="red"?1.4:2.12;
      if(m.name==="glass"){
        // An explicit PMREM lets glass use its own reflection strength.
        m.envMap=environment;
        m.envMapIntensity=record.brand==="Switchyard"?.055:.22;
        if(catalog.classId==="scout"){
          m.envMapIntensity=record.brand==="Arcus"?.124:.093;
          m.roughness=.165;
        }else m.roughness=.26;
        m.metalness=.62;
        if(detailed){
          m.envMapIntensity=catalog.classId==="scout"?(arcus?.142:vanta?.126:.112)
            :arcus?.154:vanta?.185:industrial?.118:.263;
          m.roughness=arcus?.138:vanta?.166:industrial?.188:.159;
          m.metalness=.46;
        }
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
        // Keep the serial on the broad root before the new M2 booms taper.
        const forwardMark=["harrowtail","gunshiptail"].includes(record.id);
        const freight=catalog.classId==="lifter" && record.brand!=="Arcus";
        const [aft,height,extent,depth]=record.id==="cargotail"?[.973,.648,.524,.786]:freight?[.273,.367,.49,.892]:forwardMark ? [.382,.157,.303,.521] : {
          scout:[.328,.131,.304,.152], gunship:record.id==="duct"?[.721,.263,.344,.142]:[.465,.218,.354,.248],
          assault:[.384,.276,.391,.727],lifter:[.419,.382,.536,1.01]
        }[catalog.classId];
        const centre=new T.Vector3(aft,height,side*extent);
        const rotation=new T.Euler(0,side>0?0:Math.PI,0);
        const panels=[];
        body.traverse(o=>{
          if(o.isMesh && ["shell","dark"].includes(o.material.name))panels.push(o);
        });
        for(const panel of panels){
          const geo=new DecalGeometry(panel,centre,rotation,new T.Vector3(freight?.344:.53,freight?.174:.257,depth));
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
    stencilOn.value=state.decal==="none"?0:1;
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
        if(color){
          m.color.set(color);
          if(m.userData.forge){
            // A unit multiplier restores the authored finish on a factory build.
            const index={shell:0,dark:1,paint:2}[m.name];
            const base=new T.Color("#"+catalog.factoryColors[record.brand][index]);
            for(const c of ["r","g","b"])m.color[c]=Math.min(12,m.color[c]/base[c]);
          }
        }
        if(o.material.name==="paint"&&record.brand==="Arcus")
          o.material.emissive.set(state.accent).multiplyScalar(.42);
        if(["dark","trim"].includes(o.material.name)&&!record.materials.includes("shell")&&state.overrides[record.slot])
          o.material.color.set(primary);
      });
    }
  }
  return {models,finish};
}
