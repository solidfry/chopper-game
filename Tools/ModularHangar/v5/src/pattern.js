import * as T from "three";

// Sample assembled coordinates, even for a loose part in exploded view.
// The patterns are symmetric across local Z for paired M2 parts.
const design = {value:0}, stripe = {value:new T.Color()}, base = {value:new T.Color()};
export function setPattern(state){
  design.value=({pinstripe:1,rally:2,shard:3})[state.pattern]||0;
  stripe.value.set(state.accent);
  base.value.set(state.secondary);
}

export function applyPattern(shader,mount){
  Object.assign(shader.uniforms,{design,stripe,baseCoat:base,atMount:{value:new T.Vector3(...mount)}});
  shader.vertexShader='varying vec3 bodyPoint; uniform vec3 atMount;\n'+shader.vertexShader.replace(
    '#include <begin_vertex>','#include <begin_vertex>\nbodyPoint = position + atMount;');
  shader.fragmentShader=`
    varying vec3 bodyPoint;
    uniform vec3 stripe,baseCoat;
    uniform int design;
    float inkBand(float d,float radius){
      float aa=max(.001, .55*fwidth(d));
      return 1.0-smoothstep(radius-aa,radius+aa,abs(d));
    }
  `+shader.fragmentShader.replace('#include <color_fragment>',`
    #include <color_fragment>
    float aft=bodyPoint.x;
    float height=bodyPoint.y;
    float span=abs(bodyPoint.z);
    float line=height-.07-.035*aft+.018*span;
    vec3 coat=diffuseColor.rgb;
    // Fine accent over a dark sill, raised across the engine covers.
    if(design==1){
      float seam=min(abs(line),abs(line-.54));
      coat=mix(coat,baseCoat,inkBand(seam,.06));
      coat=mix(coat,stripe,inkBand(seam,.022));
    }else if(design==2){
      float sweep=aft-height*.73+.23*span;
      float seam=min(abs(sweep+.12),abs(sweep-4.32));
      coat=mix(coat,baseCoat,inkBand(seam,.58));
      coat=mix(coat,stripe,max(inkBand(seam,.34),inkBand(seam-.47,.044)));
      coat=mix(coat,stripe,inkBand(span-.22,.085)*smoothstep(.25,.48,height));
    }else if(design==3){
      float cut=aft-.87*height+.27*span;
      float edge=fract(cut*.354+.37);
      float facet=height+.16*span-.052*aft;
      if(edge<.48 && facet<.64-edge*.82)coat=baseCoat;
      if(edge>.47 && facet>.64-edge*.82)coat=mix(coat,baseCoat,.57);
      if(edge>.41 && edge<.48 && facet<.64-edge*.82)coat=stripe;
      if(edge>.63 && facet<.58-edge*.82)coat=stripe;
    }
    diffuseColor.rgb=coat;
  `);
}

