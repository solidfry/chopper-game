// Metre-scale frame, stringer and rib layout based on PartForge surface.panel_fields.
// Align in assembled coordinates, then move with each part during explosion.
const styles={
  Arcus:[1.44,.32,.16],
  Switchyard:[1.07,.72,1],
  Corvid:[1,.74,.94],
  Vanta:[1.32,.51,.35]
};
export function panelShader(brand){
  const [scale,keep,fasteners]=styles[brand];
  return `
    vec2 jointLine(vec3 q,vec3 n,vec3 stepSize,float offset,float seed){
      float t=(q.x+offset)/stepSize.x;
      float line=floor(t+.5);
      float d=abs(t-line)*stepSize.x;
      vec2 cells=floor(q.yz/stepSize.yz);
      float rand=fract(52.982*fract(dot(vec3(line+seed,cells),vec3(.06711,.005837,.07217))));
      float slope=1.-smoothstep(.52,.66,n.x);
      float show=step(rand,${keep.toFixed(3)})*slope;
      float aa=max(.002,fwidth(q.x)*.55);
      float seam=1.-smoothstep(.0055-aa,.0055+aa,d);
      float along=n.y<n.z?q.y:q.z;
      float pitch=along-.07*floor(along/.07+.5);
      float r=length(vec2(pitch,d-.024));
      float dome=(1.-smoothstep(.003,.009+aa*.4,r))*(1.-smoothstep(.006,.02,aa));
      return show*vec2(seam*min(1.,.007/aa),dome*${fasteners.toFixed(3)});
    }
    vec2 panelField(vec3 body,vec3 n){
      vec3 q=vec3(-body.z,body.y,-body.x);
      vec3 spacing=vec3(.5,.41,.62)*${scale.toFixed(3)};
      vec2 rib=jointLine(q,n,spacing,.5*spacing.x,11.);
      vec2 stringer=jointLine(q.yzx,n.yzx,spacing.yzx,.11,47.);
      vec2 frame=jointLine(q.zxy,n.zxy,spacing.zxy,0.,91.);
      return max(rib,max(stringer,frame));
    }
  `;
}
