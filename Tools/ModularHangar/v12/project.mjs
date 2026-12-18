import * as T from "three";

// Keep the kit's vertex splits for normals, seams, edge distances and colour.
// Duplicate a point only if adjacent faces require different projection axes.
export function project(geo,mount,style,faces,bits){
  const pos=geo.attributes.position;
  if(!geo.index||geo.index.count!==3*faces)throw Error("Rebake panel coverage after geometry changes");
  const active=atob(bits);
  const index=geo.index.array;
  const lookup=new Int32Array(pos.count*4).fill(-1);
  const sources=[],axes=[],corners=[];
  const a=new T.Vector3(),b=new T.Vector3(),c=new T.Vector3();
  for(let face=0;face<faces;face++){
    const i=face*3;
    let axis=3;
    if(active.charCodeAt(face>>3)&(1<<(face&7))){
      a.fromBufferAttribute(pos,index[i]);
      b.fromBufferAttribute(pos,index[i+1]).sub(a);
      c.fromBufferAttribute(pos,index[i+2]).sub(a);
      b.cross(c);
      const x=Math.abs(b.x),y=Math.abs(b.y),z=Math.abs(b.z);
      axis=x>=y&&x>=z?0:y>=z?1:2;
      if(style.origin&&axis!==2)axis=3;
    }
    for(let j=i;j<i+3;j++){
      const key=index[j]*4+axis;
      if(lookup[key]<0){
        lookup[key]=sources.length;
        sources.push(index[j]);
        axes.push(axis);
      }
      corners.push(lookup[key]);
    }
  }
  const g=new T.BufferGeometry();
  g.setIndex(corners);
  for(const [name,attr] of Object.entries(geo.attributes)){
    const out=new T.BufferAttribute(new attr.array.constructor(sources.length*attr.itemSize),
      attr.itemSize,attr.normalized);
    for(let i=0;i<sources.length;i++)out.copyAt(i,attr,sources[i]);
    g.setAttribute(name,out);
  }
  const uv=new T.BufferAttribute(new Float32Array(2*sources.length),2);
  for(let j=0;j<sources.length;j++){
    const axis=axes[j];
    if(axis===3)continue;
    a.fromBufferAttribute(pos,sources[j]);
    a.x+=mount[0]; a.y+=mount[1]; a.z+=mount[2];
    if(style.origin)uv.setXY(j,(-a.x-style.origin[0])/style.span[0],a.y/style.span[1]);
    // Mirror the span across the centreline so both halves of a one-piece
    // body sample the same panels. A signed span put seams on one side only.
    else uv.setXY(j,(axis===0?Math.abs(a.z):a.x)/style.span[0],(axis===1?Math.abs(a.z):a.y)/style.span[1]);
  }
  g.setAttribute("uv1",uv);
  return g;
}
