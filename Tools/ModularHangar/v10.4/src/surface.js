import * as T from "three";

// Paint the stencils in assembled coordinates. This keeps the markings on the
// selected part in exploded view without a second mesh or extra wire edges.
// Placement is [aft, height or span, width, height, minimum outboard distance].
export const marks={
  nightfreight:[2.797,.412,.498,.145,.77],
  lifter:[1.712,.131,.397,.114,.87],
  cargo:[2.523,.173,.524,.158,.914],
  halo:[2.504,.131,.466,.157,.599],
  nightfreightcab:[-3.101,.042,.371,.093,1.02],
  liftercab:[-3.168,.392,.351,.109,.731],
  cargocab:[-2.902,.15,.317,.103,.893],
  halocab:[-2.931,-.137,.311,.096,.82],
  nightfreightwings:[.223,2.023,.391,.182,0],
  lifterwings:[.401,1.637,.381,.178,0],
  cargowings:[.372,1.436,.315,.12,0],
  halowings:[1.169,1.656,.312,.157,0],
  scout:[1.392,.116,.327,.111,.35],
  needle:[1.392,.116,.327,.111,.35],
  wisp:[1.392,.116,.327,.111,.35],
  turnstile:[1.408,.116,.376,.116,.35],
  scoutcab:[-1.967,.061,.251,.08,.657],
  needlecab:[-1.447,.128,.199,.064,.694],
  wispcab:[-.915,.203,.203,.069,.688],
  turnstilecab:[-1.933,.021,.248,.081,.66],
  scoutwings:[.124,1.295,.204,.101,0],
  needlewings:[.232,1.2,.14,.082,0],
  wispwings:[.151,1.211,.194,.104,0],
  turnstilewings:[.094,1.16,.219,.114,0],
  gunship:[2.243,.132,.385,.126,.429],
  harrow:[2.156,.183,.404,.132,.412],
  lance:[1.904,.196,.397,.128,.356],
  thirdrail:[2.219,.125,.426,.15,.407],
  gunshipcab:[-3.394,-.088,.255,.086,.39],
  harrowcab:[-2.712,.019,.308,.098,.5],
  tandem:[-1.796,.206,.327,.104,.53],
  visor:[-2.904,-.067,.289,.092,.56],
  gunshipwings:[.518,1.728,.235,.121,0],
  harrowwings:[.655,1.552,.218,.117,0],
  foil:[.533,1.487,.207,.121,0],
  kite:[.814,1.912,.288,.147,0],
  armour:[.508,1.365,.258,.125,0],
  cleat:[.309,1.466,.219,.116,0],
  aegis:[1.864,.153,.439,.142,.58],
  citadel:[1.855,.167,.438,.139,.58],
  aegiscab:[-3.318,.182,.329,.103,.48],
  citadelcab:[-2.379,.031,.348,.111,.935],
  aegiswings:[.386,1.77,.318,.168,0],
  citadelwings:[.554,1.835,.297,.146,0],
  assault:[1.914,.146,.476,.151,.595],
  lockgate:[1.871,.185,.527,.161,.598],
  assaultcab:[-3.25,-.197,.179,.065,.835],
  lockgatecab:[-2.64,.024,.454,.112,.925],
  assaultwings:[.277,2.055,.295,.192,0],
  lockgatewings:[.232,1.574,.364,.192,0]
};
export const stencilOn={value:1};

