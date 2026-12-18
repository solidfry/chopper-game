import * as T from "three";
import cabins from "./interiors.json";

// Thin laminated panes. The rim map carries both the seal normal and the
// coverage of the clear aperture, so the seal stays opaque at every angle.
export function glaze(o,record,seal){
  const m=o.material;
  m.transparent=true;
  m.depthWrite=true;
  m.side=T.FrontSide;
  m.metalness=0;
  const optics=cabins.glazing[record.brand];
  const transmission=seal?optics.transmission:.18;
  m.roughness=optics.roughness;
  m.envMapIntensity=.28;
  m.color.setRGB(...optics.tint);
  m.customProgramCacheKey=()=>"v134/window/"+!!seal+"/"+record.brand;
  m.onBeforeCompile=shader=>{
    shader.fragmentShader=shader.fragmentShader.replace("#include <roughnessmap_fragment>",`
      #include <roughnessmap_fragment>
      float pane=${seal?"smoothstep(.26,.985,texture2D(normalMap,vNormalMapUv).a)":"1."};
      roughnessFactor=mix(.435,roughnessFactor,pane);
      diffuseColor.rgb=mix(vec3(.012,.017,.024),diffuseColor.rgb,pane);
    `).replace("#include <opaque_fragment>",`
      vec3 eye=isOrthographic?vec3(0.,0.,1.):normalize(vViewPosition);
      vec3 ray=inverseTransformDirection(reflect(-eye,normal),viewMatrix);
      float cosEye=clamp(dot(eye,normal),0.,1.);
      float fresnel=.04+.96*pow(1.-cosEye,5.);
      // Soft north light and a warm opposite wall. Use the same world
      // directions on every pane, independent of the cabin's local axes.
      float sky=smoothstep(-.24,.50,ray.y);
      vec3 field=mix(vec3(.021,.032,.045),vec3(.23,.40,.62),sky);
      field+=vec3(.13,.19,.22)*exp(-abs(ray.y-.09)*9.);
      field+=vec3(.38,.31,.24)*smoothstep(.61,.99,dot(ray,vec3(.83,.44,-.34)));
      // Reflected roof panel with a narrow return. Filter the edges in
      // screen space and taper the light at the ends of the panel.
      float slope=ray.y+.21*ray.x;
      float blur=min(.18,.012+roughnessFactor*.16+fwidth(slope));
      float span=1.-smoothstep(.43,.89,abs(ray.x+.13));
      float key=1.-smoothstep(.052-blur,.052+blur,abs(slope-.405));
      float strip=1.-smoothstep(.0,blur+.019,abs(slope-.291));
      field+=vec3(3.8,4.8,5.8)*span*(key+.32*strip);
      // Keep the grazing reflection visible while the view through the
      // laminate falls away. The rubber seal never inherits transparency.
      float through=(1.-fresnel)*${transmission.toFixed(3)};
      vec3 direct=outgoingLight/(1.+outgoingLight*1.85);
      vec3 reflected=direct*.56+field*fresnel/max(1.-through,.25);
      outgoingLight=mix(outgoingLight*.42,reflected,pane);
      diffuseColor.a=1.-pane*through;
      #include <opaque_fragment>
    `);
  };
}

export function cabin(body,record){
  const part=cabins.parts[record.id];
  if(!part)return;
  // A view through the pane can also hit the far fuselage, floor or
  // mounting face. Reuse their reverse sides so wings never show through.
  const walls=[];
  const inner=new T.MeshBasicMaterial({side:T.BackSide,color:0x0b1822});
  inner.name="interior";
  body.traverse(o=>{
    if(o.isMesh&&["glass","shell","dark","joint"].includes(o.material.name))walls.push(o);
  });
  for(const wall of walls){
    let geometry=wall.geometry;
    if(record.id==="cargocab"&&wall.material.name==="dark"){
      // Only the interior copy loses its mating face. Keep the external
      // cap on the actual part so exploded and detached views stay closed.
      const indices=geometry.index.array, p=geometry.attributes.position;
      const keep=[];
      for(let i=0;i<indices.length;i+=3){
        const a=indices[i],b=indices[i+1],c=indices[i+2];
        if(Math.max(Math.abs(p.getX(a)),Math.abs(p.getX(b)),Math.abs(p.getX(c)))>1e-5)
          keep.push(a,b,c);
      }
      if(indices.length-keep.length!==62*3)throw Error("Cargo socket topology changed");
      geometry=new T.BufferGeometry();
      geometry.setAttribute("position",p);
      geometry.setIndex(keep);
    }
    const lining=new T.Mesh(geometry,inner);
    lining.name="Cabin lining";
    wall.add(lining);
  }
  const {points,faces}=part;
  const positions=[],colours=[],lamps=[];
  for(const [shade,...tri] of faces)for(const i of tri){
    positions.push(...points[i]);
    colours.push(...cabins.palette[shade]);
    lamps.push(cabins.emission[shade]);
  }
  const geo=new T.BufferGeometry();
  geo.setAttribute("position",new T.Float32BufferAttribute(positions,3));
  geo.setAttribute("color",new T.Float32BufferAttribute(colours,3));
  geo.setAttribute("lamp",new T.Float32BufferAttribute(lamps,1));
  geo.computeVertexNormals();
  // One draw call for the whole insert. Shade the lower seat and footwell
  // with ambient occlusion, leaving the avionics independently lit.
  const fabric=new T.MeshStandardMaterial({vertexColors:true,roughness:.74,envMapIntensity:.23});
  fabric.onBeforeCompile=shader=>{
    shader.vertexShader="attribute float lamp; varying vec2 deck;\n"+shader.vertexShader.replace(
      "#include <begin_vertex>","#include <begin_vertex>\ndeck=vec2(lamp,position.y);");
    shader.fragmentShader="varying vec2 deck;\n"+shader.fragmentShader.replace("#include <opaque_fragment>",`
      float ambient=mix(.27,.8,smoothstep(-.28,.82,deck.y));
      outgoingLight=outgoingLight*ambient+vColor.rgb*deck.x;
      #include <opaque_fragment>
    `);
  };
  const seats=new T.Mesh(geo,fabric);
  seats.name="Flight deck";
  seats.material.name="interior";
  body.add(seats);
}
