import * as T from "three";
import {applyPattern} from "../../v10.4/src/pattern.js";
import {applyMarks,maskFor} from "../../v10.4/src/surface.js";
import profile from "../profile.json";
import wearURL from "../textures/wear.png";
import {panelShader} from "./panels.js";
import {badges,stencils,hasScreen,screenPitch} from "./settings.mjs";

const loader=new T.TextureLoader();
async function texture(url,colour=false,tiled=false){
  const map=await loader.loadAsync(url);
  map.flipY=tiled;
  if(colour)map.colorSpace=T.SRGBColorSpace;
  if(tiled)map.wrapS=map.wrapT=T.RepeatWrapping;
  map.anisotropy=4;
  return map;
}
let masks;
// Later reviews can reuse the V11 assembly and change only the finish.
let relief;
export function registerRelief(layer){relief=layer}
export function useLegacyGlass(){if(relief)relief={...relief,glaze:null,cabin:null}}
export async function loadSurfaces(assets){
  masks??=texture(wearURL,false,true);
  const result={wear:await masks};
  if(relief)result.panels=await relief.load(assets,texture);
  if(relief?.cabin)result.cabin=relief.cabin;
  if(relief?.joined&&assets.harrow)result.joined=relief.joined;
  result.rims=Object.fromEntries(await Promise.all(Object.entries(assets.rims).map(async ([id,spec])=>{
    const map=await texture(spec.url);
    map.channel=1;
    return [id,{...spec,map}];
  })));
  if(!assets.Corvid)return result;
  const maps=await new Promise((resolve,reject)=>{
    const script=document.createElement("script");
    script.src="../v11/lifter.js";
    script.onload=script.onerror=()=>{
      script.remove();
      if(script.maps)resolve(script.maps);
      else reject(Error("Missing Lifter surface maps"));
    };
    document.body.append(script);
  });
  const [colour,normal,surface,skin,emission]=await Promise.all([
    texture(assets.Corvid,true),texture(maps.CorvidNormal),texture(maps.CorvidSurface),
    texture(maps.CorvidSkin),texture(maps.CorvidEmission,true)
  ]);
  result.Corvid={colour,normal,surface,skin,emission};
  return result;
}