const masks=new Map();
export function maskFor(record){
  if(masks.has(record.id))return masks.get(record.id);
  const sheet=document.createElement("canvas");
  sheet.width=512;sheet.height=160;
  const c=sheet.getContext("2d");
  c.fillStyle="black";c.fillRect(0,0,512,160);
  // Red is light ink, green follows the player's accent.
  const corvid=record.brand==="Corvid";
  c.fillStyle="#f00";c.textBaseline="middle";c.textAlign="center";
  if(record.slot==="core"){
    c.font="900 76px Arial";
    c.fillText(record.brand.toUpperCase(),316,83,346);
    c.fillStyle="#0f0";
    if(corvid){
      for(const d of [-1,1]){
        c.save();c.translate(74,86);c.scale(d,1);
        for(let i=0;i<3;i++){
          c.beginPath();c.moveTo(5,-18+i*22);c.lineTo(69-i*13,-55+i*26);
          c.lineTo(51-i*13,-29+i*26);c.lineTo(5,-3+i*22);c.fill();
        }
        c.restore();
      }
    }else if(record.brand==="Arcus"){
      c.strokeStyle="#0f0";c.lineWidth=19;
      c.beginPath();c.arc(78,80,51,.18*Math.PI,1.82*Math.PI);c.stroke();
      c.fillRect(68,71,63,18);
    }else if(record.brand==="Vanta"){
      c.beginPath();c.moveTo(9,30);c.lineTo(42,30);c.lineTo(79,90);
      c.lineTo(113,30);c.lineTo(145,30);c.lineTo(89,135);c.lineTo(68,135);c.fill();
    }else{
      for(let i=0;i<3;i++){
        const x=14+37*i;
        c.beginPath();c.moveTo(x,125);c.lineTo(x+28,125);c.lineTo(x+54,38);c.lineTo(x+26,38);c.fill();
      }
    }
  }else if(record.slot==="cab"){
    c.fillStyle="#0f0";c.beginPath();
    c.moveTo(12,80);c.lineTo(116,19);c.lineTo(116,58);c.lineTo(155,58);
    c.lineTo(155,102);c.lineTo(116,102);c.lineTo(116,141);c.fill();
    c.fillStyle="#f00";c.font="900 84px Arial";c.fillText("RESCUE",326,83,301);
  }else{
    c.font="900 76px Arial";c.fillText("NO STEP",256,82,408);
    c.fillStyle="#0f0";for(const y of [17,131])c.fillRect(45,y,422,12);
  }
  const t=new T.CanvasTexture(sheet);
  t.anisotropy=4;
  masks.set(record.id,t);
  return t;
}

export function applyMarks(shader,record,placement=marks[record.id]){
  if(!placement)return;
  const [x,y,w,h,reach]=placement;
  const wing=record.slot==="wings";
  // Some wing tips sweep below the chassis centreline. Use the local
  // upper face normal to keep stencils off the underside, even on a loose wing.
  const swept=wing&&["lifterwings","nightfreightwings","cargowings","halowings","scoutwings","needlewings","wispwings","turnstilewings","gunshipwings","harrowwings","foil","kite","armour","cleat"].includes(record.id);
  if(swept){
    shader.vertexShader="varying float upperFace;\n"+shader.vertexShader.replace("#include <begin_vertex>",
      "#include <begin_vertex>\nupperFace=normal.y;");
    shader.fragmentShader="varying float upperFace;\n"+shader.fragmentShader;
  }
  Object.assign(shader.uniforms,{serviceMask:{value:maskFor(record)},stencilOn,
    markRegion:{value:new T.Vector4(x,y,w,h)},markReach:{value:reach}});
  shader.fragmentShader=`
    uniform sampler2D serviceMask;
    uniform vec4 markRegion;
    uniform float markReach, stencilOn;
  `+shader.fragmentShader.replace("#include <roughnessmap_fragment>",`
    #include <roughnessmap_fragment>
    vec2 st=${wing?"vec2(bodyPoint.x,abs(bodyPoint.z))":"bodyPoint.xy"};
    vec2 printUv=(st-markRegion.xy)/markRegion.zw;
    ${wing?"":"printUv.x*=sign(bodyPoint.z);"}
    vec2 pigment=texture2D(serviceMask,printUv+.5).rg;
    float showPrint=stencilOn*step(markReach,abs(bodyPoint.z))*step(max(abs(printUv.x),abs(printUv.y)),.5);
    ${swept?"showPrint*=step(.5,upperFace);":wing?(record.id==="citadelwings"||record.id==="aegiswings"?"showPrint*=step(.004,bodyPoint.y);":"showPrint*=step(.05,bodyPoint.y);"):""}
    vec3 enamel=mix(vec3(.78,.765,.665),vec3(.022,.027,.033),
                    smoothstep(.27,.61,dot(diffuseColor.rgb,vec3(.21,.72,.07))));
    showPrint*=clamp(.91-fieldWear*(.16+.72*dirt),0.,1.);
    diffuseColor.rgb=mix(diffuseColor.rgb,enamel,pigment.r*showPrint);
    diffuseColor.rgb=mix(diffuseColor.rgb,stripe,pigment.g*showPrint);
  `);
}