const painted=new Set(profile.painted);
const metals=new Set(profile.metals);
export function applySurface(o,record,mount,textures,wear,detailed){
  const recipe=profile.slots[record.slot];
  const p=profile.materials[recipe];
  const m=o.material, role=m.name;
  const atlas=m.userData.forge?textures[record.brand]:null;
  const edges=!!o.geometry.getAttribute("_edge");
  const paint=painted.has(role), exposed=metals.has(role);
  if(role==="black"&&hasScreen(record)){
    // Only the outward wall of the lateral intake is perforated. Keep the
    // front mouth and exhaust dark. Fade to mean coverage at subpixel pitch.
    m.customProgramCacheKey=()=>"Corvid inlet screen";
    m.onBeforeCompile=shader=>{
      shader.vertexShader="varying vec3 screenPoint;\n"+shader.vertexShader.replace(
        "#include <begin_vertex>","#include <begin_vertex>\nscreenPoint=vec3(position.xy,-normal.z);");
      shader.fragmentShader="varying vec3 screenPoint;\n"+shader.fragmentShader.replace(
        "#include <map_fragment>",`
        #include <map_fragment>
        vec2 cell=screenPoint.xy/vec2(${screenPitch.join(",")});
        float footprint=max(fwidth(cell.x),fwidth(cell.y));
        cell.x+=.5*mod(floor(cell.y),2.);
        vec2 pt=fract(cell)-.5;
        float radius=length(pt*vec2(1.,.866));
        float aa=min(.22,footprint*.43);
        float lip=smoothstep(.318-aa,.342+aa,radius);
        lip=mix(lip,.56,smoothstep(.27,.72,footprint));
        diffuseColor.rgb+=vec3(.041,.052,.057)*lip*step(.94,screenPoint.z);
        `);
    };
  }
  if(role==="glass"&&!atlas){
    const seal=textures.rims[record.id];
    if(seal){
      const {origin,size,rise,map}=seal;
      const p=o.geometry.attributes.position;
      const uv=new T.BufferAttribute(new Float32Array(2*p.count),2);
      for(let i=0;i<p.count;i++){
        const h=p.getY(i);
        uv.setXY(i,(p.getX(i)+.55*h-origin[0])/size[0],
          (.86*Math.atan2(p.getZ(i),h+rise)-origin[1])/size[1]);
      }
      o.geometry.setAttribute("uv1",uv);
      m.normalMap=map;
      m.normalScale.set(.85,-.85);
      m.color.setRGB(.013,.032,.049);
    }
    if(relief?.glaze)return relief.glaze(o,record,seal);
    // Cool sky reflection at glancing angles, with a dark lower horizon.
    m.customProgramCacheKey=()=>seal?"glazing/rim":"glazing";
    m.onBeforeCompile=shader=>{
      if(seal)shader.fragmentShader=shader.fragmentShader.replace("#include <roughnessmap_fragment>",`
        #include <roughnessmap_fragment>
        float pane=smoothstep(.26,.985,texture2D(normalMap,vNormalMapUv).a);
        diffuseColor.rgb=mix(vec3(.014,.018,.022),diffuseColor.rgb,pane);
        roughnessFactor=mix(.435,roughnessFactor,pane);
      `);
      shader.fragmentShader=shader.fragmentShader.replace("#include <opaque_fragment>",`
        vec3 skyDir=inverseTransformDirection(reflect(-normalize(vViewPosition),normal),viewMatrix);
        float rim=pow(1.-clamp(dot(normal,normalize(vViewPosition)),0.,1.),3.);
        float horizon=smoothstep(-.32,.68,skyDir.y);
        outgoingLight+=vec3(.058,.104,.145)*(.075+.49*horizon+rim*.67)*${seal?"pane":"1."};
        #include <opaque_fragment>
      `);
    };
  }
  if(atlas){
    m.map=atlas.colour;
    m.color.set(0xffffff);
    m.normalMap=atlas.normal;
    // The GLB UVs are flipped for the browser. Restore the tangent-space Y axis.
    m.normalScale.set(1,-1);
    m.emissive.set(0xffffff);
    m.emissiveMap=atlas.emission;
    m.emissiveIntensity=4;
  }
  if(!paint&&!exposed&&!atlas)return;
  // Capture the manufacturer default before recording the reset value for
  // the finish selector. Atlas pixels already encode the original coating.
  const coat=!atlas&&relief?.coat?.(record,role);
  if(coat)[m.metalness,m.roughness]=coat;
  const finish={value:-1};
  if(paint||role==="trim"){
    m.userData.stockRoughness=m.roughness;
    m.userData.stockColor=m.color.getHex();
    m.userData.finish=finish;
  }
  const shell=role==="shell";
  const plate=relief&&!atlas&&relief.bind(o,record,mount,textures.panels);
  const badge=shell&&badges[record.id];
  const panels=!relief&&shell&&!atlas&&["core","cab","wings","boost","tail"].includes(record.slot);
  m.customProgramCacheKey=()=>["MW",recipe,role,!!atlas,edges,panels&&record.brand,shell&&detailed&&record.id,
                               plate?.key,plate?.strength].join("/");
  m.onBeforeCompile=shader=>{
    if(shell)applyPattern(shader,mount);
    if(detailed&&shell)applyMarks(shader,record.sourceId?{...record,id:record.sourceId}:record,stencils[record.id]);
    if(record.slot==="wings" && shader.uniforms.serviceMask){
      // Read from the tip looking toward the fuselage. Both instances
      // share geometry, so use the object transform to detect reflection.
      shader.vertexShader="varying float wingHand;\n"+shader.vertexShader.replace(
        "#include <begin_vertex>",
        "#include <begin_vertex>\nwingHand=sign(determinant(mat3(modelMatrix)));");
      shader.fragmentShader="varying float wingHand;\n"+shader.fragmentShader.replace(
        "vec2 pigment=texture2D(serviceMask", "printUv*=vec2(-wingHand,-1.);\nvec2 pigment=texture2D(serviceMask");
    }
    const u=shader.uniforms;
    if(badge){
      u.corvidBadge={value:maskFor({id:"gunship",slot:"core",brand:"Corvid"})};
      u.tip={value:new T.Vector4(...badge)};
    }
    u.hangarWear=wear;
    u.wearGain={value:coat?coat[2]:1};
    u.wearLayers={value:textures.wear};
    if(relief)u.wearNormal={value:textures.panels.wearNormal};
    if(atlas)Object.assign(u,{factorySurface:{value:atlas.surface},skinChannels:{value:atlas.skin},finish});
    const varying=`varying vec3 mwPoint, mwNormal;
      ${edges?"varying vec3 mwEdge;":""}\n`;
    shader.vertexShader=varying+(edges?"attribute vec3 _edge;\n":"")+shader.vertexShader.replace(
      "#include <begin_vertex>",`#include <begin_vertex>
      mwPoint=vec3(position.x,-position.z,position.y);
      mwNormal=vec3(normal.x,-normal.z,normal.y);
      ${edges?"mwEdge=_edge;":""}`);
    // Object space stays fixed on the component through mirroring, swaps and explosion.
    shader.fragmentShader=varying+`
      uniform sampler2D wearLayers;
      ${relief?`
      uniform sampler2D wearNormal;
      vec2 wearSlope(vec2 uv){
        vec3 detail=texture2D(wearNormal,uv).rgb*2.-1.;
        return detail.xy/max(.1,detail.z);
      }
      vec3 dentGradient(vec3 point){
        vec3 w=pow(abs(mwNormal),vec3(8.));
        w/=max(dot(w,vec3(1.)),1e-6);
        vec2 side=wearSlope(point.xz);
        return vec3(0.,wearSlope(point.yz))*w.x + vec3(side.x,0.,side.y)*w.y
          + vec3(wearSlope(point.xy),0.)*w.z;
      }`:""}
      uniform float hangarWear,wearGain;
      ${plate?`vec2 pressMask(float h){
        return vec2(smoothstep(.012,.35,.5-h),smoothstep(.018,.285,h-.5));
      }`:""}
      ${badge?"uniform sampler2D corvidBadge; uniform vec4 tip;":""}
      ${atlas?"uniform sampler2D factorySurface, skinChannels; uniform float finish;":""}
      ${panels?panelShader(record.brand):""}
      vec3 wearSample(vec3 point){
        vec3 w=pow(abs(mwNormal),vec3(8.));
        w/=max(dot(w,vec3(1.)),1e-6);
        return texture2D(wearLayers,point.yz).rgb*w.x
             + texture2D(wearLayers,point.xz).rgb*w.y
             + texture2D(wearLayers,point.xy).rgb*w.z;
      }
    `+shader.fragmentShader;
    // The Atlas uses SkinMask for pigment and SkinWear alpha for chip placement.
    // Tiled batches carry an explicit role plus metric distances to hard edges.
    shader.fragmentShader=shader.fragmentShader.replace("#include <map_fragment>",`
      ${atlas?`
        vec3 surface=texture2D(factorySurface,vMapUv).rgb;
        vec2 skin=texture2D(skinChannels,vMapUv).rg;
        vec3 factory=texture2D(map,vMapUv).rgb;
        diffuseColor.rgb=factory*mix(vec3(1.),diffuseColor.rgb,${paint?"skin.r":"0."});
        diffuseColor.rgb*=mix(.72,1.,clamp((surface.b-.35)/.65,0.,1.));
      `:"#include <map_fragment>"}
    `).replace("#include <roughnessmap_fragment>",`
      #include <roughnessmap_fragment>
      float fieldWear=hangarWear*wearGain;
      vec3 layers=wearSample(mwPoint*${p.scale.toFixed(4)});
      // Broader mask samples preserve tonal variation and airflow streaks at distance.
      vec3 patina=wearSample(mwPoint*.32+vec3(.81,.12,.34));
      vec3 airflow=wearSample(mwPoint*vec3(.073,.83,.83)+vec3(.36,.55,.14));
      float dirt=smoothstep(.28,.47,patina.g+.08*patina.r);
      vec2 press=${plate?plate.mask:panels?"panelField(bodyPoint,abs(mwNormal.yzx))":"vec2(0.)"};
      ${!relief&&["scoutwings","gunshipwings","assaultwings"].includes(record.id)?
        "press*=.22;":""}
      float vulnerable=${atlas?"skin.g":"0."};
      ${edges?`
        float distanceToEdge=min(mwEdge.x,min(mwEdge.y,mwEdge.z));
        vulnerable=max(vulnerable,1.-smoothstep(.0003,${(plate?.chip??.017).toFixed(4)},distanceToEdge));
      `:""}
      float target=${paint?(atlas?"skin.r":"1."):exposed?(atlas?"surface.r":"metalness")+"*"+p.metalWear:"0."};
      float amount=dot(layers*vec3(1.,1.,vulnerable),vec3(${p.weights.join(",")}));
      float damage=min(${p.cap},amount*fieldWear)*target;
      // Keep the larger scuffs legible when the fine masks mip out at hangar zoom.
      float crevice=1.-smoothstep(.34,.96,vColor.r);
      float chip=vulnerable*smoothstep(.24,.52,patina.g+.45*patina.b+.2*layers.r);
      float streak=clamp((airflow.g-.34)*2.4,-.28,.52);
      float weather=min(1.,fieldWear*target*${plate?plate.weather.toFixed(3):"1."});
      ${badge?`
        // Reuse only the maker's wing emblem. Restrict it to the inset end plate.
        vec2 uvBadge=(bodyPoint.xy-tip.xy)/tip.z;
        float feather=texture2D(corvidBadge,(uvBadge*144.+vec2(74.,74.))/vec2(512.,160.)).g;
        float visible=step(tip.w,abs(bodyPoint.z))*step(max(abs(uvBadge.x),abs(uvBadge.y)),.5);
        diffuseColor.rgb=mix(diffuseColor.rgb,stripe,feather*visible*stencilOn*(.86-.41*weather));
      `:""}
      diffuseColor.rgb*=1.-weather*clamp(.48*crevice+.28*dirt+streak-.09,-.15,.72);
      diffuseColor.rgb*=1.-press.x*(.30+.34*weather);
      diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.39,.38,.34),press.y*(.13+.42*weather)*${plate?plate.highlight.toFixed(2):"1."});
      diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.46,.421,.346),chip*fieldWear*${exposed?"0.72":"target"}*.86);
      diffuseColor.rgb=mix(diffuseColor.rgb,vec3(${p.bare.join(",")}),damage*${p.colourWear});
      roughnessFactor=mix(${atlas?"finish<0.?surface.g:finish":"roughnessFactor"},${p.roughness},damage);
      roughnessFactor=clamp(roughnessFactor+weather*(.17*(dirt-.55)+.21*streak)-.14*chip*weather,.08,1.);
      ${plate?`roughnessFactor=clamp(roughnessFactor+.12*press.x-press.y*${plate.polish}*(.28+.34*weather),.08,1.);`:""}
    `).replace("#include <metalnessmap_fragment>",`
      #include <metalnessmap_fragment>
      metalnessFactor=mix(${atlas?"surface.r":"metalnessFactor"},${p.metallic},damage);
    `).replace("#include <normal_fragment_maps>",`
      #include <normal_fragment_maps>
      // Inverted height in metres, layered over the factory tangent normal.
      vec3 dpdx=dFdx(-vViewPosition), dpdy=dFdy(-vViewPosition);
      vec3 rx=cross(dpdy,normal), ry=cross(normal,dpdx);
      float det=dot(dpdx,rx);
      float depth=damage*${p.bump}${plate?"":"+.00264*press.x-.00198*press.y"}
                 +${relief?"weather*.34":"target"}*(.00085*(airflow.g-.34)+.0015*(patina.g-.34))-.0025*vulnerable*target${relief?"*fieldWear":""};
      vec2 slope=vec2(dFdx(depth),dFdy(depth));
      ${relief?`
        // Fold the prefiltered dent normals into the existing tangent frame.
        // Preserve dynamic edge damage and fade all wear out in Clean.
        vec3 samplePoint=mwPoint*${p.scale.toFixed(4)};
        vec3 dg=dentGradient(samplePoint);
        vec2 filtered=vec2(dot(dg,dFdx(samplePoint)),dot(dg,dFdy(samplePoint)));
        float rawDepth=min(${p.cap},dot(layers.xy,vec2(${p.weights.slice(0,2).join(",")})))*${p.bump};
        slope+=.76*weather*(filtered-vec2(dFdx(rawDepth),dFdy(rawDepth)));
      `:""}
      vec3 grad=(slope.x*rx+slope.y*ry)*sign(det);
      normal=normalize(normal+grad/max(abs(det),1e-10));
    `);
  };
}
