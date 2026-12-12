(()=>{/**
 * @license
 * Copyright 2010-2025 Three.js Authors
 * SPDX-License-Identifier: MIT
 */var Vn={LEFT:0,MIDDLE:1,RIGHT:2,ROTATE:0,DOLLY:1,PAN:2},Hn={ROTATE:0,PAN:1,DOLLY_PAN:2,DOLLY_ROTATE:3},Ko=0,ba=1,jo=2;var Ea=1,Qo=2,cn=3,Mn=0,we=1,hn=2,bn=0,ti=1,Ta=2,wa=3,Aa=4,t1=5,On=100,e1=101,n1=102,i1=103,s1=104,r1=200,a1=201,o1=202,l1=203,cr=204,hr=205,c1=206,h1=207,u1=208,d1=209,f1=210,p1=211,m1=212,g1=213,_1=214,Nr=0,Fr=1,Or=2,ei=3,Br=4,zr=5,kr=6,Vr=7,Ca=0,x1=1,y1=2,En=0,v1=1,M1=2,S1=3,b1=4,E1=5,T1=6,w1=7;var Ra=300,li=301,ci=302,Hr=303,Gr=304,Ps=306,ur=1e3,Fn=1001,dr=1002,qe=1003,A1=1004;var Ds=1005;var tn=1006,Wr=1007;var Gn=1008;var sn=1009,Ia=1010,Pa=1011,Vi=1012,Xr=1013,Wn=1014,un=1015,Hi=1016,qr=1017,Yr=1018,Gi=1020,Da=35902,La=35899,Ua=1021,Na=1022,Je=1023,Li=1026,Wi=1027,Fa=1028,Zr=1029,Oa=1030,Jr=1031;var $r=1033,Ls=33776,Us=33777,Ns=33778,Fs=33779,Kr=35840,jr=35841,Qr=35842,t0=35843,e0=36196,n0=37492,i0=37496,s0=37808,r0=37809,a0=37810,o0=37811,l0=37812,c0=37813,h0=37814,u0=37815,d0=37816,f0=37817,p0=37818,m0=37819,g0=37820,_0=37821,x0=36492,y0=36494,v0=36495,M0=36283,S0=36284,b0=36285,E0=36286;var ls=2300,fr=2301,lr=2302,ma=2400,ga=2401,_a=2402;var C1=3200,R1=3201;var Ba=0,I1=1,Tn="",Fe="srgb",ni="srgb-linear",cs="linear",Yt="srgb";var Qn=7680;var xa=519,P1=512,D1=513,L1=514,za=515,U1=516,N1=517,F1=518,O1=519,ya=35044;var ka="300 es",Qe=2e3,hs=2001;var an=class{addEventListener(t,e){this._listeners===void 0&&(this._listeners={});let n=this._listeners;n[t]===void 0&&(n[t]=[]),n[t].indexOf(e)===-1&&n[t].push(e)}hasEventListener(t,e){let n=this._listeners;return n===void 0?!1:n[t]!==void 0&&n[t].indexOf(e)!==-1}removeEventListener(t,e){let n=this._listeners;if(n===void 0)return;let s=n[t];if(s!==void 0){let r=s.indexOf(e);r!==-1&&s.splice(r,1)}}dispatchEvent(t){let e=this._listeners;if(e===void 0)return;let n=e[t.type];if(n!==void 0){t.target=this;let s=n.slice(0);for(let r=0,a=s.length;r<a;r++)s[r].call(this,t);t.target=null}}},ye=["00","01","02","03","04","05","06","07","08","09","0a","0b","0c","0d","0e","0f","10","11","12","13","14","15","16","17","18","19","1a","1b","1c","1d","1e","1f","20","21","22","23","24","25","26","27","28","29","2a","2b","2c","2d","2e","2f","30","31","32","33","34","35","36","37","38","39","3a","3b","3c","3d","3e","3f","40","41","42","43","44","45","46","47","48","49","4a","4b","4c","4d","4e","4f","50","51","52","53","54","55","56","57","58","59","5a","5b","5c","5d","5e","5f","60","61","62","63","64","65","66","67","68","69","6a","6b","6c","6d","6e","6f","70","71","72","73","74","75","76","77","78","79","7a","7b","7c","7d","7e","7f","80","81","82","83","84","85","86","87","88","89","8a","8b","8c","8d","8e","8f","90","91","92","93","94","95","96","97","98","99","9a","9b","9c","9d","9e","9f","a0","a1","a2","a3","a4","a5","a6","a7","a8","a9","aa","ab","ac","ad","ae","af","b0","b1","b2","b3","b4","b5","b6","b7","b8","b9","ba","bb","bc","bd","be","bf","c0","c1","c2","c3","c4","c5","c6","c7","c8","c9","ca","cb","cc","cd","ce","cf","d0","d1","d2","d3","d4","d5","d6","d7","d8","d9","da","db","dc","dd","de","df","e0","e1","e2","e3","e4","e5","e6","e7","e8","e9","ea","eb","ec","ed","ee","ef","f0","f1","f2","f3","f4","f5","f6","f7","f8","f9","fa","fb","fc","fd","fe","ff"],Ao=1234567,as=Math.PI/180,Ui=180/Math.PI;function Xi(){let i=Math.random()*4294967295|0,t=Math.random()*4294967295|0,e=Math.random()*4294967295|0,n=Math.random()*4294967295|0;return(ye[i&255]+ye[i>>8&255]+ye[i>>16&255]+ye[i>>24&255]+"-"+ye[t&255]+ye[t>>8&255]+"-"+ye[t>>16&15|64]+ye[t>>24&255]+"-"+ye[e&63|128]+ye[e>>8&255]+"-"+ye[e>>16&255]+ye[e>>24&255]+ye[n&255]+ye[n>>8&255]+ye[n>>16&255]+ye[n>>24&255]).toLowerCase()}function Bt(i,t,e){return Math.max(t,Math.min(e,i))}function Va(i,t){return(i%t+t)%t}function Ol(i,t,e,n,s){return n+(i-t)*(s-n)/(e-t)}function Bl(i,t,e){return i!==t?(e-i)/(t-i):0}function os(i,t,e){return(1-e)*i+e*t}function zl(i,t,e,n){return os(i,t,1-Math.exp(-e*n))}function kl(i,t=1){return t-Math.abs(Va(i,t*2)-t)}function Vl(i,t,e){return i<=t?0:i>=e?1:(i=(i-t)/(e-t),i*i*(3-2*i))}function Hl(i,t,e){return i<=t?0:i>=e?1:(i=(i-t)/(e-t),i*i*i*(i*(i*6-15)+10))}function Gl(i,t){return i+Math.floor(Math.random()*(t-i+1))}function Wl(i,t){return i+Math.random()*(t-i)}function Xl(i){return i*(.5-Math.random())}function ql(i){i!==void 0&&(Ao=i);let t=Ao+=1831565813;return t=Math.imul(t^t>>>15,t|1),t^=t+Math.imul(t^t>>>7,t|61),((t^t>>>14)>>>0)/4294967296}function Yl(i){return i*as}function Zl(i){return i*Ui}function Jl(i){return(i&i-1)===0&&i!==0}function $l(i){return Math.pow(2,Math.ceil(Math.log(i)/Math.LN2))}function Kl(i){return Math.pow(2,Math.floor(Math.log(i)/Math.LN2))}function jl(i,t,e,n,s){let r=Math.cos,a=Math.sin,o=r(e/2),c=a(e/2),l=r((t+n)/2),h=a((t+n)/2),d=r((t-n)/2),f=a((t-n)/2),p=r((n-t)/2),_=a((n-t)/2);switch(s){case"XYX":i.set(o*h,c*d,c*f,o*l);break;case"YZY":i.set(c*f,o*h,c*d,o*l);break;case"ZXZ":i.set(c*d,c*f,o*h,o*l);break;case"XZX":i.set(o*h,c*_,c*p,o*l);break;case"YXY":i.set(c*p,o*h,c*_,o*l);break;case"ZYZ":i.set(c*_,c*p,o*h,o*l);break;default:console.warn("THREE.MathUtils: .setQuaternionFromProperEuler() encountered an unknown order: "+s)}}function Pi(i,t){switch(t.constructor){case Float32Array:return i;case Uint32Array:return i/4294967295;case Uint16Array:return i/65535;case Uint8Array:return i/255;case Int32Array:return Math.max(i/2147483647,-1);case Int16Array:return Math.max(i/32767,-1);case Int8Array:return Math.max(i/127,-1);default:throw new Error("Invalid component type.")}}function Ee(i,t){switch(t.constructor){case Float32Array:return i;case Uint32Array:return Math.round(i*4294967295);case Uint16Array:return Math.round(i*65535);case Uint8Array:return Math.round(i*255);case Int32Array:return Math.round(i*2147483647);case Int16Array:return Math.round(i*32767);case Int8Array:return Math.round(i*127);default:throw new Error("Invalid component type.")}}var qi={DEG2RAD:as,RAD2DEG:Ui,generateUUID:Xi,clamp:Bt,euclideanModulo:Va,mapLinear:Ol,inverseLerp:Bl,lerp:os,damp:zl,pingpong:kl,smoothstep:Vl,smootherstep:Hl,randInt:Gl,randFloat:Wl,randFloatSpread:Xl,seededRandom:ql,degToRad:Yl,radToDeg:Zl,isPowerOfTwo:Jl,ceilPowerOfTwo:$l,floorPowerOfTwo:Kl,setQuaternionFromProperEuler:jl,normalize:Ee,denormalize:Pi},It=class i{constructor(t=0,e=0){i.prototype.isVector2=!0,this.x=t,this.y=e}get width(){return this.x}set width(t){this.x=t}get height(){return this.y}set height(t){this.y=t}set(t,e){return this.x=t,this.y=e,this}setScalar(t){return this.x=t,this.y=t,this}setX(t){return this.x=t,this}setY(t){return this.y=t,this}setComponent(t,e){switch(t){case 0:this.x=e;break;case 1:this.y=e;break;default:throw new Error("index is out of range: "+t)}return this}getComponent(t){switch(t){case 0:return this.x;case 1:return this.y;default:throw new Error("index is out of range: "+t)}}clone(){return new this.constructor(this.x,this.y)}copy(t){return this.x=t.x,this.y=t.y,this}add(t){return this.x+=t.x,this.y+=t.y,this}addScalar(t){return this.x+=t,this.y+=t,this}addVectors(t,e){return this.x=t.x+e.x,this.y=t.y+e.y,this}addScaledVector(t,e){return this.x+=t.x*e,this.y+=t.y*e,this}sub(t){return this.x-=t.x,this.y-=t.y,this}subScalar(t){return this.x-=t,this.y-=t,this}subVectors(t,e){return this.x=t.x-e.x,this.y=t.y-e.y,this}multiply(t){return this.x*=t.x,this.y*=t.y,this}multiplyScalar(t){return this.x*=t,this.y*=t,this}divide(t){return this.x/=t.x,this.y/=t.y,this}divideScalar(t){return this.multiplyScalar(1/t)}applyMatrix3(t){let e=this.x,n=this.y,s=t.elements;return this.x=s[0]*e+s[3]*n+s[6],this.y=s[1]*e+s[4]*n+s[7],this}min(t){return this.x=Math.min(this.x,t.x),this.y=Math.min(this.y,t.y),this}max(t){return this.x=Math.max(this.x,t.x),this.y=Math.max(this.y,t.y),this}clamp(t,e){return this.x=Bt(this.x,t.x,e.x),this.y=Bt(this.y,t.y,e.y),this}clampScalar(t,e){return this.x=Bt(this.x,t,e),this.y=Bt(this.y,t,e),this}clampLength(t,e){let n=this.length();return this.divideScalar(n||1).multiplyScalar(Bt(n,t,e))}floor(){return this.x=Math.floor(this.x),this.y=Math.floor(this.y),this}ceil(){return this.x=Math.ceil(this.x),this.y=Math.ceil(this.y),this}round(){return this.x=Math.round(this.x),this.y=Math.round(this.y),this}roundToZero(){return this.x=Math.trunc(this.x),this.y=Math.trunc(this.y),this}negate(){return this.x=-this.x,this.y=-this.y,this}dot(t){return this.x*t.x+this.y*t.y}cross(t){return this.x*t.y-this.y*t.x}lengthSq(){return this.x*this.x+this.y*this.y}length(){return Math.sqrt(this.x*this.x+this.y*this.y)}manhattanLength(){return Math.abs(this.x)+Math.abs(this.y)}normalize(){return this.divideScalar(this.length()||1)}angle(){return Math.atan2(-this.y,-this.x)+Math.PI}angleTo(t){let e=Math.sqrt(this.lengthSq()*t.lengthSq());if(e===0)return Math.PI/2;let n=this.dot(t)/e;return Math.acos(Bt(n,-1,1))}distanceTo(t){return Math.sqrt(this.distanceToSquared(t))}distanceToSquared(t){let e=this.x-t.x,n=this.y-t.y;return e*e+n*n}manhattanDistanceTo(t){return Math.abs(this.x-t.x)+Math.abs(this.y-t.y)}setLength(t){return this.normalize().multiplyScalar(t)}lerp(t,e){return this.x+=(t.x-this.x)*e,this.y+=(t.y-this.y)*e,this}lerpVectors(t,e,n){return this.x=t.x+(e.x-t.x)*n,this.y=t.y+(e.y-t.y)*n,this}equals(t){return t.x===this.x&&t.y===this.y}fromArray(t,e=0){return this.x=t[e],this.y=t[e+1],this}toArray(t=[],e=0){return t[e]=this.x,t[e+1]=this.y,t}fromBufferAttribute(t,e){return this.x=t.getX(e),this.y=t.getY(e),this}rotateAround(t,e){let n=Math.cos(e),s=Math.sin(e),r=this.x-t.x,a=this.y-t.y;return this.x=r*n-a*s+t.x,this.y=r*s+a*n+t.y,this}random(){return this.x=Math.random(),this.y=Math.random(),this}*[Symbol.iterator](){yield this.x,yield this.y}},Ye=class{constructor(t=0,e=0,n=0,s=1){this.isQuaternion=!0,this._x=t,this._y=e,this._z=n,this._w=s}static slerpFlat(t,e,n,s,r,a,o){let c=n[s+0],l=n[s+1],h=n[s+2],d=n[s+3],f=r[a+0],p=r[a+1],_=r[a+2],y=r[a+3];if(o===0){t[e+0]=c,t[e+1]=l,t[e+2]=h,t[e+3]=d;return}if(o===1){t[e+0]=f,t[e+1]=p,t[e+2]=_,t[e+3]=y;return}if(d!==y||c!==f||l!==p||h!==_){let m=1-o,u=c*f+l*p+h*_+d*y,w=u>=0?1:-1,T=1-u*u;if(T>Number.EPSILON){let R=Math.sqrt(T),A=Math.atan2(R,u*w);m=Math.sin(m*A)/R,o=Math.sin(o*A)/R}let b=o*w;if(c=c*m+f*b,l=l*m+p*b,h=h*m+_*b,d=d*m+y*b,m===1-o){let R=1/Math.sqrt(c*c+l*l+h*h+d*d);c*=R,l*=R,h*=R,d*=R}}t[e]=c,t[e+1]=l,t[e+2]=h,t[e+3]=d}static multiplyQuaternionsFlat(t,e,n,s,r,a){let o=n[s],c=n[s+1],l=n[s+2],h=n[s+3],d=r[a],f=r[a+1],p=r[a+2],_=r[a+3];return t[e]=o*_+h*d+c*p-l*f,t[e+1]=c*_+h*f+l*d-o*p,t[e+2]=l*_+h*p+o*f-c*d,t[e+3]=h*_-o*d-c*f-l*p,t}get x(){return this._x}set x(t){this._x=t,this._onChangeCallback()}get y(){return this._y}set y(t){this._y=t,this._onChangeCallback()}get z(){return this._z}set z(t){this._z=t,this._onChangeCallback()}get w(){return this._w}set w(t){this._w=t,this._onChangeCallback()}set(t,e,n,s){return this._x=t,this._y=e,this._z=n,this._w=s,this._onChangeCallback(),this}clone(){return new this.constructor(this._x,this._y,this._z,this._w)}copy(t){return this._x=t.x,this._y=t.y,this._z=t.z,this._w=t.w,this._onChangeCallback(),this}setFromEuler(t,e=!0){let n=t._x,s=t._y,r=t._z,a=t._order,o=Math.cos,c=Math.sin,l=o(n/2),h=o(s/2),d=o(r/2),f=c(n/2),p=c(s/2),_=c(r/2);switch(a){case"XYZ":this._x=f*h*d+l*p*_,this._y=l*p*d-f*h*_,this._z=l*h*_+f*p*d,this._w=l*h*d-f*p*_;break;case"YXZ":this._x=f*h*d+l*p*_,this._y=l*p*d-f*h*_,this._z=l*h*_-f*p*d,this._w=l*h*d+f*p*_;break;case"ZXY":this._x=f*h*d-l*p*_,this._y=l*p*d+f*h*_,this._z=l*h*_+f*p*d,this._w=l*h*d-f*p*_;break;case"ZYX":this._x=f*h*d-l*p*_,this._y=l*p*d+f*h*_,this._z=l*h*_-f*p*d,this._w=l*h*d+f*p*_;break;case"YZX":this._x=f*h*d+l*p*_,this._y=l*p*d+f*h*_,this._z=l*h*_-f*p*d,this._w=l*h*d-f*p*_;break;case"XZY":this._x=f*h*d-l*p*_,this._y=l*p*d-f*h*_,this._z=l*h*_+f*p*d,this._w=l*h*d+f*p*_;break;default:console.warn("THREE.Quaternion: .setFromEuler() encountered an unknown order: "+a)}return e===!0&&this._onChangeCallback(),this}setFromAxisAngle(t,e){let n=e/2,s=Math.sin(n);return this._x=t.x*s,this._y=t.y*s,this._z=t.z*s,this._w=Math.cos(n),this._onChangeCallback(),this}setFromRotationMatrix(t){let e=t.elements,n=e[0],s=e[4],r=e[8],a=e[1],o=e[5],c=e[9],l=e[2],h=e[6],d=e[10],f=n+o+d;if(f>0){let p=.5/Math.sqrt(f+1);this._w=.25/p,this._x=(h-c)*p,this._y=(r-l)*p,this._z=(a-s)*p}else if(n>o&&n>d){let p=2*Math.sqrt(1+n-o-d);this._w=(h-c)/p,this._x=.25*p,this._y=(s+a)/p,this._z=(r+l)/p}else if(o>d){let p=2*Math.sqrt(1+o-n-d);this._w=(r-l)/p,this._x=(s+a)/p,this._y=.25*p,this._z=(c+h)/p}else{let p=2*Math.sqrt(1+d-n-o);this._w=(a-s)/p,this._x=(r+l)/p,this._y=(c+h)/p,this._z=.25*p}return this._onChangeCallback(),this}setFromUnitVectors(t,e){let n=t.dot(e)+1;return n<1e-8?(n=0,Math.abs(t.x)>Math.abs(t.z)?(this._x=-t.y,this._y=t.x,this._z=0,this._w=n):(this._x=0,this._y=-t.z,this._z=t.y,this._w=n)):(this._x=t.y*e.z-t.z*e.y,this._y=t.z*e.x-t.x*e.z,this._z=t.x*e.y-t.y*e.x,this._w=n),this.normalize()}angleTo(t){return 2*Math.acos(Math.abs(Bt(this.dot(t),-1,1)))}rotateTowards(t,e){let n=this.angleTo(t);if(n===0)return this;let s=Math.min(1,e/n);return this.slerp(t,s),this}identity(){return this.set(0,0,0,1)}invert(){return this.conjugate()}conjugate(){return this._x*=-1,this._y*=-1,this._z*=-1,this._onChangeCallback(),this}dot(t){return this._x*t._x+this._y*t._y+this._z*t._z+this._w*t._w}lengthSq(){return this._x*this._x+this._y*this._y+this._z*this._z+this._w*this._w}length(){return Math.sqrt(this._x*this._x+this._y*this._y+this._z*this._z+this._w*this._w)}normalize(){let t=this.length();return t===0?(this._x=0,this._y=0,this._z=0,this._w=1):(t=1/t,this._x=this._x*t,this._y=this._y*t,this._z=this._z*t,this._w=this._w*t),this._onChangeCallback(),this}multiply(t){return this.multiplyQuaternions(this,t)}premultiply(t){return this.multiplyQuaternions(t,this)}multiplyQuaternions(t,e){let n=t._x,s=t._y,r=t._z,a=t._w,o=e._x,c=e._y,l=e._z,h=e._w;return this._x=n*h+a*o+s*l-r*c,this._y=s*h+a*c+r*o-n*l,this._z=r*h+a*l+n*c-s*o,this._w=a*h-n*o-s*c-r*l,this._onChangeCallback(),this}slerp(t,e){if(e===0)return this;if(e===1)return this.copy(t);let n=this._x,s=this._y,r=this._z,a=this._w,o=a*t._w+n*t._x+s*t._y+r*t._z;if(o<0?(this._w=-t._w,this._x=-t._x,this._y=-t._y,this._z=-t._z,o=-o):this.copy(t),o>=1)return this._w=a,this._x=n,this._y=s,this._z=r,this;let c=1-o*o;if(c<=Number.EPSILON){let p=1-e;return this._w=p*a+e*this._w,this._x=p*n+e*this._x,this._y=p*s+e*this._y,this._z=p*r+e*this._z,this.normalize(),this}let l=Math.sqrt(c),h=Math.atan2(l,o),d=Math.sin((1-e)*h)/l,f=Math.sin(e*h)/l;return this._w=a*d+this._w*f,this._x=n*d+this._x*f,this._y=s*d+this._y*f,this._z=r*d+this._z*f,this._onChangeCallback(),this}slerpQuaternions(t,e,n){return this.copy(t).slerp(e,n)}random(){let t=2*Math.PI*Math.random(),e=2*Math.PI*Math.random(),n=Math.random(),s=Math.sqrt(1-n),r=Math.sqrt(n);return this.set(s*Math.sin(t),s*Math.cos(t),r*Math.sin(e),r*Math.cos(e))}equals(t){return t._x===this._x&&t._y===this._y&&t._z===this._z&&t._w===this._w}fromArray(t,e=0){return this._x=t[e],this._y=t[e+1],this._z=t[e+2],this._w=t[e+3],this._onChangeCallback(),this}toArray(t=[],e=0){return t[e]=this._x,t[e+1]=this._y,t[e+2]=this._z,t[e+3]=this._w,t}fromBufferAttribute(t,e){return this._x=t.getX(e),this._y=t.getY(e),this._z=t.getZ(e),this._w=t.getW(e),this._onChangeCallback(),this}toJSON(){return this.toArray()}_onChange(t){return this._onChangeCallback=t,this}_onChangeCallback(){}*[Symbol.iterator](){yield this._x,yield this._y,yield this._z,yield this._w}},U=class i{constructor(t=0,e=0,n=0){i.prototype.isVector3=!0,this.x=t,this.y=e,this.z=n}set(t,e,n){return n===void 0&&(n=this.z),this.x=t,this.y=e,this.z=n,this}setScalar(t){return this.x=t,this.y=t,this.z=t,this}setX(t){return this.x=t,this}setY(t){return this.y=t,this}setZ(t){return this.z=t,this}setComponent(t,e){switch(t){case 0:this.x=e;break;case 1:this.y=e;break;case 2:this.z=e;break;default:throw new Error("index is out of range: "+t)}return this}getComponent(t){switch(t){case 0:return this.x;case 1:return this.y;case 2:return this.z;default:throw new Error("index is out of range: "+t)}}clone(){return new this.constructor(this.x,this.y,this.z)}copy(t){return this.x=t.x,this.y=t.y,this.z=t.z,this}add(t){return this.x+=t.x,this.y+=t.y,this.z+=t.z,this}addScalar(t){return this.x+=t,this.y+=t,this.z+=t,this}addVectors(t,e){return this.x=t.x+e.x,this.y=t.y+e.y,this.z=t.z+e.z,this}addScaledVector(t,e){return this.x+=t.x*e,this.y+=t.y*e,this.z+=t.z*e,this}sub(t){return this.x-=t.x,this.y-=t.y,this.z-=t.z,this}subScalar(t){return this.x-=t,this.y-=t,this.z-=t,this}subVectors(t,e){return this.x=t.x-e.x,this.y=t.y-e.y,this.z=t.z-e.z,this}multiply(t){return this.x*=t.x,this.y*=t.y,this.z*=t.z,this}multiplyScalar(t){return this.x*=t,this.y*=t,this.z*=t,this}multiplyVectors(t,e){return this.x=t.x*e.x,this.y=t.y*e.y,this.z=t.z*e.z,this}applyEuler(t){return this.applyQuaternion(Co.setFromEuler(t))}applyAxisAngle(t,e){return this.applyQuaternion(Co.setFromAxisAngle(t,e))}applyMatrix3(t){let e=this.x,n=this.y,s=this.z,r=t.elements;return this.x=r[0]*e+r[3]*n+r[6]*s,this.y=r[1]*e+r[4]*n+r[7]*s,this.z=r[2]*e+r[5]*n+r[8]*s,this}applyNormalMatrix(t){return this.applyMatrix3(t).normalize()}applyMatrix4(t){let e=this.x,n=this.y,s=this.z,r=t.elements,a=1/(r[3]*e+r[7]*n+r[11]*s+r[15]);return this.x=(r[0]*e+r[4]*n+r[8]*s+r[12])*a,this.y=(r[1]*e+r[5]*n+r[9]*s+r[13])*a,this.z=(r[2]*e+r[6]*n+r[10]*s+r[14])*a,this}applyQuaternion(t){let e=this.x,n=this.y,s=this.z,r=t.x,a=t.y,o=t.z,c=t.w,l=2*(a*s-o*n),h=2*(o*e-r*s),d=2*(r*n-a*e);return this.x=e+c*l+a*d-o*h,this.y=n+c*h+o*l-r*d,this.z=s+c*d+r*h-a*l,this}project(t){return this.applyMatrix4(t.matrixWorldInverse).applyMatrix4(t.projectionMatrix)}unproject(t){return this.applyMatrix4(t.projectionMatrixInverse).applyMatrix4(t.matrixWorld)}transformDirection(t){let e=this.x,n=this.y,s=this.z,r=t.elements;return this.x=r[0]*e+r[4]*n+r[8]*s,this.y=r[1]*e+r[5]*n+r[9]*s,this.z=r[2]*e+r[6]*n+r[10]*s,this.normalize()}divide(t){return this.x/=t.x,this.y/=t.y,this.z/=t.z,this}divideScalar(t){return this.multiplyScalar(1/t)}min(t){return this.x=Math.min(this.x,t.x),this.y=Math.min(this.y,t.y),this.z=Math.min(this.z,t.z),this}max(t){return this.x=Math.max(this.x,t.x),this.y=Math.max(this.y,t.y),this.z=Math.max(this.z,t.z),this}clamp(t,e){return this.x=Bt(this.x,t.x,e.x),this.y=Bt(this.y,t.y,e.y),this.z=Bt(this.z,t.z,e.z),this}clampScalar(t,e){return this.x=Bt(this.x,t,e),this.y=Bt(this.y,t,e),this.z=Bt(this.z,t,e),this}clampLength(t,e){let n=this.length();return this.divideScalar(n||1).multiplyScalar(Bt(n,t,e))}floor(){return this.x=Math.floor(this.x),this.y=Math.floor(this.y),this.z=Math.floor(this.z),this}ceil(){return this.x=Math.ceil(this.x),this.y=Math.ceil(this.y),this.z=Math.ceil(this.z),this}round(){return this.x=Math.round(this.x),this.y=Math.round(this.y),this.z=Math.round(this.z),this}roundToZero(){return this.x=Math.trunc(this.x),this.y=Math.trunc(this.y),this.z=Math.trunc(this.z),this}negate(){return this.x=-this.x,this.y=-this.y,this.z=-this.z,this}dot(t){return this.x*t.x+this.y*t.y+this.z*t.z}lengthSq(){return this.x*this.x+this.y*this.y+this.z*this.z}length(){return Math.sqrt(this.x*this.x+this.y*this.y+this.z*this.z)}manhattanLength(){return Math.abs(this.x)+Math.abs(this.y)+Math.abs(this.z)}normalize(){return this.divideScalar(this.length()||1)}setLength(t){return this.normalize().multiplyScalar(t)}lerp(t,e){return this.x+=(t.x-this.x)*e,this.y+=(t.y-this.y)*e,this.z+=(t.z-this.z)*e,this}lerpVectors(t,e,n){return this.x=t.x+(e.x-t.x)*n,this.y=t.y+(e.y-t.y)*n,this.z=t.z+(e.z-t.z)*n,this}cross(t){return this.crossVectors(this,t)}crossVectors(t,e){let n=t.x,s=t.y,r=t.z,a=e.x,o=e.y,c=e.z;return this.x=s*c-r*o,this.y=r*a-n*c,this.z=n*o-s*a,this}projectOnVector(t){let e=t.lengthSq();if(e===0)return this.set(0,0,0);let n=t.dot(this)/e;return this.copy(t).multiplyScalar(n)}projectOnPlane(t){return q0.copy(this).projectOnVector(t),this.sub(q0)}reflect(t){return this.sub(q0.copy(t).multiplyScalar(2*this.dot(t)))}angleTo(t){let e=Math.sqrt(this.lengthSq()*t.lengthSq());if(e===0)return Math.PI/2;let n=this.dot(t)/e;return Math.acos(Bt(n,-1,1))}distanceTo(t){return Math.sqrt(this.distanceToSquared(t))}distanceToSquared(t){let e=this.x-t.x,n=this.y-t.y,s=this.z-t.z;return e*e+n*n+s*s}manhattanDistanceTo(t){return Math.abs(this.x-t.x)+Math.abs(this.y-t.y)+Math.abs(this.z-t.z)}setFromSpherical(t){return this.setFromSphericalCoords(t.radius,t.phi,t.theta)}setFromSphericalCoords(t,e,n){let s=Math.sin(e)*t;return this.x=s*Math.sin(n),this.y=Math.cos(e)*t,this.z=s*Math.cos(n),this}setFromCylindrical(t){return this.setFromCylindricalCoords(t.radius,t.theta,t.y)}setFromCylindricalCoords(t,e,n){return this.x=t*Math.sin(e),this.y=n,this.z=t*Math.cos(e),this}setFromMatrixPosition(t){let e=t.elements;return this.x=e[12],this.y=e[13],this.z=e[14],this}setFromMatrixScale(t){let e=this.setFromMatrixColumn(t,0).length(),n=this.setFromMatrixColumn(t,1).length(),s=this.setFromMatrixColumn(t,2).length();return this.x=e,this.y=n,this.z=s,this}setFromMatrixColumn(t,e){return this.fromArray(t.elements,e*4)}setFromMatrix3Column(t,e){return this.fromArray(t.elements,e*3)}setFromEuler(t){return this.x=t._x,this.y=t._y,this.z=t._z,this}setFromColor(t){return this.x=t.r,this.y=t.g,this.z=t.b,this}equals(t){return t.x===this.x&&t.y===this.y&&t.z===this.z}fromArray(t,e=0){return this.x=t[e],this.y=t[e+1],this.z=t[e+2],this}toArray(t=[],e=0){return t[e]=this.x,t[e+1]=this.y,t[e+2]=this.z,t}fromBufferAttribute(t,e){return this.x=t.getX(e),this.y=t.getY(e),this.z=t.getZ(e),this}random(){return this.x=Math.random(),this.y=Math.random(),this.z=Math.random(),this}randomDirection(){let t=Math.random()*Math.PI*2,e=Math.random()*2-1,n=Math.sqrt(1-e*e);return this.x=n*Math.cos(t),this.y=e,this.z=n*Math.sin(t),this}*[Symbol.iterator](){yield this.x,yield this.y,yield this.z}},q0=new U,Co=new Ye,Lt=class i{constructor(t,e,n,s,r,a,o,c,l){i.prototype.isMatrix3=!0,this.elements=[1,0,0,0,1,0,0,0,1],t!==void 0&&this.set(t,e,n,s,r,a,o,c,l)}set(t,e,n,s,r,a,o,c,l){let h=this.elements;return h[0]=t,h[1]=s,h[2]=o,h[3]=e,h[4]=r,h[5]=c,h[6]=n,h[7]=a,h[8]=l,this}identity(){return this.set(1,0,0,0,1,0,0,0,1),this}copy(t){let e=this.elements,n=t.elements;return e[0]=n[0],e[1]=n[1],e[2]=n[2],e[3]=n[3],e[4]=n[4],e[5]=n[5],e[6]=n[6],e[7]=n[7],e[8]=n[8],this}extractBasis(t,e,n){return t.setFromMatrix3Column(this,0),e.setFromMatrix3Column(this,1),n.setFromMatrix3Column(this,2),this}setFromMatrix4(t){let e=t.elements;return this.set(e[0],e[4],e[8],e[1],e[5],e[9],e[2],e[6],e[10]),this}multiply(t){return this.multiplyMatrices(this,t)}premultiply(t){return this.multiplyMatrices(t,this)}multiplyMatrices(t,e){let n=t.elements,s=e.elements,r=this.elements,a=n[0],o=n[3],c=n[6],l=n[1],h=n[4],d=n[7],f=n[2],p=n[5],_=n[8],y=s[0],m=s[3],u=s[6],w=s[1],T=s[4],b=s[7],R=s[2],A=s[5],P=s[8];return r[0]=a*y+o*w+c*R,r[3]=a*m+o*T+c*A,r[6]=a*u+o*b+c*P,r[1]=l*y+h*w+d*R,r[4]=l*m+h*T+d*A,r[7]=l*u+h*b+d*P,r[2]=f*y+p*w+_*R,r[5]=f*m+p*T+_*A,r[8]=f*u+p*b+_*P,this}multiplyScalar(t){let e=this.elements;return e[0]*=t,e[3]*=t,e[6]*=t,e[1]*=t,e[4]*=t,e[7]*=t,e[2]*=t,e[5]*=t,e[8]*=t,this}determinant(){let t=this.elements,e=t[0],n=t[1],s=t[2],r=t[3],a=t[4],o=t[5],c=t[6],l=t[7],h=t[8];return e*a*h-e*o*l-n*r*h+n*o*c+s*r*l-s*a*c}invert(){let t=this.elements,e=t[0],n=t[1],s=t[2],r=t[3],a=t[4],o=t[5],c=t[6],l=t[7],h=t[8],d=h*a-o*l,f=o*c-h*r,p=l*r-a*c,_=e*d+n*f+s*p;if(_===0)return this.set(0,0,0,0,0,0,0,0,0);let y=1/_;return t[0]=d*y,t[1]=(s*l-h*n)*y,t[2]=(o*n-s*a)*y,t[3]=f*y,t[4]=(h*e-s*c)*y,t[5]=(s*r-o*e)*y,t[6]=p*y,t[7]=(n*c-l*e)*y,t[8]=(a*e-n*r)*y,this}transpose(){let t,e=this.elements;return t=e[1],e[1]=e[3],e[3]=t,t=e[2],e[2]=e[6],e[6]=t,t=e[5],e[5]=e[7],e[7]=t,this}getNormalMatrix(t){return this.setFromMatrix4(t).invert().transpose()}transposeIntoArray(t){let e=this.elements;return t[0]=e[0],t[1]=e[3],t[2]=e[6],t[3]=e[1],t[4]=e[4],t[5]=e[7],t[6]=e[2],t[7]=e[5],t[8]=e[8],this}setUvTransform(t,e,n,s,r,a,o){let c=Math.cos(r),l=Math.sin(r);return this.set(n*c,n*l,-n*(c*a+l*o)+a+t,-s*l,s*c,-s*(-l*a+c*o)+o+e,0,0,1),this}scale(t,e){return this.premultiply(Y0.makeScale(t,e)),this}rotate(t){return this.premultiply(Y0.makeRotation(-t)),this}translate(t,e){return this.premultiply(Y0.makeTranslation(t,e)),this}makeTranslation(t,e){return t.isVector2?this.set(1,0,t.x,0,1,t.y,0,0,1):this.set(1,0,t,0,1,e,0,0,1),this}makeRotation(t){let e=Math.cos(t),n=Math.sin(t);return this.set(e,-n,0,n,e,0,0,0,1),this}makeScale(t,e){return this.set(t,0,0,0,e,0,0,0,1),this}equals(t){let e=this.elements,n=t.elements;for(let s=0;s<9;s++)if(e[s]!==n[s])return!1;return!0}fromArray(t,e=0){for(let n=0;n<9;n++)this.elements[n]=t[n+e];return this}toArray(t=[],e=0){let n=this.elements;return t[e]=n[0],t[e+1]=n[1],t[e+2]=n[2],t[e+3]=n[3],t[e+4]=n[4],t[e+5]=n[5],t[e+6]=n[6],t[e+7]=n[7],t[e+8]=n[8],t}clone(){return new this.constructor().fromArray(this.elements)}},Y0=new Lt;function Ha(i){for(let t=i.length-1;t>=0;--t)if(i[t]>=65535)return!0;return!1}function us(i){return document.createElementNS("http://www.w3.org/1999/xhtml",i)}function B1(){let i=us("canvas");return i.style.display="block",i}var Ro={};function Ni(i){i in Ro||(Ro[i]=!0,console.warn(i))}function z1(i,t,e){return new Promise(function(n,s){function r(){switch(i.clientWaitSync(t,i.SYNC_FLUSH_COMMANDS_BIT,0)){case i.WAIT_FAILED:s();break;case i.TIMEOUT_EXPIRED:setTimeout(r,e);break;default:n()}}setTimeout(r,e)})}var Io=new Lt().set(.4123908,.3575843,.1804808,.212639,.7151687,.0721923,.0193308,.1191948,.9505322),Po=new Lt().set(3.2409699,-1.5373832,-.4986108,-.9692436,1.8759675,.0415551,.0556301,-.203977,1.0569715);function Ql(){let i={enabled:!0,workingColorSpace:ni,spaces:{},convert:function(s,r,a){return this.enabled===!1||r===a||!r||!a||(this.spaces[r].transfer===Yt&&(s.r=vn(s.r),s.g=vn(s.g),s.b=vn(s.b)),this.spaces[r].primaries!==this.spaces[a].primaries&&(s.applyMatrix3(this.spaces[r].toXYZ),s.applyMatrix3(this.spaces[a].fromXYZ)),this.spaces[a].transfer===Yt&&(s.r=Di(s.r),s.g=Di(s.g),s.b=Di(s.b))),s},workingToColorSpace:function(s,r){return this.convert(s,this.workingColorSpace,r)},colorSpaceToWorking:function(s,r){return this.convert(s,r,this.workingColorSpace)},getPrimaries:function(s){return this.spaces[s].primaries},getTransfer:function(s){return s===Tn?cs:this.spaces[s].transfer},getToneMappingMode:function(s){return this.spaces[s].outputColorSpaceConfig.toneMappingMode||"standard"},getLuminanceCoefficients:function(s,r=this.workingColorSpace){return s.fromArray(this.spaces[r].luminanceCoefficients)},define:function(s){Object.assign(this.spaces,s)},_getMatrix:function(s,r,a){return s.copy(this.spaces[r].toXYZ).multiply(this.spaces[a].fromXYZ)},_getDrawingBufferColorSpace:function(s){return this.spaces[s].outputColorSpaceConfig.drawingBufferColorSpace},_getUnpackColorSpace:function(s=this.workingColorSpace){return this.spaces[s].workingColorSpaceConfig.unpackColorSpace},fromWorkingColorSpace:function(s,r){return Ni("THREE.ColorManagement: .fromWorkingColorSpace() has been renamed to .workingToColorSpace()."),i.workingToColorSpace(s,r)},toWorkingColorSpace:function(s,r){return Ni("THREE.ColorManagement: .toWorkingColorSpace() has been renamed to .colorSpaceToWorking()."),i.colorSpaceToWorking(s,r)}},t=[.64,.33,.3,.6,.15,.06],e=[.2126,.7152,.0722],n=[.3127,.329];return i.define({[ni]:{primaries:t,whitePoint:n,transfer:cs,toXYZ:Io,fromXYZ:Po,luminanceCoefficients:e,workingColorSpaceConfig:{unpackColorSpace:Fe},outputColorSpaceConfig:{drawingBufferColorSpace:Fe}},[Fe]:{primaries:t,whitePoint:n,transfer:Yt,toXYZ:Io,fromXYZ:Po,luminanceCoefficients:e,outputColorSpaceConfig:{drawingBufferColorSpace:Fe}}}),i}var Ht=Ql();function vn(i){return i<.04045?i*.0773993808:Math.pow(i*.9478672986+.0521327014,2.4)}function Di(i){return i<.0031308?i*12.92:1.055*Math.pow(i,.41666)-.055}var yi,pr=class{static getDataURL(t,e="image/png"){if(/^data:/i.test(t.src)||typeof HTMLCanvasElement>"u")return t.src;let n;if(t instanceof HTMLCanvasElement)n=t;else{yi===void 0&&(yi=us("canvas")),yi.width=t.width,yi.height=t.height;let s=yi.getContext("2d");t instanceof ImageData?s.putImageData(t,0,0):s.drawImage(t,0,0,t.width,t.height),n=yi}return n.toDataURL(e)}static sRGBToLinear(t){if(typeof HTMLImageElement<"u"&&t instanceof HTMLImageElement||typeof HTMLCanvasElement<"u"&&t instanceof HTMLCanvasElement||typeof ImageBitmap<"u"&&t instanceof ImageBitmap){let e=us("canvas");e.width=t.width,e.height=t.height;let n=e.getContext("2d");n.drawImage(t,0,0,t.width,t.height);let s=n.getImageData(0,0,t.width,t.height),r=s.data;for(let a=0;a<r.length;a++)r[a]=vn(r[a]/255)*255;return n.putImageData(s,0,0),e}else if(t.data){let e=t.data.slice(0);for(let n=0;n<e.length;n++)e instanceof Uint8Array||e instanceof Uint8ClampedArray?e[n]=Math.floor(vn(e[n]/255)*255):e[n]=vn(e[n]);return{data:e,width:t.width,height:t.height}}else return console.warn("THREE.ImageUtils.sRGBToLinear(): Unsupported image type. No color space conversion applied."),t}},tc=0,Fi=class{constructor(t=null){this.isSource=!0,Object.defineProperty(this,"id",{value:tc++}),this.uuid=Xi(),this.data=t,this.dataReady=!0,this.version=0}getSize(t){let e=this.data;return typeof HTMLVideoElement<"u"&&e instanceof HTMLVideoElement?t.set(e.videoWidth,e.videoHeight,0):e instanceof VideoFrame?t.set(e.displayHeight,e.displayWidth,0):e!==null?t.set(e.width,e.height,e.depth||0):t.set(0,0,0),t}set needsUpdate(t){t===!0&&this.version++}toJSON(t){let e=t===void 0||typeof t=="string";if(!e&&t.images[this.uuid]!==void 0)return t.images[this.uuid];let n={uuid:this.uuid,url:""},s=this.data;if(s!==null){let r;if(Array.isArray(s)){r=[];for(let a=0,o=s.length;a<o;a++)s[a].isDataTexture?r.push(Z0(s[a].image)):r.push(Z0(s[a]))}else r=Z0(s);n.url=r}return e||(t.images[this.uuid]=n),n}};function Z0(i){return typeof HTMLImageElement<"u"&&i instanceof HTMLImageElement||typeof HTMLCanvasElement<"u"&&i instanceof HTMLCanvasElement||typeof ImageBitmap<"u"&&i instanceof ImageBitmap?pr.getDataURL(i):i.data?{data:Array.from(i.data),width:i.width,height:i.height,type:i.data.constructor.name}:(console.warn("THREE.Texture: Unable to serialize Texture."),{})}var ec=0,J0=new U,Ie=class i extends an{constructor(t=i.DEFAULT_IMAGE,e=i.DEFAULT_MAPPING,n=Fn,s=Fn,r=tn,a=Gn,o=Je,c=sn,l=i.DEFAULT_ANISOTROPY,h=Tn){super(),this.isTexture=!0,Object.defineProperty(this,"id",{value:ec++}),this.uuid=Xi(),this.name="",this.source=new Fi(t),this.mipmaps=[],this.mapping=e,this.channel=0,this.wrapS=n,this.wrapT=s,this.magFilter=r,this.minFilter=a,this.anisotropy=l,this.format=o,this.internalFormat=null,this.type=c,this.offset=new It(0,0),this.repeat=new It(1,1),this.center=new It(0,0),this.rotation=0,this.matrixAutoUpdate=!0,this.matrix=new Lt,this.generateMipmaps=!0,this.premultiplyAlpha=!1,this.flipY=!0,this.unpackAlignment=4,this.colorSpace=h,this.userData={},this.updateRanges=[],this.version=0,this.onUpdate=null,this.renderTarget=null,this.isRenderTargetTexture=!1,this.isArrayTexture=!!(t&&t.depth&&t.depth>1),this.pmremVersion=0}get width(){return this.source.getSize(J0).x}get height(){return this.source.getSize(J0).y}get depth(){return this.source.getSize(J0).z}get image(){return this.source.data}set image(t=null){this.source.data=t}updateMatrix(){this.matrix.setUvTransform(this.offset.x,this.offset.y,this.repeat.x,this.repeat.y,this.rotation,this.center.x,this.center.y)}addUpdateRange(t,e){this.updateRanges.push({start:t,count:e})}clearUpdateRanges(){this.updateRanges.length=0}clone(){return new this.constructor().copy(this)}copy(t){return this.name=t.name,this.source=t.source,this.mipmaps=t.mipmaps.slice(0),this.mapping=t.mapping,this.channel=t.channel,this.wrapS=t.wrapS,this.wrapT=t.wrapT,this.magFilter=t.magFilter,this.minFilter=t.minFilter,this.anisotropy=t.anisotropy,this.format=t.format,this.internalFormat=t.internalFormat,this.type=t.type,this.offset.copy(t.offset),this.repeat.copy(t.repeat),this.center.copy(t.center),this.rotation=t.rotation,this.matrixAutoUpdate=t.matrixAutoUpdate,this.matrix.copy(t.matrix),this.generateMipmaps=t.generateMipmaps,this.premultiplyAlpha=t.premultiplyAlpha,this.flipY=t.flipY,this.unpackAlignment=t.unpackAlignment,this.colorSpace=t.colorSpace,this.renderTarget=t.renderTarget,this.isRenderTargetTexture=t.isRenderTargetTexture,this.isArrayTexture=t.isArrayTexture,this.userData=JSON.parse(JSON.stringify(t.userData)),this.needsUpdate=!0,this}setValues(t){for(let e in t){let n=t[e];if(n===void 0){console.warn(`THREE.Texture.setValues(): parameter '${e}' has value of undefined.`);continue}let s=this[e];if(s===void 0){console.warn(`THREE.Texture.setValues(): property '${e}' does not exist.`);continue}s&&n&&s.isVector2&&n.isVector2||s&&n&&s.isVector3&&n.isVector3||s&&n&&s.isMatrix3&&n.isMatrix3?s.copy(n):this[e]=n}}toJSON(t){let e=t===void 0||typeof t=="string";if(!e&&t.textures[this.uuid]!==void 0)return t.textures[this.uuid];let n={metadata:{version:4.7,type:"Texture",generator:"Texture.toJSON"},uuid:this.uuid,name:this.name,image:this.source.toJSON(t).uuid,mapping:this.mapping,channel:this.channel,repeat:[this.repeat.x,this.repeat.y],offset:[this.offset.x,this.offset.y],center:[this.center.x,this.center.y],rotation:this.rotation,wrap:[this.wrapS,this.wrapT],format:this.format,internalFormat:this.internalFormat,type:this.type,colorSpace:this.colorSpace,minFilter:this.minFilter,magFilter:this.magFilter,anisotropy:this.anisotropy,flipY:this.flipY,generateMipmaps:this.generateMipmaps,premultiplyAlpha:this.premultiplyAlpha,unpackAlignment:this.unpackAlignment};return Object.keys(this.userData).length>0&&(n.userData=this.userData),e||(t.textures[this.uuid]=n),n}dispose(){this.dispatchEvent({type:"dispose"})}transformUv(t){if(this.mapping!==Ra)return t;if(t.applyMatrix3(this.matrix),t.x<0||t.x>1)switch(this.wrapS){case ur:t.x=t.x-Math.floor(t.x);break;case Fn:t.x=t.x<0?0:1;break;case dr:Math.abs(Math.floor(t.x)%2)===1?t.x=Math.ceil(t.x)-t.x:t.x=t.x-Math.floor(t.x);break}if(t.y<0||t.y>1)switch(this.wrapT){case ur:t.y=t.y-Math.floor(t.y);break;case Fn:t.y=t.y<0?0:1;break;case dr:Math.abs(Math.floor(t.y)%2)===1?t.y=Math.ceil(t.y)-t.y:t.y=t.y-Math.floor(t.y);break}return this.flipY&&(t.y=1-t.y),t}set needsUpdate(t){t===!0&&(this.version++,this.source.needsUpdate=!0)}set needsPMREMUpdate(t){t===!0&&this.pmremVersion++}};Ie.DEFAULT_IMAGE=null;Ie.DEFAULT_MAPPING=Ra;Ie.DEFAULT_ANISOTROPY=1;var oe=class i{constructor(t=0,e=0,n=0,s=1){i.prototype.isVector4=!0,this.x=t,this.y=e,this.z=n,this.w=s}get width(){return this.z}set width(t){this.z=t}get height(){return this.w}set height(t){this.w=t}set(t,e,n,s){return this.x=t,this.y=e,this.z=n,this.w=s,this}setScalar(t){return this.x=t,this.y=t,this.z=t,this.w=t,this}setX(t){return this.x=t,this}setY(t){return this.y=t,this}setZ(t){return this.z=t,this}setW(t){return this.w=t,this}setComponent(t,e){switch(t){case 0:this.x=e;break;case 1:this.y=e;break;case 2:this.z=e;break;case 3:this.w=e;break;default:throw new Error("index is out of range: "+t)}return this}getComponent(t){switch(t){case 0:return this.x;case 1:return this.y;case 2:return this.z;case 3:return this.w;default:throw new Error("index is out of range: "+t)}}clone(){return new this.constructor(this.x,this.y,this.z,this.w)}copy(t){return this.x=t.x,this.y=t.y,this.z=t.z,this.w=t.w!==void 0?t.w:1,this}add(t){return this.x+=t.x,this.y+=t.y,this.z+=t.z,this.w+=t.w,this}addScalar(t){return this.x+=t,this.y+=t,this.z+=t,this.w+=t,this}addVectors(t,e){return this.x=t.x+e.x,this.y=t.y+e.y,this.z=t.z+e.z,this.w=t.w+e.w,this}addScaledVector(t,e){return this.x+=t.x*e,this.y+=t.y*e,this.z+=t.z*e,this.w+=t.w*e,this}sub(t){return this.x-=t.x,this.y-=t.y,this.z-=t.z,this.w-=t.w,this}subScalar(t){return this.x-=t,this.y-=t,this.z-=t,this.w-=t,this}subVectors(t,e){return this.x=t.x-e.x,this.y=t.y-e.y,this.z=t.z-e.z,this.w=t.w-e.w,this}multiply(t){return this.x*=t.x,this.y*=t.y,this.z*=t.z,this.w*=t.w,this}multiplyScalar(t){return this.x*=t,this.y*=t,this.z*=t,this.w*=t,this}applyMatrix4(t){let e=this.x,n=this.y,s=this.z,r=this.w,a=t.elements;return this.x=a[0]*e+a[4]*n+a[8]*s+a[12]*r,this.y=a[1]*e+a[5]*n+a[9]*s+a[13]*r,this.z=a[2]*e+a[6]*n+a[10]*s+a[14]*r,this.w=a[3]*e+a[7]*n+a[11]*s+a[15]*r,this}divide(t){return this.x/=t.x,this.y/=t.y,this.z/=t.z,this.w/=t.w,this}divideScalar(t){return this.multiplyScalar(1/t)}setAxisAngleFromQuaternion(t){this.w=2*Math.acos(t.w);let e=Math.sqrt(1-t.w*t.w);return e<1e-4?(this.x=1,this.y=0,this.z=0):(this.x=t.x/e,this.y=t.y/e,this.z=t.z/e),this}setAxisAngleFromRotationMatrix(t){let e,n,s,r,c=t.elements,l=c[0],h=c[4],d=c[8],f=c[1],p=c[5],_=c[9],y=c[2],m=c[6],u=c[10];if(Math.abs(h-f)<.01&&Math.abs(d-y)<.01&&Math.abs(_-m)<.01){if(Math.abs(h+f)<.1&&Math.abs(d+y)<.1&&Math.abs(_+m)<.1&&Math.abs(l+p+u-3)<.1)return this.set(1,0,0,0),this;e=Math.PI;let T=(l+1)/2,b=(p+1)/2,R=(u+1)/2,A=(h+f)/4,P=(d+y)/4,F=(_+m)/4;return T>b&&T>R?T<.01?(n=0,s=.707106781,r=.707106781):(n=Math.sqrt(T),s=A/n,r=P/n):b>R?b<.01?(n=.707106781,s=0,r=.707106781):(s=Math.sqrt(b),n=A/s,r=F/s):R<.01?(n=.707106781,s=.707106781,r=0):(r=Math.sqrt(R),n=P/r,s=F/r),this.set(n,s,r,e),this}let w=Math.sqrt((m-_)*(m-_)+(d-y)*(d-y)+(f-h)*(f-h));return Math.abs(w)<.001&&(w=1),this.x=(m-_)/w,this.y=(d-y)/w,this.z=(f-h)/w,this.w=Math.acos((l+p+u-1)/2),this}setFromMatrixPosition(t){let e=t.elements;return this.x=e[12],this.y=e[13],this.z=e[14],this.w=e[15],this}min(t){return this.x=Math.min(this.x,t.x),this.y=Math.min(this.y,t.y),this.z=Math.min(this.z,t.z),this.w=Math.min(this.w,t.w),this}max(t){return this.x=Math.max(this.x,t.x),this.y=Math.max(this.y,t.y),this.z=Math.max(this.z,t.z),this.w=Math.max(this.w,t.w),this}clamp(t,e){return this.x=Bt(this.x,t.x,e.x),this.y=Bt(this.y,t.y,e.y),this.z=Bt(this.z,t.z,e.z),this.w=Bt(this.w,t.w,e.w),this}clampScalar(t,e){return this.x=Bt(this.x,t,e),this.y=Bt(this.y,t,e),this.z=Bt(this.z,t,e),this.w=Bt(this.w,t,e),this}clampLength(t,e){let n=this.length();return this.divideScalar(n||1).multiplyScalar(Bt(n,t,e))}floor(){return this.x=Math.floor(this.x),this.y=Math.floor(this.y),this.z=Math.floor(this.z),this.w=Math.floor(this.w),this}ceil(){return this.x=Math.ceil(this.x),this.y=Math.ceil(this.y),this.z=Math.ceil(this.z),this.w=Math.ceil(this.w),this}round(){return this.x=Math.round(this.x),this.y=Math.round(this.y),this.z=Math.round(this.z),this.w=Math.round(this.w),this}roundToZero(){return this.x=Math.trunc(this.x),this.y=Math.trunc(this.y),this.z=Math.trunc(this.z),this.w=Math.trunc(this.w),this}negate(){return this.x=-this.x,this.y=-this.y,this.z=-this.z,this.w=-this.w,this}dot(t){return this.x*t.x+this.y*t.y+this.z*t.z+this.w*t.w}lengthSq(){return this.x*this.x+this.y*this.y+this.z*this.z+this.w*this.w}length(){return Math.sqrt(this.x*this.x+this.y*this.y+this.z*this.z+this.w*this.w)}manhattanLength(){return Math.abs(this.x)+Math.abs(this.y)+Math.abs(this.z)+Math.abs(this.w)}normalize(){return this.divideScalar(this.length()||1)}setLength(t){return this.normalize().multiplyScalar(t)}lerp(t,e){return this.x+=(t.x-this.x)*e,this.y+=(t.y-this.y)*e,this.z+=(t.z-this.z)*e,this.w+=(t.w-this.w)*e,this}lerpVectors(t,e,n){return this.x=t.x+(e.x-t.x)*n,this.y=t.y+(e.y-t.y)*n,this.z=t.z+(e.z-t.z)*n,this.w=t.w+(e.w-t.w)*n,this}equals(t){return t.x===this.x&&t.y===this.y&&t.z===this.z&&t.w===this.w}fromArray(t,e=0){return this.x=t[e],this.y=t[e+1],this.z=t[e+2],this.w=t[e+3],this}toArray(t=[],e=0){return t[e]=this.x,t[e+1]=this.y,t[e+2]=this.z,t[e+3]=this.w,t}fromBufferAttribute(t,e){return this.x=t.getX(e),this.y=t.getY(e),this.z=t.getZ(e),this.w=t.getW(e),this}random(){return this.x=Math.random(),this.y=Math.random(),this.z=Math.random(),this.w=Math.random(),this}*[Symbol.iterator](){yield this.x,yield this.y,yield this.z,yield this.w}},mr=class extends an{constructor(t=1,e=1,n={}){super(),n=Object.assign({generateMipmaps:!1,internalFormat:null,minFilter:tn,depthBuffer:!0,stencilBuffer:!1,resolveDepthBuffer:!0,resolveStencilBuffer:!0,depthTexture:null,samples:0,count:1,depth:1,multiview:!1},n),this.isRenderTarget=!0,this.width=t,this.height=e,this.depth=n.depth,this.scissor=new oe(0,0,t,e),this.scissorTest=!1,this.viewport=new oe(0,0,t,e);let s={width:t,height:e,depth:n.depth},r=new Ie(s);this.textures=[];let a=n.count;for(let o=0;o<a;o++)this.textures[o]=r.clone(),this.textures[o].isRenderTargetTexture=!0,this.textures[o].renderTarget=this;this._setTextureOptions(n),this.depthBuffer=n.depthBuffer,this.stencilBuffer=n.stencilBuffer,this.resolveDepthBuffer=n.resolveDepthBuffer,this.resolveStencilBuffer=n.resolveStencilBuffer,this._depthTexture=null,this.depthTexture=n.depthTexture,this.samples=n.samples,this.multiview=n.multiview}_setTextureOptions(t={}){let e={minFilter:tn,generateMipmaps:!1,flipY:!1,internalFormat:null};t.mapping!==void 0&&(e.mapping=t.mapping),t.wrapS!==void 0&&(e.wrapS=t.wrapS),t.wrapT!==void 0&&(e.wrapT=t.wrapT),t.wrapR!==void 0&&(e.wrapR=t.wrapR),t.magFilter!==void 0&&(e.magFilter=t.magFilter),t.minFilter!==void 0&&(e.minFilter=t.minFilter),t.format!==void 0&&(e.format=t.format),t.type!==void 0&&(e.type=t.type),t.anisotropy!==void 0&&(e.anisotropy=t.anisotropy),t.colorSpace!==void 0&&(e.colorSpace=t.colorSpace),t.flipY!==void 0&&(e.flipY=t.flipY),t.generateMipmaps!==void 0&&(e.generateMipmaps=t.generateMipmaps),t.internalFormat!==void 0&&(e.internalFormat=t.internalFormat);for(let n=0;n<this.textures.length;n++)this.textures[n].setValues(e)}get texture(){return this.textures[0]}set texture(t){this.textures[0]=t}set depthTexture(t){this._depthTexture!==null&&(this._depthTexture.renderTarget=null),t!==null&&(t.renderTarget=this),this._depthTexture=t}get depthTexture(){return this._depthTexture}setSize(t,e,n=1){if(this.width!==t||this.height!==e||this.depth!==n){this.width=t,this.height=e,this.depth=n;for(let s=0,r=this.textures.length;s<r;s++)this.textures[s].image.width=t,this.textures[s].image.height=e,this.textures[s].image.depth=n,this.textures[s].isArrayTexture=this.textures[s].image.depth>1;this.dispose()}this.viewport.set(0,0,t,e),this.scissor.set(0,0,t,e)}clone(){return new this.constructor().copy(this)}copy(t){this.width=t.width,this.height=t.height,this.depth=t.depth,this.scissor.copy(t.scissor),this.scissorTest=t.scissorTest,this.viewport.copy(t.viewport),this.textures.length=0;for(let e=0,n=t.textures.length;e<n;e++){this.textures[e]=t.textures[e].clone(),this.textures[e].isRenderTargetTexture=!0,this.textures[e].renderTarget=this;let s=Object.assign({},t.textures[e].image);this.textures[e].source=new Fi(s)}return this.depthBuffer=t.depthBuffer,this.stencilBuffer=t.stencilBuffer,this.resolveDepthBuffer=t.resolveDepthBuffer,this.resolveStencilBuffer=t.resolveStencilBuffer,t.depthTexture!==null&&(this.depthTexture=t.depthTexture.clone()),this.samples=t.samples,this}dispose(){this.dispatchEvent({type:"dispose"})}},on=class extends mr{constructor(t=1,e=1,n={}){super(t,e,n),this.isWebGLRenderTarget=!0}},ds=class extends Ie{constructor(t=null,e=1,n=1,s=1){super(null),this.isDataArrayTexture=!0,this.image={data:t,width:e,height:n,depth:s},this.magFilter=qe,this.minFilter=qe,this.wrapR=Fn,this.generateMipmaps=!1,this.flipY=!1,this.unpackAlignment=1,this.layerUpdates=new Set}addLayerUpdate(t){this.layerUpdates.add(t)}clearLayerUpdates(){this.layerUpdates.clear()}};var gr=class extends Ie{constructor(t=null,e=1,n=1,s=1){super(null),this.isData3DTexture=!0,this.image={data:t,width:e,height:n,depth:s},this.magFilter=qe,this.minFilter=qe,this.wrapR=Fn,this.generateMipmaps=!1,this.flipY=!1,this.unpackAlignment=1}};var ln=class{constructor(t=new U(1/0,1/0,1/0),e=new U(-1/0,-1/0,-1/0)){this.isBox3=!0,this.min=t,this.max=e}set(t,e){return this.min.copy(t),this.max.copy(e),this}setFromArray(t){this.makeEmpty();for(let e=0,n=t.length;e<n;e+=3)this.expandByPoint($e.fromArray(t,e));return this}setFromBufferAttribute(t){this.makeEmpty();for(let e=0,n=t.count;e<n;e++)this.expandByPoint($e.fromBufferAttribute(t,e));return this}setFromPoints(t){this.makeEmpty();for(let e=0,n=t.length;e<n;e++)this.expandByPoint(t[e]);return this}setFromCenterAndSize(t,e){let n=$e.copy(e).multiplyScalar(.5);return this.min.copy(t).sub(n),this.max.copy(t).add(n),this}setFromObject(t,e=!1){return this.makeEmpty(),this.expandByObject(t,e)}clone(){return new this.constructor().copy(this)}copy(t){return this.min.copy(t.min),this.max.copy(t.max),this}makeEmpty(){return this.min.x=this.min.y=this.min.z=1/0,this.max.x=this.max.y=this.max.z=-1/0,this}isEmpty(){return this.max.x<this.min.x||this.max.y<this.min.y||this.max.z<this.min.z}getCenter(t){return this.isEmpty()?t.set(0,0,0):t.addVectors(this.min,this.max).multiplyScalar(.5)}getSize(t){return this.isEmpty()?t.set(0,0,0):t.subVectors(this.max,this.min)}expandByPoint(t){return this.min.min(t),this.max.max(t),this}expandByVector(t){return this.min.sub(t),this.max.add(t),this}expandByScalar(t){return this.min.addScalar(-t),this.max.addScalar(t),this}expandByObject(t,e=!1){t.updateWorldMatrix(!1,!1);let n=t.geometry;if(n!==void 0){let r=n.getAttribute("position");if(e===!0&&r!==void 0&&t.isInstancedMesh!==!0)for(let a=0,o=r.count;a<o;a++)t.isMesh===!0?t.getVertexPosition(a,$e):$e.fromBufferAttribute(r,a),$e.applyMatrix4(t.matrixWorld),this.expandByPoint($e);else t.boundingBox!==void 0?(t.boundingBox===null&&t.computeBoundingBox(),Hs.copy(t.boundingBox)):(n.boundingBox===null&&n.computeBoundingBox(),Hs.copy(n.boundingBox)),Hs.applyMatrix4(t.matrixWorld),this.union(Hs)}let s=t.children;for(let r=0,a=s.length;r<a;r++)this.expandByObject(s[r],e);return this}containsPoint(t){return t.x>=this.min.x&&t.x<=this.max.x&&t.y>=this.min.y&&t.y<=this.max.y&&t.z>=this.min.z&&t.z<=this.max.z}containsBox(t){return this.min.x<=t.min.x&&t.max.x<=this.max.x&&this.min.y<=t.min.y&&t.max.y<=this.max.y&&this.min.z<=t.min.z&&t.max.z<=this.max.z}getParameter(t,e){return e.set((t.x-this.min.x)/(this.max.x-this.min.x),(t.y-this.min.y)/(this.max.y-this.min.y),(t.z-this.min.z)/(this.max.z-this.min.z))}intersectsBox(t){return t.max.x>=this.min.x&&t.min.x<=this.max.x&&t.max.y>=this.min.y&&t.min.y<=this.max.y&&t.max.z>=this.min.z&&t.min.z<=this.max.z}intersectsSphere(t){return this.clampPoint(t.center,$e),$e.distanceToSquared(t.center)<=t.radius*t.radius}intersectsPlane(t){let e,n;return t.normal.x>0?(e=t.normal.x*this.min.x,n=t.normal.x*this.max.x):(e=t.normal.x*this.max.x,n=t.normal.x*this.min.x),t.normal.y>0?(e+=t.normal.y*this.min.y,n+=t.normal.y*this.max.y):(e+=t.normal.y*this.max.y,n+=t.normal.y*this.min.y),t.normal.z>0?(e+=t.normal.z*this.min.z,n+=t.normal.z*this.max.z):(e+=t.normal.z*this.max.z,n+=t.normal.z*this.min.z),e<=-t.constant&&n>=-t.constant}intersectsTriangle(t){if(this.isEmpty())return!1;this.getCenter(es),Gs.subVectors(this.max,es),vi.subVectors(t.a,es),Mi.subVectors(t.b,es),Si.subVectors(t.c,es),Rn.subVectors(Mi,vi),In.subVectors(Si,Mi),Jn.subVectors(vi,Si);let e=[0,-Rn.z,Rn.y,0,-In.z,In.y,0,-Jn.z,Jn.y,Rn.z,0,-Rn.x,In.z,0,-In.x,Jn.z,0,-Jn.x,-Rn.y,Rn.x,0,-In.y,In.x,0,-Jn.y,Jn.x,0];return!$0(e,vi,Mi,Si,Gs)||(e=[1,0,0,0,1,0,0,0,1],!$0(e,vi,Mi,Si,Gs))?!1:(Ws.crossVectors(Rn,In),e=[Ws.x,Ws.y,Ws.z],$0(e,vi,Mi,Si,Gs))}clampPoint(t,e){return e.copy(t).clamp(this.min,this.max)}distanceToPoint(t){return this.clampPoint(t,$e).distanceTo(t)}getBoundingSphere(t){return this.isEmpty()?t.makeEmpty():(this.getCenter(t.center),t.radius=this.getSize($e).length()*.5),t}intersect(t){return this.min.max(t.min),this.max.min(t.max),this.isEmpty()&&this.makeEmpty(),this}union(t){return this.min.min(t.min),this.max.max(t.max),this}applyMatrix4(t){return this.isEmpty()?this:(mn[0].set(this.min.x,this.min.y,this.min.z).applyMatrix4(t),mn[1].set(this.min.x,this.min.y,this.max.z).applyMatrix4(t),mn[2].set(this.min.x,this.max.y,this.min.z).applyMatrix4(t),mn[3].set(this.min.x,this.max.y,this.max.z).applyMatrix4(t),mn[4].set(this.max.x,this.min.y,this.min.z).applyMatrix4(t),mn[5].set(this.max.x,this.min.y,this.max.z).applyMatrix4(t),mn[6].set(this.max.x,this.max.y,this.min.z).applyMatrix4(t),mn[7].set(this.max.x,this.max.y,this.max.z).applyMatrix4(t),this.setFromPoints(mn),this)}translate(t){return this.min.add(t),this.max.add(t),this}equals(t){return t.min.equals(this.min)&&t.max.equals(this.max)}toJSON(){return{min:this.min.toArray(),max:this.max.toArray()}}fromJSON(t){return this.min.fromArray(t.min),this.max.fromArray(t.max),this}},mn=[new U,new U,new U,new U,new U,new U,new U,new U],$e=new U,Hs=new ln,vi=new U,Mi=new U,Si=new U,Rn=new U,In=new U,Jn=new U,es=new U,Gs=new U,Ws=new U,$n=new U;function $0(i,t,e,n,s){for(let r=0,a=i.length-3;r<=a;r+=3){$n.fromArray(i,r);let o=s.x*Math.abs($n.x)+s.y*Math.abs($n.y)+s.z*Math.abs($n.z),c=t.dot($n),l=e.dot($n),h=n.dot($n);if(Math.max(-Math.max(c,l,h),Math.min(c,l,h))>o)return!1}return!0}var nc=new ln,ns=new U,K0=new U,ii=class{constructor(t=new U,e=-1){this.isSphere=!0,this.center=t,this.radius=e}set(t,e){return this.center.copy(t),this.radius=e,this}setFromPoints(t,e){let n=this.center;e!==void 0?n.copy(e):nc.setFromPoints(t).getCenter(n);let s=0;for(let r=0,a=t.length;r<a;r++)s=Math.max(s,n.distanceToSquared(t[r]));return this.radius=Math.sqrt(s),this}copy(t){return this.center.copy(t.center),this.radius=t.radius,this}isEmpty(){return this.radius<0}makeEmpty(){return this.center.set(0,0,0),this.radius=-1,this}containsPoint(t){return t.distanceToSquared(this.center)<=this.radius*this.radius}distanceToPoint(t){return t.distanceTo(this.center)-this.radius}intersectsSphere(t){let e=this.radius+t.radius;return t.center.distanceToSquared(this.center)<=e*e}intersectsBox(t){return t.intersectsSphere(this)}intersectsPlane(t){return Math.abs(t.distanceToPoint(this.center))<=this.radius}clampPoint(t,e){let n=this.center.distanceToSquared(t);return e.copy(t),n>this.radius*this.radius&&(e.sub(this.center).normalize(),e.multiplyScalar(this.radius).add(this.center)),e}getBoundingBox(t){return this.isEmpty()?(t.makeEmpty(),t):(t.set(this.center,this.center),t.expandByScalar(this.radius),t)}applyMatrix4(t){return this.center.applyMatrix4(t),this.radius=this.radius*t.getMaxScaleOnAxis(),this}translate(t){return this.center.add(t),this}expandByPoint(t){if(this.isEmpty())return this.center.copy(t),this.radius=0,this;ns.subVectors(t,this.center);let e=ns.lengthSq();if(e>this.radius*this.radius){let n=Math.sqrt(e),s=(n-this.radius)*.5;this.center.addScaledVector(ns,s/n),this.radius+=s}return this}union(t){return t.isEmpty()?this:this.isEmpty()?(this.copy(t),this):(this.center.equals(t.center)===!0?this.radius=Math.max(this.radius,t.radius):(K0.subVectors(t.center,this.center).setLength(t.radius),this.expandByPoint(ns.copy(t.center).add(K0)),this.expandByPoint(ns.copy(t.center).sub(K0))),this)}equals(t){return t.center.equals(this.center)&&t.radius===this.radius}clone(){return new this.constructor().copy(this)}toJSON(){return{radius:this.radius,center:this.center.toArray()}}fromJSON(t){return this.radius=t.radius,this.center.fromArray(t.center),this}},gn=new U,j0=new U,Xs=new U,Pn=new U,Q0=new U,qs=new U,ta=new U,si=class{constructor(t=new U,e=new U(0,0,-1)){this.origin=t,this.direction=e}set(t,e){return this.origin.copy(t),this.direction.copy(e),this}copy(t){return this.origin.copy(t.origin),this.direction.copy(t.direction),this}at(t,e){return e.copy(this.origin).addScaledVector(this.direction,t)}lookAt(t){return this.direction.copy(t).sub(this.origin).normalize(),this}recast(t){return this.origin.copy(this.at(t,gn)),this}closestPointToPoint(t,e){e.subVectors(t,this.origin);let n=e.dot(this.direction);return n<0?e.copy(this.origin):e.copy(this.origin).addScaledVector(this.direction,n)}distanceToPoint(t){return Math.sqrt(this.distanceSqToPoint(t))}distanceSqToPoint(t){let e=gn.subVectors(t,this.origin).dot(this.direction);return e<0?this.origin.distanceToSquared(t):(gn.copy(this.origin).addScaledVector(this.direction,e),gn.distanceToSquared(t))}distanceSqToSegment(t,e,n,s){j0.copy(t).add(e).multiplyScalar(.5),Xs.copy(e).sub(t).normalize(),Pn.copy(this.origin).sub(j0);let r=t.distanceTo(e)*.5,a=-this.direction.dot(Xs),o=Pn.dot(this.direction),c=-Pn.dot(Xs),l=Pn.lengthSq(),h=Math.abs(1-a*a),d,f,p,_;if(h>0)if(d=a*c-o,f=a*o-c,_=r*h,d>=0)if(f>=-_)if(f<=_){let y=1/h;d*=y,f*=y,p=d*(d+a*f+2*o)+f*(a*d+f+2*c)+l}else f=r,d=Math.max(0,-(a*f+o)),p=-d*d+f*(f+2*c)+l;else f=-r,d=Math.max(0,-(a*f+o)),p=-d*d+f*(f+2*c)+l;else f<=-_?(d=Math.max(0,-(-a*r+o)),f=d>0?-r:Math.min(Math.max(-r,-c),r),p=-d*d+f*(f+2*c)+l):f<=_?(d=0,f=Math.min(Math.max(-r,-c),r),p=f*(f+2*c)+l):(d=Math.max(0,-(a*r+o)),f=d>0?r:Math.min(Math.max(-r,-c),r),p=-d*d+f*(f+2*c)+l);else f=a>0?-r:r,d=Math.max(0,-(a*f+o)),p=-d*d+f*(f+2*c)+l;return n&&n.copy(this.origin).addScaledVector(this.direction,d),s&&s.copy(j0).addScaledVector(Xs,f),p}intersectSphere(t,e){gn.subVectors(t.center,this.origin);let n=gn.dot(this.direction),s=gn.dot(gn)-n*n,r=t.radius*t.radius;if(s>r)return null;let a=Math.sqrt(r-s),o=n-a,c=n+a;return c<0?null:o<0?this.at(c,e):this.at(o,e)}intersectsSphere(t){return t.radius<0?!1:this.distanceSqToPoint(t.center)<=t.radius*t.radius}distanceToPlane(t){let e=t.normal.dot(this.direction);if(e===0)return t.distanceToPoint(this.origin)===0?0:null;let n=-(this.origin.dot(t.normal)+t.constant)/e;return n>=0?n:null}intersectPlane(t,e){let n=this.distanceToPlane(t);return n===null?null:this.at(n,e)}intersectsPlane(t){let e=t.distanceToPoint(this.origin);return e===0||t.normal.dot(this.direction)*e<0}intersectBox(t,e){let n,s,r,a,o,c,l=1/this.direction.x,h=1/this.direction.y,d=1/this.direction.z,f=this.origin;return l>=0?(n=(t.min.x-f.x)*l,s=(t.max.x-f.x)*l):(n=(t.max.x-f.x)*l,s=(t.min.x-f.x)*l),h>=0?(r=(t.min.y-f.y)*h,a=(t.max.y-f.y)*h):(r=(t.max.y-f.y)*h,a=(t.min.y-f.y)*h),n>a||r>s||((r>n||isNaN(n))&&(n=r),(a<s||isNaN(s))&&(s=a),d>=0?(o=(t.min.z-f.z)*d,c=(t.max.z-f.z)*d):(o=(t.max.z-f.z)*d,c=(t.min.z-f.z)*d),n>c||o>s)||((o>n||n!==n)&&(n=o),(c<s||s!==s)&&(s=c),s<0)?null:this.at(n>=0?n:s,e)}intersectsBox(t){return this.intersectBox(t,gn)!==null}intersectTriangle(t,e,n,s,r){Q0.subVectors(e,t),qs.subVectors(n,t),ta.crossVectors(Q0,qs);let a=this.direction.dot(ta),o;if(a>0){if(s)return null;o=1}else if(a<0)o=-1,a=-a;else return null;Pn.subVectors(this.origin,t);let c=o*this.direction.dot(qs.crossVectors(Pn,qs));if(c<0)return null;let l=o*this.direction.dot(Q0.cross(Pn));if(l<0||c+l>a)return null;let h=-o*Pn.dot(ta);return h<0?null:this.at(h/a,r)}applyMatrix4(t){return this.origin.applyMatrix4(t),this.direction.transformDirection(t),this}equals(t){return t.origin.equals(this.origin)&&t.direction.equals(this.direction)}clone(){return new this.constructor().copy(this)}},se=class i{constructor(t,e,n,s,r,a,o,c,l,h,d,f,p,_,y,m){i.prototype.isMatrix4=!0,this.elements=[1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1],t!==void 0&&this.set(t,e,n,s,r,a,o,c,l,h,d,f,p,_,y,m)}set(t,e,n,s,r,a,o,c,l,h,d,f,p,_,y,m){let u=this.elements;return u[0]=t,u[4]=e,u[8]=n,u[12]=s,u[1]=r,u[5]=a,u[9]=o,u[13]=c,u[2]=l,u[6]=h,u[10]=d,u[14]=f,u[3]=p,u[7]=_,u[11]=y,u[15]=m,this}identity(){return this.set(1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1),this}clone(){return new i().fromArray(this.elements)}copy(t){let e=this.elements,n=t.elements;return e[0]=n[0],e[1]=n[1],e[2]=n[2],e[3]=n[3],e[4]=n[4],e[5]=n[5],e[6]=n[6],e[7]=n[7],e[8]=n[8],e[9]=n[9],e[10]=n[10],e[11]=n[11],e[12]=n[12],e[13]=n[13],e[14]=n[14],e[15]=n[15],this}copyPosition(t){let e=this.elements,n=t.elements;return e[12]=n[12],e[13]=n[13],e[14]=n[14],this}setFromMatrix3(t){let e=t.elements;return this.set(e[0],e[3],e[6],0,e[1],e[4],e[7],0,e[2],e[5],e[8],0,0,0,0,1),this}extractBasis(t,e,n){return t.setFromMatrixColumn(this,0),e.setFromMatrixColumn(this,1),n.setFromMatrixColumn(this,2),this}makeBasis(t,e,n){return this.set(t.x,e.x,n.x,0,t.y,e.y,n.y,0,t.z,e.z,n.z,0,0,0,0,1),this}extractRotation(t){let e=this.elements,n=t.elements,s=1/bi.setFromMatrixColumn(t,0).length(),r=1/bi.setFromMatrixColumn(t,1).length(),a=1/bi.setFromMatrixColumn(t,2).length();return e[0]=n[0]*s,e[1]=n[1]*s,e[2]=n[2]*s,e[3]=0,e[4]=n[4]*r,e[5]=n[5]*r,e[6]=n[6]*r,e[7]=0,e[8]=n[8]*a,e[9]=n[9]*a,e[10]=n[10]*a,e[11]=0,e[12]=0,e[13]=0,e[14]=0,e[15]=1,this}makeRotationFromEuler(t){let e=this.elements,n=t.x,s=t.y,r=t.z,a=Math.cos(n),o=Math.sin(n),c=Math.cos(s),l=Math.sin(s),h=Math.cos(r),d=Math.sin(r);if(t.order==="XYZ"){let f=a*h,p=a*d,_=o*h,y=o*d;e[0]=c*h,e[4]=-c*d,e[8]=l,e[1]=p+_*l,e[5]=f-y*l,e[9]=-o*c,e[2]=y-f*l,e[6]=_+p*l,e[10]=a*c}else if(t.order==="YXZ"){let f=c*h,p=c*d,_=l*h,y=l*d;e[0]=f+y*o,e[4]=_*o-p,e[8]=a*l,e[1]=a*d,e[5]=a*h,e[9]=-o,e[2]=p*o-_,e[6]=y+f*o,e[10]=a*c}else if(t.order==="ZXY"){let f=c*h,p=c*d,_=l*h,y=l*d;e[0]=f-y*o,e[4]=-a*d,e[8]=_+p*o,e[1]=p+_*o,e[5]=a*h,e[9]=y-f*o,e[2]=-a*l,e[6]=o,e[10]=a*c}else if(t.order==="ZYX"){let f=a*h,p=a*d,_=o*h,y=o*d;e[0]=c*h,e[4]=_*l-p,e[8]=f*l+y,e[1]=c*d,e[5]=y*l+f,e[9]=p*l-_,e[2]=-l,e[6]=o*c,e[10]=a*c}else if(t.order==="YZX"){let f=a*c,p=a*l,_=o*c,y=o*l;e[0]=c*h,e[4]=y-f*d,e[8]=_*d+p,e[1]=d,e[5]=a*h,e[9]=-o*h,e[2]=-l*h,e[6]=p*d+_,e[10]=f-y*d}else if(t.order==="XZY"){let f=a*c,p=a*l,_=o*c,y=o*l;e[0]=c*h,e[4]=-d,e[8]=l*h,e[1]=f*d+y,e[5]=a*h,e[9]=p*d-_,e[2]=_*d-p,e[6]=o*h,e[10]=y*d+f}return e[3]=0,e[7]=0,e[11]=0,e[12]=0,e[13]=0,e[14]=0,e[15]=1,this}makeRotationFromQuaternion(t){return this.compose(ic,t,sc)}lookAt(t,e,n){let s=this.elements;return Ue.subVectors(t,e),Ue.lengthSq()===0&&(Ue.z=1),Ue.normalize(),Dn.crossVectors(n,Ue),Dn.lengthSq()===0&&(Math.abs(n.z)===1?Ue.x+=1e-4:Ue.z+=1e-4,Ue.normalize(),Dn.crossVectors(n,Ue)),Dn.normalize(),Ys.crossVectors(Ue,Dn),s[0]=Dn.x,s[4]=Ys.x,s[8]=Ue.x,s[1]=Dn.y,s[5]=Ys.y,s[9]=Ue.y,s[2]=Dn.z,s[6]=Ys.z,s[10]=Ue.z,this}multiply(t){return this.multiplyMatrices(this,t)}premultiply(t){return this.multiplyMatrices(t,this)}multiplyMatrices(t,e){let n=t.elements,s=e.elements,r=this.elements,a=n[0],o=n[4],c=n[8],l=n[12],h=n[1],d=n[5],f=n[9],p=n[13],_=n[2],y=n[6],m=n[10],u=n[14],w=n[3],T=n[7],b=n[11],R=n[15],A=s[0],P=s[4],F=s[8],M=s[12],v=s[1],I=s[5],z=s[9],H=s[13],X=s[2],Z=s[6],W=s[10],et=s[14],k=s[3],rt=s[7],ct=s[11],St=s[15];return r[0]=a*A+o*v+c*X+l*k,r[4]=a*P+o*I+c*Z+l*rt,r[8]=a*F+o*z+c*W+l*ct,r[12]=a*M+o*H+c*et+l*St,r[1]=h*A+d*v+f*X+p*k,r[5]=h*P+d*I+f*Z+p*rt,r[9]=h*F+d*z+f*W+p*ct,r[13]=h*M+d*H+f*et+p*St,r[2]=_*A+y*v+m*X+u*k,r[6]=_*P+y*I+m*Z+u*rt,r[10]=_*F+y*z+m*W+u*ct,r[14]=_*M+y*H+m*et+u*St,r[3]=w*A+T*v+b*X+R*k,r[7]=w*P+T*I+b*Z+R*rt,r[11]=w*F+T*z+b*W+R*ct,r[15]=w*M+T*H+b*et+R*St,this}multiplyScalar(t){let e=this.elements;return e[0]*=t,e[4]*=t,e[8]*=t,e[12]*=t,e[1]*=t,e[5]*=t,e[9]*=t,e[13]*=t,e[2]*=t,e[6]*=t,e[10]*=t,e[14]*=t,e[3]*=t,e[7]*=t,e[11]*=t,e[15]*=t,this}determinant(){let t=this.elements,e=t[0],n=t[4],s=t[8],r=t[12],a=t[1],o=t[5],c=t[9],l=t[13],h=t[2],d=t[6],f=t[10],p=t[14],_=t[3],y=t[7],m=t[11],u=t[15];return _*(+r*c*d-s*l*d-r*o*f+n*l*f+s*o*p-n*c*p)+y*(+e*c*p-e*l*f+r*a*f-s*a*p+s*l*h-r*c*h)+m*(+e*l*d-e*o*p-r*a*d+n*a*p+r*o*h-n*l*h)+u*(-s*o*h-e*c*d+e*o*f+s*a*d-n*a*f+n*c*h)}transpose(){let t=this.elements,e;return e=t[1],t[1]=t[4],t[4]=e,e=t[2],t[2]=t[8],t[8]=e,e=t[6],t[6]=t[9],t[9]=e,e=t[3],t[3]=t[12],t[12]=e,e=t[7],t[7]=t[13],t[13]=e,e=t[11],t[11]=t[14],t[14]=e,this}setPosition(t,e,n){let s=this.elements;return t.isVector3?(s[12]=t.x,s[13]=t.y,s[14]=t.z):(s[12]=t,s[13]=e,s[14]=n),this}invert(){let t=this.elements,e=t[0],n=t[1],s=t[2],r=t[3],a=t[4],o=t[5],c=t[6],l=t[7],h=t[8],d=t[9],f=t[10],p=t[11],_=t[12],y=t[13],m=t[14],u=t[15],w=d*m*l-y*f*l+y*c*p-o*m*p-d*c*u+o*f*u,T=_*f*l-h*m*l-_*c*p+a*m*p+h*c*u-a*f*u,b=h*y*l-_*d*l+_*o*p-a*y*p-h*o*u+a*d*u,R=_*d*c-h*y*c-_*o*f+a*y*f+h*o*m-a*d*m,A=e*w+n*T+s*b+r*R;if(A===0)return this.set(0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0);let P=1/A;return t[0]=w*P,t[1]=(y*f*r-d*m*r-y*s*p+n*m*p+d*s*u-n*f*u)*P,t[2]=(o*m*r-y*c*r+y*s*l-n*m*l-o*s*u+n*c*u)*P,t[3]=(d*c*r-o*f*r-d*s*l+n*f*l+o*s*p-n*c*p)*P,t[4]=T*P,t[5]=(h*m*r-_*f*r+_*s*p-e*m*p-h*s*u+e*f*u)*P,t[6]=(_*c*r-a*m*r-_*s*l+e*m*l+a*s*u-e*c*u)*P,t[7]=(a*f*r-h*c*r+h*s*l-e*f*l-a*s*p+e*c*p)*P,t[8]=b*P,t[9]=(_*d*r-h*y*r-_*n*p+e*y*p+h*n*u-e*d*u)*P,t[10]=(a*y*r-_*o*r+_*n*l-e*y*l-a*n*u+e*o*u)*P,t[11]=(h*o*r-a*d*r-h*n*l+e*d*l+a*n*p-e*o*p)*P,t[12]=R*P,t[13]=(h*y*s-_*d*s+_*n*f-e*y*f-h*n*m+e*d*m)*P,t[14]=(_*o*s-a*y*s-_*n*c+e*y*c+a*n*m-e*o*m)*P,t[15]=(a*d*s-h*o*s+h*n*c-e*d*c-a*n*f+e*o*f)*P,this}scale(t){let e=this.elements,n=t.x,s=t.y,r=t.z;return e[0]*=n,e[4]*=s,e[8]*=r,e[1]*=n,e[5]*=s,e[9]*=r,e[2]*=n,e[6]*=s,e[10]*=r,e[3]*=n,e[7]*=s,e[11]*=r,this}getMaxScaleOnAxis(){let t=this.elements,e=t[0]*t[0]+t[1]*t[1]+t[2]*t[2],n=t[4]*t[4]+t[5]*t[5]+t[6]*t[6],s=t[8]*t[8]+t[9]*t[9]+t[10]*t[10];return Math.sqrt(Math.max(e,n,s))}makeTranslation(t,e,n){return t.isVector3?this.set(1,0,0,t.x,0,1,0,t.y,0,0,1,t.z,0,0,0,1):this.set(1,0,0,t,0,1,0,e,0,0,1,n,0,0,0,1),this}makeRotationX(t){let e=Math.cos(t),n=Math.sin(t);return this.set(1,0,0,0,0,e,-n,0,0,n,e,0,0,0,0,1),this}makeRotationY(t){let e=Math.cos(t),n=Math.sin(t);return this.set(e,0,n,0,0,1,0,0,-n,0,e,0,0,0,0,1),this}makeRotationZ(t){let e=Math.cos(t),n=Math.sin(t);return this.set(e,-n,0,0,n,e,0,0,0,0,1,0,0,0,0,1),this}makeRotationAxis(t,e){let n=Math.cos(e),s=Math.sin(e),r=1-n,a=t.x,o=t.y,c=t.z,l=r*a,h=r*o;return this.set(l*a+n,l*o-s*c,l*c+s*o,0,l*o+s*c,h*o+n,h*c-s*a,0,l*c-s*o,h*c+s*a,r*c*c+n,0,0,0,0,1),this}makeScale(t,e,n){return this.set(t,0,0,0,0,e,0,0,0,0,n,0,0,0,0,1),this}makeShear(t,e,n,s,r,a){return this.set(1,n,r,0,t,1,a,0,e,s,1,0,0,0,0,1),this}compose(t,e,n){let s=this.elements,r=e._x,a=e._y,o=e._z,c=e._w,l=r+r,h=a+a,d=o+o,f=r*l,p=r*h,_=r*d,y=a*h,m=a*d,u=o*d,w=c*l,T=c*h,b=c*d,R=n.x,A=n.y,P=n.z;return s[0]=(1-(y+u))*R,s[1]=(p+b)*R,s[2]=(_-T)*R,s[3]=0,s[4]=(p-b)*A,s[5]=(1-(f+u))*A,s[6]=(m+w)*A,s[7]=0,s[8]=(_+T)*P,s[9]=(m-w)*P,s[10]=(1-(f+y))*P,s[11]=0,s[12]=t.x,s[13]=t.y,s[14]=t.z,s[15]=1,this}decompose(t,e,n){let s=this.elements,r=bi.set(s[0],s[1],s[2]).length(),a=bi.set(s[4],s[5],s[6]).length(),o=bi.set(s[8],s[9],s[10]).length();this.determinant()<0&&(r=-r),t.x=s[12],t.y=s[13],t.z=s[14],Ke.copy(this);let l=1/r,h=1/a,d=1/o;return Ke.elements[0]*=l,Ke.elements[1]*=l,Ke.elements[2]*=l,Ke.elements[4]*=h,Ke.elements[5]*=h,Ke.elements[6]*=h,Ke.elements[8]*=d,Ke.elements[9]*=d,Ke.elements[10]*=d,e.setFromRotationMatrix(Ke),n.x=r,n.y=a,n.z=o,this}makePerspective(t,e,n,s,r,a,o=Qe,c=!1){let l=this.elements,h=2*r/(e-t),d=2*r/(n-s),f=(e+t)/(e-t),p=(n+s)/(n-s),_,y;if(c)_=r/(a-r),y=a*r/(a-r);else if(o===Qe)_=-(a+r)/(a-r),y=-2*a*r/(a-r);else if(o===hs)_=-a/(a-r),y=-a*r/(a-r);else throw new Error("THREE.Matrix4.makePerspective(): Invalid coordinate system: "+o);return l[0]=h,l[4]=0,l[8]=f,l[12]=0,l[1]=0,l[5]=d,l[9]=p,l[13]=0,l[2]=0,l[6]=0,l[10]=_,l[14]=y,l[3]=0,l[7]=0,l[11]=-1,l[15]=0,this}makeOrthographic(t,e,n,s,r,a,o=Qe,c=!1){let l=this.elements,h=2/(e-t),d=2/(n-s),f=-(e+t)/(e-t),p=-(n+s)/(n-s),_,y;if(c)_=1/(a-r),y=a/(a-r);else if(o===Qe)_=-2/(a-r),y=-(a+r)/(a-r);else if(o===hs)_=-1/(a-r),y=-r/(a-r);else throw new Error("THREE.Matrix4.makeOrthographic(): Invalid coordinate system: "+o);return l[0]=h,l[4]=0,l[8]=0,l[12]=f,l[1]=0,l[5]=d,l[9]=0,l[13]=p,l[2]=0,l[6]=0,l[10]=_,l[14]=y,l[3]=0,l[7]=0,l[11]=0,l[15]=1,this}equals(t){let e=this.elements,n=t.elements;for(let s=0;s<16;s++)if(e[s]!==n[s])return!1;return!0}fromArray(t,e=0){for(let n=0;n<16;n++)this.elements[n]=t[n+e];return this}toArray(t=[],e=0){let n=this.elements;return t[e]=n[0],t[e+1]=n[1],t[e+2]=n[2],t[e+3]=n[3],t[e+4]=n[4],t[e+5]=n[5],t[e+6]=n[6],t[e+7]=n[7],t[e+8]=n[8],t[e+9]=n[9],t[e+10]=n[10],t[e+11]=n[11],t[e+12]=n[12],t[e+13]=n[13],t[e+14]=n[14],t[e+15]=n[15],t}},bi=new U,Ke=new se,ic=new U(0,0,0),sc=new U(1,1,1),Dn=new U,Ys=new U,Ue=new U,Do=new se,Lo=new Ye,en=class i{constructor(t=0,e=0,n=0,s=i.DEFAULT_ORDER){this.isEuler=!0,this._x=t,this._y=e,this._z=n,this._order=s}get x(){return this._x}set x(t){this._x=t,this._onChangeCallback()}get y(){return this._y}set y(t){this._y=t,this._onChangeCallback()}get z(){return this._z}set z(t){this._z=t,this._onChangeCallback()}get order(){return this._order}set order(t){this._order=t,this._onChangeCallback()}set(t,e,n,s=this._order){return this._x=t,this._y=e,this._z=n,this._order=s,this._onChangeCallback(),this}clone(){return new this.constructor(this._x,this._y,this._z,this._order)}copy(t){return this._x=t._x,this._y=t._y,this._z=t._z,this._order=t._order,this._onChangeCallback(),this}setFromRotationMatrix(t,e=this._order,n=!0){let s=t.elements,r=s[0],a=s[4],o=s[8],c=s[1],l=s[5],h=s[9],d=s[2],f=s[6],p=s[10];switch(e){case"XYZ":this._y=Math.asin(Bt(o,-1,1)),Math.abs(o)<.9999999?(this._x=Math.atan2(-h,p),this._z=Math.atan2(-a,r)):(this._x=Math.atan2(f,l),this._z=0);break;case"YXZ":this._x=Math.asin(-Bt(h,-1,1)),Math.abs(h)<.9999999?(this._y=Math.atan2(o,p),this._z=Math.atan2(c,l)):(this._y=Math.atan2(-d,r),this._z=0);break;case"ZXY":this._x=Math.asin(Bt(f,-1,1)),Math.abs(f)<.9999999?(this._y=Math.atan2(-d,p),this._z=Math.atan2(-a,l)):(this._y=0,this._z=Math.atan2(c,r));break;case"ZYX":this._y=Math.asin(-Bt(d,-1,1)),Math.abs(d)<.9999999?(this._x=Math.atan2(f,p),this._z=Math.atan2(c,r)):(this._x=0,this._z=Math.atan2(-a,l));break;case"YZX":this._z=Math.asin(Bt(c,-1,1)),Math.abs(c)<.9999999?(this._x=Math.atan2(-h,l),this._y=Math.atan2(-d,r)):(this._x=0,this._y=Math.atan2(o,p));break;case"XZY":this._z=Math.asin(-Bt(a,-1,1)),Math.abs(a)<.9999999?(this._x=Math.atan2(f,l),this._y=Math.atan2(o,r)):(this._x=Math.atan2(-h,p),this._y=0);break;default:console.warn("THREE.Euler: .setFromRotationMatrix() encountered an unknown order: "+e)}return this._order=e,n===!0&&this._onChangeCallback(),this}setFromQuaternion(t,e,n){return Do.makeRotationFromQuaternion(t),this.setFromRotationMatrix(Do,e,n)}setFromVector3(t,e=this._order){return this.set(t.x,t.y,t.z,e)}reorder(t){return Lo.setFromEuler(this),this.setFromQuaternion(Lo,t)}equals(t){return t._x===this._x&&t._y===this._y&&t._z===this._z&&t._order===this._order}fromArray(t){return this._x=t[0],this._y=t[1],this._z=t[2],t[3]!==void 0&&(this._order=t[3]),this._onChangeCallback(),this}toArray(t=[],e=0){return t[e]=this._x,t[e+1]=this._y,t[e+2]=this._z,t[e+3]=this._order,t}_onChange(t){return this._onChangeCallback=t,this}_onChangeCallback(){}*[Symbol.iterator](){yield this._x,yield this._y,yield this._z,yield this._order}};en.DEFAULT_ORDER="XYZ";var fs=class{constructor(){this.mask=1}set(t){this.mask=(1<<t|0)>>>0}enable(t){this.mask|=1<<t|0}enableAll(){this.mask=-1}toggle(t){this.mask^=1<<t|0}disable(t){this.mask&=~(1<<t|0)}disableAll(){this.mask=0}test(t){return(this.mask&t.mask)!==0}isEnabled(t){return(this.mask&(1<<t|0))!==0}},rc=0,Uo=new U,Ei=new Ye,_n=new se,Zs=new U,is=new U,ac=new U,oc=new Ye,No=new U(1,0,0),Fo=new U(0,1,0),Oo=new U(0,0,1),Bo={type:"added"},lc={type:"removed"},Ti={type:"childadded",child:null},ea={type:"childremoved",child:null},_e=class i extends an{constructor(){super(),this.isObject3D=!0,Object.defineProperty(this,"id",{value:rc++}),this.uuid=Xi(),this.name="",this.type="Object3D",this.parent=null,this.children=[],this.up=i.DEFAULT_UP.clone();let t=new U,e=new en,n=new Ye,s=new U(1,1,1);function r(){n.setFromEuler(e,!1)}function a(){e.setFromQuaternion(n,void 0,!1)}e._onChange(r),n._onChange(a),Object.defineProperties(this,{position:{configurable:!0,enumerable:!0,value:t},rotation:{configurable:!0,enumerable:!0,value:e},quaternion:{configurable:!0,enumerable:!0,value:n},scale:{configurable:!0,enumerable:!0,value:s},modelViewMatrix:{value:new se},normalMatrix:{value:new Lt}}),this.matrix=new se,this.matrixWorld=new se,this.matrixAutoUpdate=i.DEFAULT_MATRIX_AUTO_UPDATE,this.matrixWorldAutoUpdate=i.DEFAULT_MATRIX_WORLD_AUTO_UPDATE,this.matrixWorldNeedsUpdate=!1,this.layers=new fs,this.visible=!0,this.castShadow=!1,this.receiveShadow=!1,this.frustumCulled=!0,this.renderOrder=0,this.animations=[],this.customDepthMaterial=void 0,this.customDistanceMaterial=void 0,this.userData={}}onBeforeShadow(){}onAfterShadow(){}onBeforeRender(){}onAfterRender(){}applyMatrix4(t){this.matrixAutoUpdate&&this.updateMatrix(),this.matrix.premultiply(t),this.matrix.decompose(this.position,this.quaternion,this.scale)}applyQuaternion(t){return this.quaternion.premultiply(t),this}setRotationFromAxisAngle(t,e){this.quaternion.setFromAxisAngle(t,e)}setRotationFromEuler(t){this.quaternion.setFromEuler(t,!0)}setRotationFromMatrix(t){this.quaternion.setFromRotationMatrix(t)}setRotationFromQuaternion(t){this.quaternion.copy(t)}rotateOnAxis(t,e){return Ei.setFromAxisAngle(t,e),this.quaternion.multiply(Ei),this}rotateOnWorldAxis(t,e){return Ei.setFromAxisAngle(t,e),this.quaternion.premultiply(Ei),this}rotateX(t){return this.rotateOnAxis(No,t)}rotateY(t){return this.rotateOnAxis(Fo,t)}rotateZ(t){return this.rotateOnAxis(Oo,t)}translateOnAxis(t,e){return Uo.copy(t).applyQuaternion(this.quaternion),this.position.add(Uo.multiplyScalar(e)),this}translateX(t){return this.translateOnAxis(No,t)}translateY(t){return this.translateOnAxis(Fo,t)}translateZ(t){return this.translateOnAxis(Oo,t)}localToWorld(t){return this.updateWorldMatrix(!0,!1),t.applyMatrix4(this.matrixWorld)}worldToLocal(t){return this.updateWorldMatrix(!0,!1),t.applyMatrix4(_n.copy(this.matrixWorld).invert())}lookAt(t,e,n){t.isVector3?Zs.copy(t):Zs.set(t,e,n);let s=this.parent;this.updateWorldMatrix(!0,!1),is.setFromMatrixPosition(this.matrixWorld),this.isCamera||this.isLight?_n.lookAt(is,Zs,this.up):_n.lookAt(Zs,is,this.up),this.quaternion.setFromRotationMatrix(_n),s&&(_n.extractRotation(s.matrixWorld),Ei.setFromRotationMatrix(_n),this.quaternion.premultiply(Ei.invert()))}add(t){if(arguments.length>1){for(let e=0;e<arguments.length;e++)this.add(arguments[e]);return this}return t===this?(console.error("THREE.Object3D.add: object can't be added as a child of itself.",t),this):(t&&t.isObject3D?(t.removeFromParent(),t.parent=this,this.children.push(t),t.dispatchEvent(Bo),Ti.child=t,this.dispatchEvent(Ti),Ti.child=null):console.error("THREE.Object3D.add: object not an instance of THREE.Object3D.",t),this)}remove(t){if(arguments.length>1){for(let n=0;n<arguments.length;n++)this.remove(arguments[n]);return this}let e=this.children.indexOf(t);return e!==-1&&(t.parent=null,this.children.splice(e,1),t.dispatchEvent(lc),ea.child=t,this.dispatchEvent(ea),ea.child=null),this}removeFromParent(){let t=this.parent;return t!==null&&t.remove(this),this}clear(){return this.remove(...this.children)}attach(t){return this.updateWorldMatrix(!0,!1),_n.copy(this.matrixWorld).invert(),t.parent!==null&&(t.parent.updateWorldMatrix(!0,!1),_n.multiply(t.parent.matrixWorld)),t.applyMatrix4(_n),t.removeFromParent(),t.parent=this,this.children.push(t),t.updateWorldMatrix(!1,!0),t.dispatchEvent(Bo),Ti.child=t,this.dispatchEvent(Ti),Ti.child=null,this}getObjectById(t){return this.getObjectByProperty("id",t)}getObjectByName(t){return this.getObjectByProperty("name",t)}getObjectByProperty(t,e){if(this[t]===e)return this;for(let n=0,s=this.children.length;n<s;n++){let a=this.children[n].getObjectByProperty(t,e);if(a!==void 0)return a}}getObjectsByProperty(t,e,n=[]){this[t]===e&&n.push(this);let s=this.children;for(let r=0,a=s.length;r<a;r++)s[r].getObjectsByProperty(t,e,n);return n}getWorldPosition(t){return this.updateWorldMatrix(!0,!1),t.setFromMatrixPosition(this.matrixWorld)}getWorldQuaternion(t){return this.updateWorldMatrix(!0,!1),this.matrixWorld.decompose(is,t,ac),t}getWorldScale(t){return this.updateWorldMatrix(!0,!1),this.matrixWorld.decompose(is,oc,t),t}getWorldDirection(t){this.updateWorldMatrix(!0,!1);let e=this.matrixWorld.elements;return t.set(e[8],e[9],e[10]).normalize()}raycast(){}traverse(t){t(this);let e=this.children;for(let n=0,s=e.length;n<s;n++)e[n].traverse(t)}traverseVisible(t){if(this.visible===!1)return;t(this);let e=this.children;for(let n=0,s=e.length;n<s;n++)e[n].traverseVisible(t)}traverseAncestors(t){let e=this.parent;e!==null&&(t(e),e.traverseAncestors(t))}updateMatrix(){this.matrix.compose(this.position,this.quaternion,this.scale),this.matrixWorldNeedsUpdate=!0}updateMatrixWorld(t){this.matrixAutoUpdate&&this.updateMatrix(),(this.matrixWorldNeedsUpdate||t)&&(this.matrixWorldAutoUpdate===!0&&(this.parent===null?this.matrixWorld.copy(this.matrix):this.matrixWorld.multiplyMatrices(this.parent.matrixWorld,this.matrix)),this.matrixWorldNeedsUpdate=!1,t=!0);let e=this.children;for(let n=0,s=e.length;n<s;n++)e[n].updateMatrixWorld(t)}updateWorldMatrix(t,e){let n=this.parent;if(t===!0&&n!==null&&n.updateWorldMatrix(!0,!1),this.matrixAutoUpdate&&this.updateMatrix(),this.matrixWorldAutoUpdate===!0&&(this.parent===null?this.matrixWorld.copy(this.matrix):this.matrixWorld.multiplyMatrices(this.parent.matrixWorld,this.matrix)),e===!0){let s=this.children;for(let r=0,a=s.length;r<a;r++)s[r].updateWorldMatrix(!1,!0)}}toJSON(t){let e=t===void 0||typeof t=="string",n={};e&&(t={geometries:{},materials:{},textures:{},images:{},shapes:{},skeletons:{},animations:{},nodes:{}},n.metadata={version:4.7,type:"Object",generator:"Object3D.toJSON"});let s={};s.uuid=this.uuid,s.type=this.type,this.name!==""&&(s.name=this.name),this.castShadow===!0&&(s.castShadow=!0),this.receiveShadow===!0&&(s.receiveShadow=!0),this.visible===!1&&(s.visible=!1),this.frustumCulled===!1&&(s.frustumCulled=!1),this.renderOrder!==0&&(s.renderOrder=this.renderOrder),Object.keys(this.userData).length>0&&(s.userData=this.userData),s.layers=this.layers.mask,s.matrix=this.matrix.toArray(),s.up=this.up.toArray(),this.matrixAutoUpdate===!1&&(s.matrixAutoUpdate=!1),this.isInstancedMesh&&(s.type="InstancedMesh",s.count=this.count,s.instanceMatrix=this.instanceMatrix.toJSON(),this.instanceColor!==null&&(s.instanceColor=this.instanceColor.toJSON())),this.isBatchedMesh&&(s.type="BatchedMesh",s.perObjectFrustumCulled=this.perObjectFrustumCulled,s.sortObjects=this.sortObjects,s.drawRanges=this._drawRanges,s.reservedRanges=this._reservedRanges,s.geometryInfo=this._geometryInfo.map(o=>({...o,boundingBox:o.boundingBox?o.boundingBox.toJSON():void 0,boundingSphere:o.boundingSphere?o.boundingSphere.toJSON():void 0})),s.instanceInfo=this._instanceInfo.map(o=>({...o})),s.availableInstanceIds=this._availableInstanceIds.slice(),s.availableGeometryIds=this._availableGeometryIds.slice(),s.nextIndexStart=this._nextIndexStart,s.nextVertexStart=this._nextVertexStart,s.geometryCount=this._geometryCount,s.maxInstanceCount=this._maxInstanceCount,s.maxVertexCount=this._maxVertexCount,s.maxIndexCount=this._maxIndexCount,s.geometryInitialized=this._geometryInitialized,s.matricesTexture=this._matricesTexture.toJSON(t),s.indirectTexture=this._indirectTexture.toJSON(t),this._colorsTexture!==null&&(s.colorsTexture=this._colorsTexture.toJSON(t)),this.boundingSphere!==null&&(s.boundingSphere=this.boundingSphere.toJSON()),this.boundingBox!==null&&(s.boundingBox=this.boundingBox.toJSON()));function r(o,c){return o[c.uuid]===void 0&&(o[c.uuid]=c.toJSON(t)),c.uuid}if(this.isScene)this.background&&(this.background.isColor?s.background=this.background.toJSON():this.background.isTexture&&(s.background=this.background.toJSON(t).uuid)),this.environment&&this.environment.isTexture&&this.environment.isRenderTargetTexture!==!0&&(s.environment=this.environment.toJSON(t).uuid);else if(this.isMesh||this.isLine||this.isPoints){s.geometry=r(t.geometries,this.geometry);let o=this.geometry.parameters;if(o!==void 0&&o.shapes!==void 0){let c=o.shapes;if(Array.isArray(c))for(let l=0,h=c.length;l<h;l++){let d=c[l];r(t.shapes,d)}else r(t.shapes,c)}}if(this.isSkinnedMesh&&(s.bindMode=this.bindMode,s.bindMatrix=this.bindMatrix.toArray(),this.skeleton!==void 0&&(r(t.skeletons,this.skeleton),s.skeleton=this.skeleton.uuid)),this.material!==void 0)if(Array.isArray(this.material)){let o=[];for(let c=0,l=this.material.length;c<l;c++)o.push(r(t.materials,this.material[c]));s.material=o}else s.material=r(t.materials,this.material);if(this.children.length>0){s.children=[];for(let o=0;o<this.children.length;o++)s.children.push(this.children[o].toJSON(t).object)}if(this.animations.length>0){s.animations=[];for(let o=0;o<this.animations.length;o++){let c=this.animations[o];s.animations.push(r(t.animations,c))}}if(e){let o=a(t.geometries),c=a(t.materials),l=a(t.textures),h=a(t.images),d=a(t.shapes),f=a(t.skeletons),p=a(t.animations),_=a(t.nodes);o.length>0&&(n.geometries=o),c.length>0&&(n.materials=c),l.length>0&&(n.textures=l),h.length>0&&(n.images=h),d.length>0&&(n.shapes=d),f.length>0&&(n.skeletons=f),p.length>0&&(n.animations=p),_.length>0&&(n.nodes=_)}return n.object=s,n;function a(o){let c=[];for(let l in o){let h=o[l];delete h.metadata,c.push(h)}return c}}clone(t){return new this.constructor().copy(this,t)}copy(t,e=!0){if(this.name=t.name,this.up.copy(t.up),this.position.copy(t.position),this.rotation.order=t.rotation.order,this.quaternion.copy(t.quaternion),this.scale.copy(t.scale),this.matrix.copy(t.matrix),this.matrixWorld.copy(t.matrixWorld),this.matrixAutoUpdate=t.matrixAutoUpdate,this.matrixWorldAutoUpdate=t.matrixWorldAutoUpdate,this.matrixWorldNeedsUpdate=t.matrixWorldNeedsUpdate,this.layers.mask=t.layers.mask,this.visible=t.visible,this.castShadow=t.castShadow,this.receiveShadow=t.receiveShadow,this.frustumCulled=t.frustumCulled,this.renderOrder=t.renderOrder,this.animations=t.animations.slice(),this.userData=JSON.parse(JSON.stringify(t.userData)),e===!0)for(let n=0;n<t.children.length;n++){let s=t.children[n];this.add(s.clone())}return this}};_e.DEFAULT_UP=new U(0,1,0);_e.DEFAULT_MATRIX_AUTO_UPDATE=!0;_e.DEFAULT_MATRIX_WORLD_AUTO_UPDATE=!0;var je=new U,xn=new U,na=new U,yn=new U,wi=new U,Ai=new U,zo=new U,ia=new U,sa=new U,ra=new U,aa=new oe,oa=new oe,la=new oe,Nn=class i{constructor(t=new U,e=new U,n=new U){this.a=t,this.b=e,this.c=n}static getNormal(t,e,n,s){s.subVectors(n,e),je.subVectors(t,e),s.cross(je);let r=s.lengthSq();return r>0?s.multiplyScalar(1/Math.sqrt(r)):s.set(0,0,0)}static getBarycoord(t,e,n,s,r){je.subVectors(s,e),xn.subVectors(n,e),na.subVectors(t,e);let a=je.dot(je),o=je.dot(xn),c=je.dot(na),l=xn.dot(xn),h=xn.dot(na),d=a*l-o*o;if(d===0)return r.set(0,0,0),null;let f=1/d,p=(l*c-o*h)*f,_=(a*h-o*c)*f;return r.set(1-p-_,_,p)}static containsPoint(t,e,n,s){return this.getBarycoord(t,e,n,s,yn)===null?!1:yn.x>=0&&yn.y>=0&&yn.x+yn.y<=1}static getInterpolation(t,e,n,s,r,a,o,c){return this.getBarycoord(t,e,n,s,yn)===null?(c.x=0,c.y=0,"z"in c&&(c.z=0),"w"in c&&(c.w=0),null):(c.setScalar(0),c.addScaledVector(r,yn.x),c.addScaledVector(a,yn.y),c.addScaledVector(o,yn.z),c)}static getInterpolatedAttribute(t,e,n,s,r,a){return aa.setScalar(0),oa.setScalar(0),la.setScalar(0),aa.fromBufferAttribute(t,e),oa.fromBufferAttribute(t,n),la.fromBufferAttribute(t,s),a.setScalar(0),a.addScaledVector(aa,r.x),a.addScaledVector(oa,r.y),a.addScaledVector(la,r.z),a}static isFrontFacing(t,e,n,s){return je.subVectors(n,e),xn.subVectors(t,e),je.cross(xn).dot(s)<0}set(t,e,n){return this.a.copy(t),this.b.copy(e),this.c.copy(n),this}setFromPointsAndIndices(t,e,n,s){return this.a.copy(t[e]),this.b.copy(t[n]),this.c.copy(t[s]),this}setFromAttributeAndIndices(t,e,n,s){return this.a.fromBufferAttribute(t,e),this.b.fromBufferAttribute(t,n),this.c.fromBufferAttribute(t,s),this}clone(){return new this.constructor().copy(this)}copy(t){return this.a.copy(t.a),this.b.copy(t.b),this.c.copy(t.c),this}getArea(){return je.subVectors(this.c,this.b),xn.subVectors(this.a,this.b),je.cross(xn).length()*.5}getMidpoint(t){return t.addVectors(this.a,this.b).add(this.c).multiplyScalar(1/3)}getNormal(t){return i.getNormal(this.a,this.b,this.c,t)}getPlane(t){return t.setFromCoplanarPoints(this.a,this.b,this.c)}getBarycoord(t,e){return i.getBarycoord(t,this.a,this.b,this.c,e)}getInterpolation(t,e,n,s,r){return i.getInterpolation(t,this.a,this.b,this.c,e,n,s,r)}containsPoint(t){return i.containsPoint(t,this.a,this.b,this.c)}isFrontFacing(t){return i.isFrontFacing(this.a,this.b,this.c,t)}intersectsBox(t){return t.intersectsTriangle(this)}closestPointToPoint(t,e){let n=this.a,s=this.b,r=this.c,a,o;wi.subVectors(s,n),Ai.subVectors(r,n),ia.subVectors(t,n);let c=wi.dot(ia),l=Ai.dot(ia);if(c<=0&&l<=0)return e.copy(n);sa.subVectors(t,s);let h=wi.dot(sa),d=Ai.dot(sa);if(h>=0&&d<=h)return e.copy(s);let f=c*d-h*l;if(f<=0&&c>=0&&h<=0)return a=c/(c-h),e.copy(n).addScaledVector(wi,a);ra.subVectors(t,r);let p=wi.dot(ra),_=Ai.dot(ra);if(_>=0&&p<=_)return e.copy(r);let y=p*l-c*_;if(y<=0&&l>=0&&_<=0)return o=l/(l-_),e.copy(n).addScaledVector(Ai,o);let m=h*_-p*d;if(m<=0&&d-h>=0&&p-_>=0)return zo.subVectors(r,s),o=(d-h)/(d-h+(p-_)),e.copy(s).addScaledVector(zo,o);let u=1/(m+y+f);return a=y*u,o=f*u,e.copy(n).addScaledVector(wi,a).addScaledVector(Ai,o)}equals(t){return t.a.equals(this.a)&&t.b.equals(this.b)&&t.c.equals(this.c)}},k1={aliceblue:15792383,antiquewhite:16444375,aqua:65535,aquamarine:8388564,azure:15794175,beige:16119260,bisque:16770244,black:0,blanchedalmond:16772045,blue:255,blueviolet:9055202,brown:10824234,burlywood:14596231,cadetblue:6266528,chartreuse:8388352,chocolate:13789470,coral:16744272,cornflowerblue:6591981,cornsilk:16775388,crimson:14423100,cyan:65535,darkblue:139,darkcyan:35723,darkgoldenrod:12092939,darkgray:11119017,darkgreen:25600,darkgrey:11119017,darkkhaki:12433259,darkmagenta:9109643,darkolivegreen:5597999,darkorange:16747520,darkorchid:10040012,darkred:9109504,darksalmon:15308410,darkseagreen:9419919,darkslateblue:4734347,darkslategray:3100495,darkslategrey:3100495,darkturquoise:52945,darkviolet:9699539,deeppink:16716947,deepskyblue:49151,dimgray:6908265,dimgrey:6908265,dodgerblue:2003199,firebrick:11674146,floralwhite:16775920,forestgreen:2263842,fuchsia:16711935,gainsboro:14474460,ghostwhite:16316671,gold:16766720,goldenrod:14329120,gray:8421504,green:32768,greenyellow:11403055,grey:8421504,honeydew:15794160,hotpink:16738740,indianred:13458524,indigo:4915330,ivory:16777200,khaki:15787660,lavender:15132410,lavenderblush:16773365,lawngreen:8190976,lemonchiffon:16775885,lightblue:11393254,lightcoral:15761536,lightcyan:14745599,lightgoldenrodyellow:16448210,lightgray:13882323,lightgreen:9498256,lightgrey:13882323,lightpink:16758465,lightsalmon:16752762,lightseagreen:2142890,lightskyblue:8900346,lightslategray:7833753,lightslategrey:7833753,lightsteelblue:11584734,lightyellow:16777184,lime:65280,limegreen:3329330,linen:16445670,magenta:16711935,maroon:8388608,mediumaquamarine:6737322,mediumblue:205,mediumorchid:12211667,mediumpurple:9662683,mediumseagreen:3978097,mediumslateblue:8087790,mediumspringgreen:64154,mediumturquoise:4772300,mediumvioletred:13047173,midnightblue:1644912,mintcream:16121850,mistyrose:16770273,moccasin:16770229,navajowhite:16768685,navy:128,oldlace:16643558,olive:8421376,olivedrab:7048739,orange:16753920,orangered:16729344,orchid:14315734,palegoldenrod:15657130,palegreen:10025880,paleturquoise:11529966,palevioletred:14381203,papayawhip:16773077,peachpuff:16767673,peru:13468991,pink:16761035,plum:14524637,powderblue:11591910,purple:8388736,rebeccapurple:6697881,red:16711680,rosybrown:12357519,royalblue:4286945,saddlebrown:9127187,salmon:16416882,sandybrown:16032864,seagreen:3050327,seashell:16774638,sienna:10506797,silver:12632256,skyblue:8900331,slateblue:6970061,slategray:7372944,slategrey:7372944,snow:16775930,springgreen:65407,steelblue:4620980,tan:13808780,teal:32896,thistle:14204888,tomato:16737095,turquoise:4251856,violet:15631086,wheat:16113331,white:16777215,whitesmoke:16119285,yellow:16776960,yellowgreen:10145074},Ln={h:0,s:0,l:0},Js={h:0,s:0,l:0};function ca(i,t,e){return e<0&&(e+=1),e>1&&(e-=1),e<1/6?i+(t-i)*6*e:e<1/2?t:e<2/3?i+(t-i)*6*(2/3-e):i}var Ot=class{constructor(t,e,n){return this.isColor=!0,this.r=1,this.g=1,this.b=1,this.set(t,e,n)}set(t,e,n){if(e===void 0&&n===void 0){let s=t;s&&s.isColor?this.copy(s):typeof s=="number"?this.setHex(s):typeof s=="string"&&this.setStyle(s)}else this.setRGB(t,e,n);return this}setScalar(t){return this.r=t,this.g=t,this.b=t,this}setHex(t,e=Fe){return t=Math.floor(t),this.r=(t>>16&255)/255,this.g=(t>>8&255)/255,this.b=(t&255)/255,Ht.colorSpaceToWorking(this,e),this}setRGB(t,e,n,s=Ht.workingColorSpace){return this.r=t,this.g=e,this.b=n,Ht.colorSpaceToWorking(this,s),this}setHSL(t,e,n,s=Ht.workingColorSpace){if(t=Va(t,1),e=Bt(e,0,1),n=Bt(n,0,1),e===0)this.r=this.g=this.b=n;else{let r=n<=.5?n*(1+e):n+e-n*e,a=2*n-r;this.r=ca(a,r,t+1/3),this.g=ca(a,r,t),this.b=ca(a,r,t-1/3)}return Ht.colorSpaceToWorking(this,s),this}setStyle(t,e=Fe){function n(r){r!==void 0&&parseFloat(r)<1&&console.warn("THREE.Color: Alpha component of "+t+" will be ignored.")}let s;if(s=/^(\w+)\(([^\)]*)\)/.exec(t)){let r,a=s[1],o=s[2];switch(a){case"rgb":case"rgba":if(r=/^\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*(?:,\s*(\d*\.?\d+)\s*)?$/.exec(o))return n(r[4]),this.setRGB(Math.min(255,parseInt(r[1],10))/255,Math.min(255,parseInt(r[2],10))/255,Math.min(255,parseInt(r[3],10))/255,e);if(r=/^\s*(\d+)\%\s*,\s*(\d+)\%\s*,\s*(\d+)\%\s*(?:,\s*(\d*\.?\d+)\s*)?$/.exec(o))return n(r[4]),this.setRGB(Math.min(100,parseInt(r[1],10))/100,Math.min(100,parseInt(r[2],10))/100,Math.min(100,parseInt(r[3],10))/100,e);break;case"hsl":case"hsla":if(r=/^\s*(\d*\.?\d+)\s*,\s*(\d*\.?\d+)\%\s*,\s*(\d*\.?\d+)\%\s*(?:,\s*(\d*\.?\d+)\s*)?$/.exec(o))return n(r[4]),this.setHSL(parseFloat(r[1])/360,parseFloat(r[2])/100,parseFloat(r[3])/100,e);break;default:console.warn("THREE.Color: Unknown color model "+t)}}else if(s=/^\#([A-Fa-f\d]+)$/.exec(t)){let r=s[1],a=r.length;if(a===3)return this.setRGB(parseInt(r.charAt(0),16)/15,parseInt(r.charAt(1),16)/15,parseInt(r.charAt(2),16)/15,e);if(a===6)return this.setHex(parseInt(r,16),e);console.warn("THREE.Color: Invalid hex color "+t)}else if(t&&t.length>0)return this.setColorName(t,e);return this}setColorName(t,e=Fe){let n=k1[t.toLowerCase()];return n!==void 0?this.setHex(n,e):console.warn("THREE.Color: Unknown color "+t),this}clone(){return new this.constructor(this.r,this.g,this.b)}copy(t){return this.r=t.r,this.g=t.g,this.b=t.b,this}copySRGBToLinear(t){return this.r=vn(t.r),this.g=vn(t.g),this.b=vn(t.b),this}copyLinearToSRGB(t){return this.r=Di(t.r),this.g=Di(t.g),this.b=Di(t.b),this}convertSRGBToLinear(){return this.copySRGBToLinear(this),this}convertLinearToSRGB(){return this.copyLinearToSRGB(this),this}getHex(t=Fe){return Ht.workingToColorSpace(ve.copy(this),t),Math.round(Bt(ve.r*255,0,255))*65536+Math.round(Bt(ve.g*255,0,255))*256+Math.round(Bt(ve.b*255,0,255))}getHexString(t=Fe){return("000000"+this.getHex(t).toString(16)).slice(-6)}getHSL(t,e=Ht.workingColorSpace){Ht.workingToColorSpace(ve.copy(this),e);let n=ve.r,s=ve.g,r=ve.b,a=Math.max(n,s,r),o=Math.min(n,s,r),c,l,h=(o+a)/2;if(o===a)c=0,l=0;else{let d=a-o;switch(l=h<=.5?d/(a+o):d/(2-a-o),a){case n:c=(s-r)/d+(s<r?6:0);break;case s:c=(r-n)/d+2;break;case r:c=(n-s)/d+4;break}c/=6}return t.h=c,t.s=l,t.l=h,t}getRGB(t,e=Ht.workingColorSpace){return Ht.workingToColorSpace(ve.copy(this),e),t.r=ve.r,t.g=ve.g,t.b=ve.b,t}getStyle(t=Fe){Ht.workingToColorSpace(ve.copy(this),t);let e=ve.r,n=ve.g,s=ve.b;return t!==Fe?`color(${t} ${e.toFixed(3)} ${n.toFixed(3)} ${s.toFixed(3)})`:`rgb(${Math.round(e*255)},${Math.round(n*255)},${Math.round(s*255)})`}offsetHSL(t,e,n){return this.getHSL(Ln),this.setHSL(Ln.h+t,Ln.s+e,Ln.l+n)}add(t){return this.r+=t.r,this.g+=t.g,this.b+=t.b,this}addColors(t,e){return this.r=t.r+e.r,this.g=t.g+e.g,this.b=t.b+e.b,this}addScalar(t){return this.r+=t,this.g+=t,this.b+=t,this}sub(t){return this.r=Math.max(0,this.r-t.r),this.g=Math.max(0,this.g-t.g),this.b=Math.max(0,this.b-t.b),this}multiply(t){return this.r*=t.r,this.g*=t.g,this.b*=t.b,this}multiplyScalar(t){return this.r*=t,this.g*=t,this.b*=t,this}lerp(t,e){return this.r+=(t.r-this.r)*e,this.g+=(t.g-this.g)*e,this.b+=(t.b-this.b)*e,this}lerpColors(t,e,n){return this.r=t.r+(e.r-t.r)*n,this.g=t.g+(e.g-t.g)*n,this.b=t.b+(e.b-t.b)*n,this}lerpHSL(t,e){this.getHSL(Ln),t.getHSL(Js);let n=os(Ln.h,Js.h,e),s=os(Ln.s,Js.s,e),r=os(Ln.l,Js.l,e);return this.setHSL(n,s,r),this}setFromVector3(t){return this.r=t.x,this.g=t.y,this.b=t.z,this}applyMatrix3(t){let e=this.r,n=this.g,s=this.b,r=t.elements;return this.r=r[0]*e+r[3]*n+r[6]*s,this.g=r[1]*e+r[4]*n+r[7]*s,this.b=r[2]*e+r[5]*n+r[8]*s,this}equals(t){return t.r===this.r&&t.g===this.g&&t.b===this.b}fromArray(t,e=0){return this.r=t[e],this.g=t[e+1],this.b=t[e+2],this}toArray(t=[],e=0){return t[e]=this.r,t[e+1]=this.g,t[e+2]=this.b,t}fromBufferAttribute(t,e){return this.r=t.getX(e),this.g=t.getY(e),this.b=t.getZ(e),this}toJSON(){return this.getHex()}*[Symbol.iterator](){yield this.r,yield this.g,yield this.b}},ve=new Ot;Ot.NAMES=k1;var cc=0,Sn=class extends an{constructor(){super(),this.isMaterial=!0,Object.defineProperty(this,"id",{value:cc++}),this.uuid=Xi(),this.name="",this.type="Material",this.blending=ti,this.side=Mn,this.vertexColors=!1,this.opacity=1,this.transparent=!1,this.alphaHash=!1,this.blendSrc=cr,this.blendDst=hr,this.blendEquation=On,this.blendSrcAlpha=null,this.blendDstAlpha=null,this.blendEquationAlpha=null,this.blendColor=new Ot(0,0,0),this.blendAlpha=0,this.depthFunc=ei,this.depthTest=!0,this.depthWrite=!0,this.stencilWriteMask=255,this.stencilFunc=xa,this.stencilRef=0,this.stencilFuncMask=255,this.stencilFail=Qn,this.stencilZFail=Qn,this.stencilZPass=Qn,this.stencilWrite=!1,this.clippingPlanes=null,this.clipIntersection=!1,this.clipShadows=!1,this.shadowSide=null,this.colorWrite=!0,this.precision=null,this.polygonOffset=!1,this.polygonOffsetFactor=0,this.polygonOffsetUnits=0,this.dithering=!1,this.alphaToCoverage=!1,this.premultipliedAlpha=!1,this.forceSinglePass=!1,this.allowOverride=!0,this.visible=!0,this.toneMapped=!0,this.userData={},this.version=0,this._alphaTest=0}get alphaTest(){return this._alphaTest}set alphaTest(t){this._alphaTest>0!=t>0&&this.version++,this._alphaTest=t}onBeforeRender(){}onBeforeCompile(){}customProgramCacheKey(){return this.onBeforeCompile.toString()}setValues(t){if(t!==void 0)for(let e in t){let n=t[e];if(n===void 0){console.warn(`THREE.Material: parameter '${e}' has value of undefined.`);continue}let s=this[e];if(s===void 0){console.warn(`THREE.Material: '${e}' is not a property of THREE.${this.type}.`);continue}s&&s.isColor?s.set(n):s&&s.isVector3&&n&&n.isVector3?s.copy(n):this[e]=n}}toJSON(t){let e=t===void 0||typeof t=="string";e&&(t={textures:{},images:{}});let n={metadata:{version:4.7,type:"Material",generator:"Material.toJSON"}};n.uuid=this.uuid,n.type=this.type,this.name!==""&&(n.name=this.name),this.color&&this.color.isColor&&(n.color=this.color.getHex()),this.roughness!==void 0&&(n.roughness=this.roughness),this.metalness!==void 0&&(n.metalness=this.metalness),this.sheen!==void 0&&(n.sheen=this.sheen),this.sheenColor&&this.sheenColor.isColor&&(n.sheenColor=this.sheenColor.getHex()),this.sheenRoughness!==void 0&&(n.sheenRoughness=this.sheenRoughness),this.emissive&&this.emissive.isColor&&(n.emissive=this.emissive.getHex()),this.emissiveIntensity!==void 0&&this.emissiveIntensity!==1&&(n.emissiveIntensity=this.emissiveIntensity),this.specular&&this.specular.isColor&&(n.specular=this.specular.getHex()),this.specularIntensity!==void 0&&(n.specularIntensity=this.specularIntensity),this.specularColor&&this.specularColor.isColor&&(n.specularColor=this.specularColor.getHex()),this.shininess!==void 0&&(n.shininess=this.shininess),this.clearcoat!==void 0&&(n.clearcoat=this.clearcoat),this.clearcoatRoughness!==void 0&&(n.clearcoatRoughness=this.clearcoatRoughness),this.clearcoatMap&&this.clearcoatMap.isTexture&&(n.clearcoatMap=this.clearcoatMap.toJSON(t).uuid),this.clearcoatRoughnessMap&&this.clearcoatRoughnessMap.isTexture&&(n.clearcoatRoughnessMap=this.clearcoatRoughnessMap.toJSON(t).uuid),this.clearcoatNormalMap&&this.clearcoatNormalMap.isTexture&&(n.clearcoatNormalMap=this.clearcoatNormalMap.toJSON(t).uuid,n.clearcoatNormalScale=this.clearcoatNormalScale.toArray()),this.sheenColorMap&&this.sheenColorMap.isTexture&&(n.sheenColorMap=this.sheenColorMap.toJSON(t).uuid),this.sheenRoughnessMap&&this.sheenRoughnessMap.isTexture&&(n.sheenRoughnessMap=this.sheenRoughnessMap.toJSON(t).uuid),this.dispersion!==void 0&&(n.dispersion=this.dispersion),this.iridescence!==void 0&&(n.iridescence=this.iridescence),this.iridescenceIOR!==void 0&&(n.iridescenceIOR=this.iridescenceIOR),this.iridescenceThicknessRange!==void 0&&(n.iridescenceThicknessRange=this.iridescenceThicknessRange),this.iridescenceMap&&this.iridescenceMap.isTexture&&(n.iridescenceMap=this.iridescenceMap.toJSON(t).uuid),this.iridescenceThicknessMap&&this.iridescenceThicknessMap.isTexture&&(n.iridescenceThicknessMap=this.iridescenceThicknessMap.toJSON(t).uuid),this.anisotropy!==void 0&&(n.anisotropy=this.anisotropy),this.anisotropyRotation!==void 0&&(n.anisotropyRotation=this.anisotropyRotation),this.anisotropyMap&&this.anisotropyMap.isTexture&&(n.anisotropyMap=this.anisotropyMap.toJSON(t).uuid),this.map&&this.map.isTexture&&(n.map=this.map.toJSON(t).uuid),this.matcap&&this.matcap.isTexture&&(n.matcap=this.matcap.toJSON(t).uuid),this.alphaMap&&this.alphaMap.isTexture&&(n.alphaMap=this.alphaMap.toJSON(t).uuid),this.lightMap&&this.lightMap.isTexture&&(n.lightMap=this.lightMap.toJSON(t).uuid,n.lightMapIntensity=this.lightMapIntensity),this.aoMap&&this.aoMap.isTexture&&(n.aoMap=this.aoMap.toJSON(t).uuid,n.aoMapIntensity=this.aoMapIntensity),this.bumpMap&&this.bumpMap.isTexture&&(n.bumpMap=this.bumpMap.toJSON(t).uuid,n.bumpScale=this.bumpScale),this.normalMap&&this.normalMap.isTexture&&(n.normalMap=this.normalMap.toJSON(t).uuid,n.normalMapType=this.normalMapType,n.normalScale=this.normalScale.toArray()),this.displacementMap&&this.displacementMap.isTexture&&(n.displacementMap=this.displacementMap.toJSON(t).uuid,n.displacementScale=this.displacementScale,n.displacementBias=this.displacementBias),this.roughnessMap&&this.roughnessMap.isTexture&&(n.roughnessMap=this.roughnessMap.toJSON(t).uuid),this.metalnessMap&&this.metalnessMap.isTexture&&(n.metalnessMap=this.metalnessMap.toJSON(t).uuid),this.emissiveMap&&this.emissiveMap.isTexture&&(n.emissiveMap=this.emissiveMap.toJSON(t).uuid),this.specularMap&&this.specularMap.isTexture&&(n.specularMap=this.specularMap.toJSON(t).uuid),this.specularIntensityMap&&this.specularIntensityMap.isTexture&&(n.specularIntensityMap=this.specularIntensityMap.toJSON(t).uuid),this.specularColorMap&&this.specularColorMap.isTexture&&(n.specularColorMap=this.specularColorMap.toJSON(t).uuid),this.envMap&&this.envMap.isTexture&&(n.envMap=this.envMap.toJSON(t).uuid,this.combine!==void 0&&(n.combine=this.combine)),this.envMapRotation!==void 0&&(n.envMapRotation=this.envMapRotation.toArray()),this.envMapIntensity!==void 0&&(n.envMapIntensity=this.envMapIntensity),this.reflectivity!==void 0&&(n.reflectivity=this.reflectivity),this.refractionRatio!==void 0&&(n.refractionRatio=this.refractionRatio),this.gradientMap&&this.gradientMap.isTexture&&(n.gradientMap=this.gradientMap.toJSON(t).uuid),this.transmission!==void 0&&(n.transmission=this.transmission),this.transmissionMap&&this.transmissionMap.isTexture&&(n.transmissionMap=this.transmissionMap.toJSON(t).uuid),this.thickness!==void 0&&(n.thickness=this.thickness),this.thicknessMap&&this.thicknessMap.isTexture&&(n.thicknessMap=this.thicknessMap.toJSON(t).uuid),this.attenuationDistance!==void 0&&this.attenuationDistance!==1/0&&(n.attenuationDistance=this.attenuationDistance),this.attenuationColor!==void 0&&(n.attenuationColor=this.attenuationColor.getHex()),this.size!==void 0&&(n.size=this.size),this.shadowSide!==null&&(n.shadowSide=this.shadowSide),this.sizeAttenuation!==void 0&&(n.sizeAttenuation=this.sizeAttenuation),this.blending!==ti&&(n.blending=this.blending),this.side!==Mn&&(n.side=this.side),this.vertexColors===!0&&(n.vertexColors=!0),this.opacity<1&&(n.opacity=this.opacity),this.transparent===!0&&(n.transparent=!0),this.blendSrc!==cr&&(n.blendSrc=this.blendSrc),this.blendDst!==hr&&(n.blendDst=this.blendDst),this.blendEquation!==On&&(n.blendEquation=this.blendEquation),this.blendSrcAlpha!==null&&(n.blendSrcAlpha=this.blendSrcAlpha),this.blendDstAlpha!==null&&(n.blendDstAlpha=this.blendDstAlpha),this.blendEquationAlpha!==null&&(n.blendEquationAlpha=this.blendEquationAlpha),this.blendColor&&this.blendColor.isColor&&(n.blendColor=this.blendColor.getHex()),this.blendAlpha!==0&&(n.blendAlpha=this.blendAlpha),this.depthFunc!==ei&&(n.depthFunc=this.depthFunc),this.depthTest===!1&&(n.depthTest=this.depthTest),this.depthWrite===!1&&(n.depthWrite=this.depthWrite),this.colorWrite===!1&&(n.colorWrite=this.colorWrite),this.stencilWriteMask!==255&&(n.stencilWriteMask=this.stencilWriteMask),this.stencilFunc!==xa&&(n.stencilFunc=this.stencilFunc),this.stencilRef!==0&&(n.stencilRef=this.stencilRef),this.stencilFuncMask!==255&&(n.stencilFuncMask=this.stencilFuncMask),this.stencilFail!==Qn&&(n.stencilFail=this.stencilFail),this.stencilZFail!==Qn&&(n.stencilZFail=this.stencilZFail),this.stencilZPass!==Qn&&(n.stencilZPass=this.stencilZPass),this.stencilWrite===!0&&(n.stencilWrite=this.stencilWrite),this.rotation!==void 0&&this.rotation!==0&&(n.rotation=this.rotation),this.polygonOffset===!0&&(n.polygonOffset=!0),this.polygonOffsetFactor!==0&&(n.polygonOffsetFactor=this.polygonOffsetFactor),this.polygonOffsetUnits!==0&&(n.polygonOffsetUnits=this.polygonOffsetUnits),this.linewidth!==void 0&&this.linewidth!==1&&(n.linewidth=this.linewidth),this.dashSize!==void 0&&(n.dashSize=this.dashSize),this.gapSize!==void 0&&(n.gapSize=this.gapSize),this.scale!==void 0&&(n.scale=this.scale),this.dithering===!0&&(n.dithering=!0),this.alphaTest>0&&(n.alphaTest=this.alphaTest),this.alphaHash===!0&&(n.alphaHash=!0),this.alphaToCoverage===!0&&(n.alphaToCoverage=!0),this.premultipliedAlpha===!0&&(n.premultipliedAlpha=!0),this.forceSinglePass===!0&&(n.forceSinglePass=!0),this.wireframe===!0&&(n.wireframe=!0),this.wireframeLinewidth>1&&(n.wireframeLinewidth=this.wireframeLinewidth),this.wireframeLinecap!=="round"&&(n.wireframeLinecap=this.wireframeLinecap),this.wireframeLinejoin!=="round"&&(n.wireframeLinejoin=this.wireframeLinejoin),this.flatShading===!0&&(n.flatShading=!0),this.visible===!1&&(n.visible=!1),this.toneMapped===!1&&(n.toneMapped=!1),this.fog===!1&&(n.fog=!1),Object.keys(this.userData).length>0&&(n.userData=this.userData);function s(r){let a=[];for(let o in r){let c=r[o];delete c.metadata,a.push(c)}return a}if(e){let r=s(t.textures),a=s(t.images);r.length>0&&(n.textures=r),a.length>0&&(n.images=a)}return n}clone(){return new this.constructor().copy(this)}copy(t){this.name=t.name,this.blending=t.blending,this.side=t.side,this.vertexColors=t.vertexColors,this.opacity=t.opacity,this.transparent=t.transparent,this.blendSrc=t.blendSrc,this.blendDst=t.blendDst,this.blendEquation=t.blendEquation,this.blendSrcAlpha=t.blendSrcAlpha,this.blendDstAlpha=t.blendDstAlpha,this.blendEquationAlpha=t.blendEquationAlpha,this.blendColor.copy(t.blendColor),this.blendAlpha=t.blendAlpha,this.depthFunc=t.depthFunc,this.depthTest=t.depthTest,this.depthWrite=t.depthWrite,this.stencilWriteMask=t.stencilWriteMask,this.stencilFunc=t.stencilFunc,this.stencilRef=t.stencilRef,this.stencilFuncMask=t.stencilFuncMask,this.stencilFail=t.stencilFail,this.stencilZFail=t.stencilZFail,this.stencilZPass=t.stencilZPass,this.stencilWrite=t.stencilWrite;let e=t.clippingPlanes,n=null;if(e!==null){let s=e.length;n=new Array(s);for(let r=0;r!==s;++r)n[r]=e[r].clone()}return this.clippingPlanes=n,this.clipIntersection=t.clipIntersection,this.clipShadows=t.clipShadows,this.shadowSide=t.shadowSide,this.colorWrite=t.colorWrite,this.precision=t.precision,this.polygonOffset=t.polygonOffset,this.polygonOffsetFactor=t.polygonOffsetFactor,this.polygonOffsetUnits=t.polygonOffsetUnits,this.dithering=t.dithering,this.alphaTest=t.alphaTest,this.alphaHash=t.alphaHash,this.alphaToCoverage=t.alphaToCoverage,this.premultipliedAlpha=t.premultipliedAlpha,this.forceSinglePass=t.forceSinglePass,this.visible=t.visible,this.toneMapped=t.toneMapped,this.userData=JSON.parse(JSON.stringify(t.userData)),this}dispose(){this.dispatchEvent({type:"dispose"})}set needsUpdate(t){t===!0&&this.version++}},Bn=class extends Sn{constructor(t){super(),this.isMeshBasicMaterial=!0,this.type="MeshBasicMaterial",this.color=new Ot(16777215),this.map=null,this.lightMap=null,this.lightMapIntensity=1,this.aoMap=null,this.aoMapIntensity=1,this.specularMap=null,this.alphaMap=null,this.envMap=null,this.envMapRotation=new en,this.combine=Ca,this.reflectivity=1,this.refractionRatio=.98,this.wireframe=!1,this.wireframeLinewidth=1,this.wireframeLinecap="round",this.wireframeLinejoin="round",this.fog=!0,this.setValues(t)}copy(t){return super.copy(t),this.color.copy(t.color),this.map=t.map,this.lightMap=t.lightMap,this.lightMapIntensity=t.lightMapIntensity,this.aoMap=t.aoMap,this.aoMapIntensity=t.aoMapIntensity,this.specularMap=t.specularMap,this.alphaMap=t.alphaMap,this.envMap=t.envMap,this.envMapRotation.copy(t.envMapRotation),this.combine=t.combine,this.reflectivity=t.reflectivity,this.refractionRatio=t.refractionRatio,this.wireframe=t.wireframe,this.wireframeLinewidth=t.wireframeLinewidth,this.wireframeLinecap=t.wireframeLinecap,this.wireframeLinejoin=t.wireframeLinejoin,this.fog=t.fog,this}};var ue=new U,$s=new It,hc=0,Oe=class{constructor(t,e,n=!1){if(Array.isArray(t))throw new TypeError("THREE.BufferAttribute: array should be a Typed Array.");this.isBufferAttribute=!0,Object.defineProperty(this,"id",{value:hc++}),this.name="",this.array=t,this.itemSize=e,this.count=t!==void 0?t.length/e:0,this.normalized=n,this.usage=ya,this.updateRanges=[],this.gpuType=un,this.version=0}onUploadCallback(){}set needsUpdate(t){t===!0&&this.version++}setUsage(t){return this.usage=t,this}addUpdateRange(t,e){this.updateRanges.push({start:t,count:e})}clearUpdateRanges(){this.updateRanges.length=0}copy(t){return this.name=t.name,this.array=new t.array.constructor(t.array),this.itemSize=t.itemSize,this.count=t.count,this.normalized=t.normalized,this.usage=t.usage,this.gpuType=t.gpuType,this}copyAt(t,e,n){t*=this.itemSize,n*=e.itemSize;for(let s=0,r=this.itemSize;s<r;s++)this.array[t+s]=e.array[n+s];return this}copyArray(t){return this.array.set(t),this}applyMatrix3(t){if(this.itemSize===2)for(let e=0,n=this.count;e<n;e++)$s.fromBufferAttribute(this,e),$s.applyMatrix3(t),this.setXY(e,$s.x,$s.y);else if(this.itemSize===3)for(let e=0,n=this.count;e<n;e++)ue.fromBufferAttribute(this,e),ue.applyMatrix3(t),this.setXYZ(e,ue.x,ue.y,ue.z);return this}applyMatrix4(t){for(let e=0,n=this.count;e<n;e++)ue.fromBufferAttribute(this,e),ue.applyMatrix4(t),this.setXYZ(e,ue.x,ue.y,ue.z);return this}applyNormalMatrix(t){for(let e=0,n=this.count;e<n;e++)ue.fromBufferAttribute(this,e),ue.applyNormalMatrix(t),this.setXYZ(e,ue.x,ue.y,ue.z);return this}transformDirection(t){for(let e=0,n=this.count;e<n;e++)ue.fromBufferAttribute(this,e),ue.transformDirection(t),this.setXYZ(e,ue.x,ue.y,ue.z);return this}set(t,e=0){return this.array.set(t,e),this}getComponent(t,e){let n=this.array[t*this.itemSize+e];return this.normalized&&(n=Pi(n,this.array)),n}setComponent(t,e,n){return this.normalized&&(n=Ee(n,this.array)),this.array[t*this.itemSize+e]=n,this}getX(t){let e=this.array[t*this.itemSize];return this.normalized&&(e=Pi(e,this.array)),e}setX(t,e){return this.normalized&&(e=Ee(e,this.array)),this.array[t*this.itemSize]=e,this}getY(t){let e=this.array[t*this.itemSize+1];return this.normalized&&(e=Pi(e,this.array)),e}setY(t,e){return this.normalized&&(e=Ee(e,this.array)),this.array[t*this.itemSize+1]=e,this}getZ(t){let e=this.array[t*this.itemSize+2];return this.normalized&&(e=Pi(e,this.array)),e}setZ(t,e){return this.normalized&&(e=Ee(e,this.array)),this.array[t*this.itemSize+2]=e,this}getW(t){let e=this.array[t*this.itemSize+3];return this.normalized&&(e=Pi(e,this.array)),e}setW(t,e){return this.normalized&&(e=Ee(e,this.array)),this.array[t*this.itemSize+3]=e,this}setXY(t,e,n){return t*=this.itemSize,this.normalized&&(e=Ee(e,this.array),n=Ee(n,this.array)),this.array[t+0]=e,this.array[t+1]=n,this}setXYZ(t,e,n,s){return t*=this.itemSize,this.normalized&&(e=Ee(e,this.array),n=Ee(n,this.array),s=Ee(s,this.array)),this.array[t+0]=e,this.array[t+1]=n,this.array[t+2]=s,this}setXYZW(t,e,n,s,r){return t*=this.itemSize,this.normalized&&(e=Ee(e,this.array),n=Ee(n,this.array),s=Ee(s,this.array),r=Ee(r,this.array)),this.array[t+0]=e,this.array[t+1]=n,this.array[t+2]=s,this.array[t+3]=r,this}onUpload(t){return this.onUploadCallback=t,this}clone(){return new this.constructor(this.array,this.itemSize).copy(this)}toJSON(){let t={itemSize:this.itemSize,type:this.array.constructor.name,array:Array.from(this.array),normalized:this.normalized};return this.name!==""&&(t.name=this.name),this.usage!==ya&&(t.usage=this.usage),t}};var ps=class extends Oe{constructor(t,e,n){super(new Uint16Array(t),e,n)}};var ms=class extends Oe{constructor(t,e,n){super(new Uint32Array(t),e,n)}};var Me=class extends Oe{constructor(t,e,n){super(new Float32Array(t),e,n)}},uc=0,Ge=new se,ha=new _e,Ci=new U,Ne=new ln,ss=new ln,ge=new U,Ze=class i extends an{constructor(){super(),this.isBufferGeometry=!0,Object.defineProperty(this,"id",{value:uc++}),this.uuid=Xi(),this.name="",this.type="BufferGeometry",this.index=null,this.indirect=null,this.attributes={},this.morphAttributes={},this.morphTargetsRelative=!1,this.groups=[],this.boundingBox=null,this.boundingSphere=null,this.drawRange={start:0,count:1/0},this.userData={}}getIndex(){return this.index}setIndex(t){return Array.isArray(t)?this.index=new(Ha(t)?ms:ps)(t,1):this.index=t,this}setIndirect(t){return this.indirect=t,this}getIndirect(){return this.indirect}getAttribute(t){return this.attributes[t]}setAttribute(t,e){return this.attributes[t]=e,this}deleteAttribute(t){return delete this.attributes[t],this}hasAttribute(t){return this.attributes[t]!==void 0}addGroup(t,e,n=0){this.groups.push({start:t,count:e,materialIndex:n})}clearGroups(){this.groups=[]}setDrawRange(t,e){this.drawRange.start=t,this.drawRange.count=e}applyMatrix4(t){let e=this.attributes.position;e!==void 0&&(e.applyMatrix4(t),e.needsUpdate=!0);let n=this.attributes.normal;if(n!==void 0){let r=new Lt().getNormalMatrix(t);n.applyNormalMatrix(r),n.needsUpdate=!0}let s=this.attributes.tangent;return s!==void 0&&(s.transformDirection(t),s.needsUpdate=!0),this.boundingBox!==null&&this.computeBoundingBox(),this.boundingSphere!==null&&this.computeBoundingSphere(),this}applyQuaternion(t){return Ge.makeRotationFromQuaternion(t),this.applyMatrix4(Ge),this}rotateX(t){return Ge.makeRotationX(t),this.applyMatrix4(Ge),this}rotateY(t){return Ge.makeRotationY(t),this.applyMatrix4(Ge),this}rotateZ(t){return Ge.makeRotationZ(t),this.applyMatrix4(Ge),this}translate(t,e,n){return Ge.makeTranslation(t,e,n),this.applyMatrix4(Ge),this}scale(t,e,n){return Ge.makeScale(t,e,n),this.applyMatrix4(Ge),this}lookAt(t){return ha.lookAt(t),ha.updateMatrix(),this.applyMatrix4(ha.matrix),this}center(){return this.computeBoundingBox(),this.boundingBox.getCenter(Ci).negate(),this.translate(Ci.x,Ci.y,Ci.z),this}setFromPoints(t){let e=this.getAttribute("position");if(e===void 0){let n=[];for(let s=0,r=t.length;s<r;s++){let a=t[s];n.push(a.x,a.y,a.z||0)}this.setAttribute("position",new Me(n,3))}else{let n=Math.min(t.length,e.count);for(let s=0;s<n;s++){let r=t[s];e.setXYZ(s,r.x,r.y,r.z||0)}t.length>e.count&&console.warn("THREE.BufferGeometry: Buffer size too small for points data. Use .dispose() and create a new geometry."),e.needsUpdate=!0}return this}computeBoundingBox(){this.boundingBox===null&&(this.boundingBox=new ln);let t=this.attributes.position,e=this.morphAttributes.position;if(t&&t.isGLBufferAttribute){console.error("THREE.BufferGeometry.computeBoundingBox(): GLBufferAttribute requires a manual bounding box.",this),this.boundingBox.set(new U(-1/0,-1/0,-1/0),new U(1/0,1/0,1/0));return}if(t!==void 0){if(this.boundingBox.setFromBufferAttribute(t),e)for(let n=0,s=e.length;n<s;n++){let r=e[n];Ne.setFromBufferAttribute(r),this.morphTargetsRelative?(ge.addVectors(this.boundingBox.min,Ne.min),this.boundingBox.expandByPoint(ge),ge.addVectors(this.boundingBox.max,Ne.max),this.boundingBox.expandByPoint(ge)):(this.boundingBox.expandByPoint(Ne.min),this.boundingBox.expandByPoint(Ne.max))}}else this.boundingBox.makeEmpty();(isNaN(this.boundingBox.min.x)||isNaN(this.boundingBox.min.y)||isNaN(this.boundingBox.min.z))&&console.error('THREE.BufferGeometry.computeBoundingBox(): Computed min/max have NaN values. The "position" attribute is likely to have NaN values.',this)}computeBoundingSphere(){this.boundingSphere===null&&(this.boundingSphere=new ii);let t=this.attributes.position,e=this.morphAttributes.position;if(t&&t.isGLBufferAttribute){console.error("THREE.BufferGeometry.computeBoundingSphere(): GLBufferAttribute requires a manual bounding sphere.",this),this.boundingSphere.set(new U,1/0);return}if(t){let n=this.boundingSphere.center;if(Ne.setFromBufferAttribute(t),e)for(let r=0,a=e.length;r<a;r++){let o=e[r];ss.setFromBufferAttribute(o),this.morphTargetsRelative?(ge.addVectors(Ne.min,ss.min),Ne.expandByPoint(ge),ge.addVectors(Ne.max,ss.max),Ne.expandByPoint(ge)):(Ne.expandByPoint(ss.min),Ne.expandByPoint(ss.max))}Ne.getCenter(n);let s=0;for(let r=0,a=t.count;r<a;r++)ge.fromBufferAttribute(t,r),s=Math.max(s,n.distanceToSquared(ge));if(e)for(let r=0,a=e.length;r<a;r++){let o=e[r],c=this.morphTargetsRelative;for(let l=0,h=o.count;l<h;l++)ge.fromBufferAttribute(o,l),c&&(Ci.fromBufferAttribute(t,l),ge.add(Ci)),s=Math.max(s,n.distanceToSquared(ge))}this.boundingSphere.radius=Math.sqrt(s),isNaN(this.boundingSphere.radius)&&console.error('THREE.BufferGeometry.computeBoundingSphere(): Computed radius is NaN. The "position" attribute is likely to have NaN values.',this)}}computeTangents(){let t=this.index,e=this.attributes;if(t===null||e.position===void 0||e.normal===void 0||e.uv===void 0){console.error("THREE.BufferGeometry: .computeTangents() failed. Missing required attributes (index, position, normal or uv)");return}let n=e.position,s=e.normal,r=e.uv;this.hasAttribute("tangent")===!1&&this.setAttribute("tangent",new Oe(new Float32Array(4*n.count),4));let a=this.getAttribute("tangent"),o=[],c=[];for(let F=0;F<n.count;F++)o[F]=new U,c[F]=new U;let l=new U,h=new U,d=new U,f=new It,p=new It,_=new It,y=new U,m=new U;function u(F,M,v){l.fromBufferAttribute(n,F),h.fromBufferAttribute(n,M),d.fromBufferAttribute(n,v),f.fromBufferAttribute(r,F),p.fromBufferAttribute(r,M),_.fromBufferAttribute(r,v),h.sub(l),d.sub(l),p.sub(f),_.sub(f);let I=1/(p.x*_.y-_.x*p.y);isFinite(I)&&(y.copy(h).multiplyScalar(_.y).addScaledVector(d,-p.y).multiplyScalar(I),m.copy(d).multiplyScalar(p.x).addScaledVector(h,-_.x).multiplyScalar(I),o[F].add(y),o[M].add(y),o[v].add(y),c[F].add(m),c[M].add(m),c[v].add(m))}let w=this.groups;w.length===0&&(w=[{start:0,count:t.count}]);for(let F=0,M=w.length;F<M;++F){let v=w[F],I=v.start,z=v.count;for(let H=I,X=I+z;H<X;H+=3)u(t.getX(H+0),t.getX(H+1),t.getX(H+2))}let T=new U,b=new U,R=new U,A=new U;function P(F){R.fromBufferAttribute(s,F),A.copy(R);let M=o[F];T.copy(M),T.sub(R.multiplyScalar(R.dot(M))).normalize(),b.crossVectors(A,M);let I=b.dot(c[F])<0?-1:1;a.setXYZW(F,T.x,T.y,T.z,I)}for(let F=0,M=w.length;F<M;++F){let v=w[F],I=v.start,z=v.count;for(let H=I,X=I+z;H<X;H+=3)P(t.getX(H+0)),P(t.getX(H+1)),P(t.getX(H+2))}}computeVertexNormals(){let t=this.index,e=this.getAttribute("position");if(e!==void 0){let n=this.getAttribute("normal");if(n===void 0)n=new Oe(new Float32Array(e.count*3),3),this.setAttribute("normal",n);else for(let f=0,p=n.count;f<p;f++)n.setXYZ(f,0,0,0);let s=new U,r=new U,a=new U,o=new U,c=new U,l=new U,h=new U,d=new U;if(t)for(let f=0,p=t.count;f<p;f+=3){let _=t.getX(f+0),y=t.getX(f+1),m=t.getX(f+2);s.fromBufferAttribute(e,_),r.fromBufferAttribute(e,y),a.fromBufferAttribute(e,m),h.subVectors(a,r),d.subVectors(s,r),h.cross(d),o.fromBufferAttribute(n,_),c.fromBufferAttribute(n,y),l.fromBufferAttribute(n,m),o.add(h),c.add(h),l.add(h),n.setXYZ(_,o.x,o.y,o.z),n.setXYZ(y,c.x,c.y,c.z),n.setXYZ(m,l.x,l.y,l.z)}else for(let f=0,p=e.count;f<p;f+=3)s.fromBufferAttribute(e,f+0),r.fromBufferAttribute(e,f+1),a.fromBufferAttribute(e,f+2),h.subVectors(a,r),d.subVectors(s,r),h.cross(d),n.setXYZ(f+0,h.x,h.y,h.z),n.setXYZ(f+1,h.x,h.y,h.z),n.setXYZ(f+2,h.x,h.y,h.z);this.normalizeNormals(),n.needsUpdate=!0}}normalizeNormals(){let t=this.attributes.normal;for(let e=0,n=t.count;e<n;e++)ge.fromBufferAttribute(t,e),ge.normalize(),t.setXYZ(e,ge.x,ge.y,ge.z)}toNonIndexed(){function t(o,c){let l=o.array,h=o.itemSize,d=o.normalized,f=new l.constructor(c.length*h),p=0,_=0;for(let y=0,m=c.length;y<m;y++){o.isInterleavedBufferAttribute?p=c[y]*o.data.stride+o.offset:p=c[y]*h;for(let u=0;u<h;u++)f[_++]=l[p++]}return new Oe(f,h,d)}if(this.index===null)return console.warn("THREE.BufferGeometry.toNonIndexed(): BufferGeometry is already non-indexed."),this;let e=new i,n=this.index.array,s=this.attributes;for(let o in s){let c=s[o],l=t(c,n);e.setAttribute(o,l)}let r=this.morphAttributes;for(let o in r){let c=[],l=r[o];for(let h=0,d=l.length;h<d;h++){let f=l[h],p=t(f,n);c.push(p)}e.morphAttributes[o]=c}e.morphTargetsRelative=this.morphTargetsRelative;let a=this.groups;for(let o=0,c=a.length;o<c;o++){let l=a[o];e.addGroup(l.start,l.count,l.materialIndex)}return e}toJSON(){let t={metadata:{version:4.7,type:"BufferGeometry",generator:"BufferGeometry.toJSON"}};if(t.uuid=this.uuid,t.type=this.type,this.name!==""&&(t.name=this.name),Object.keys(this.userData).length>0&&(t.userData=this.userData),this.parameters!==void 0){let c=this.parameters;for(let l in c)c[l]!==void 0&&(t[l]=c[l]);return t}t.data={attributes:{}};let e=this.index;e!==null&&(t.data.index={type:e.array.constructor.name,array:Array.prototype.slice.call(e.array)});let n=this.attributes;for(let c in n){let l=n[c];t.data.attributes[c]=l.toJSON(t.data)}let s={},r=!1;for(let c in this.morphAttributes){let l=this.morphAttributes[c],h=[];for(let d=0,f=l.length;d<f;d++){let p=l[d];h.push(p.toJSON(t.data))}h.length>0&&(s[c]=h,r=!0)}r&&(t.data.morphAttributes=s,t.data.morphTargetsRelative=this.morphTargetsRelative);let a=this.groups;a.length>0&&(t.data.groups=JSON.parse(JSON.stringify(a)));let o=this.boundingSphere;return o!==null&&(t.data.boundingSphere=o.toJSON()),t}clone(){return new this.constructor().copy(this)}copy(t){this.index=null,this.attributes={},this.morphAttributes={},this.groups=[],this.boundingBox=null,this.boundingSphere=null;let e={};this.name=t.name;let n=t.index;n!==null&&this.setIndex(n.clone());let s=t.attributes;for(let l in s){let h=s[l];this.setAttribute(l,h.clone(e))}let r=t.morphAttributes;for(let l in r){let h=[],d=r[l];for(let f=0,p=d.length;f<p;f++)h.push(d[f].clone(e));this.morphAttributes[l]=h}this.morphTargetsRelative=t.morphTargetsRelative;let a=t.groups;for(let l=0,h=a.length;l<h;l++){let d=a[l];this.addGroup(d.start,d.count,d.materialIndex)}let o=t.boundingBox;o!==null&&(this.boundingBox=o.clone());let c=t.boundingSphere;return c!==null&&(this.boundingSphere=c.clone()),this.drawRange.start=t.drawRange.start,this.drawRange.count=t.drawRange.count,this.userData=t.userData,this}dispose(){this.dispatchEvent({type:"dispose"})}},ko=new se,Kn=new si,Ks=new ii,Vo=new U,js=new U,Qs=new U,tr=new U,ua=new U,er=new U,Ho=new U,nr=new U,Te=class extends _e{constructor(t=new Ze,e=new Bn){super(),this.isMesh=!0,this.type="Mesh",this.geometry=t,this.material=e,this.morphTargetDictionary=void 0,this.morphTargetInfluences=void 0,this.count=1,this.updateMorphTargets()}copy(t,e){return super.copy(t,e),t.morphTargetInfluences!==void 0&&(this.morphTargetInfluences=t.morphTargetInfluences.slice()),t.morphTargetDictionary!==void 0&&(this.morphTargetDictionary=Object.assign({},t.morphTargetDictionary)),this.material=Array.isArray(t.material)?t.material.slice():t.material,this.geometry=t.geometry,this}updateMorphTargets(){let e=this.geometry.morphAttributes,n=Object.keys(e);if(n.length>0){let s=e[n[0]];if(s!==void 0){this.morphTargetInfluences=[],this.morphTargetDictionary={};for(let r=0,a=s.length;r<a;r++){let o=s[r].name||String(r);this.morphTargetInfluences.push(0),this.morphTargetDictionary[o]=r}}}}getVertexPosition(t,e){let n=this.geometry,s=n.attributes.position,r=n.morphAttributes.position,a=n.morphTargetsRelative;e.fromBufferAttribute(s,t);let o=this.morphTargetInfluences;if(r&&o){er.set(0,0,0);for(let c=0,l=r.length;c<l;c++){let h=o[c],d=r[c];h!==0&&(ua.fromBufferAttribute(d,t),a?er.addScaledVector(ua,h):er.addScaledVector(ua.sub(e),h))}e.add(er)}return e}raycast(t,e){let n=this.geometry,s=this.material,r=this.matrixWorld;s!==void 0&&(n.boundingSphere===null&&n.computeBoundingSphere(),Ks.copy(n.boundingSphere),Ks.applyMatrix4(r),Kn.copy(t.ray).recast(t.near),!(Ks.containsPoint(Kn.origin)===!1&&(Kn.intersectSphere(Ks,Vo)===null||Kn.origin.distanceToSquared(Vo)>(t.far-t.near)**2))&&(ko.copy(r).invert(),Kn.copy(t.ray).applyMatrix4(ko),!(n.boundingBox!==null&&Kn.intersectsBox(n.boundingBox)===!1)&&this._computeIntersections(t,e,Kn)))}_computeIntersections(t,e,n){let s,r=this.geometry,a=this.material,o=r.index,c=r.attributes.position,l=r.attributes.uv,h=r.attributes.uv1,d=r.attributes.normal,f=r.groups,p=r.drawRange;if(o!==null)if(Array.isArray(a))for(let _=0,y=f.length;_<y;_++){let m=f[_],u=a[m.materialIndex],w=Math.max(m.start,p.start),T=Math.min(o.count,Math.min(m.start+m.count,p.start+p.count));for(let b=w,R=T;b<R;b+=3){let A=o.getX(b),P=o.getX(b+1),F=o.getX(b+2);s=ir(this,u,t,n,l,h,d,A,P,F),s&&(s.faceIndex=Math.floor(b/3),s.face.materialIndex=m.materialIndex,e.push(s))}}else{let _=Math.max(0,p.start),y=Math.min(o.count,p.start+p.count);for(let m=_,u=y;m<u;m+=3){let w=o.getX(m),T=o.getX(m+1),b=o.getX(m+2);s=ir(this,a,t,n,l,h,d,w,T,b),s&&(s.faceIndex=Math.floor(m/3),e.push(s))}}else if(c!==void 0)if(Array.isArray(a))for(let _=0,y=f.length;_<y;_++){let m=f[_],u=a[m.materialIndex],w=Math.max(m.start,p.start),T=Math.min(c.count,Math.min(m.start+m.count,p.start+p.count));for(let b=w,R=T;b<R;b+=3){let A=b,P=b+1,F=b+2;s=ir(this,u,t,n,l,h,d,A,P,F),s&&(s.faceIndex=Math.floor(b/3),s.face.materialIndex=m.materialIndex,e.push(s))}}else{let _=Math.max(0,p.start),y=Math.min(c.count,p.start+p.count);for(let m=_,u=y;m<u;m+=3){let w=m,T=m+1,b=m+2;s=ir(this,a,t,n,l,h,d,w,T,b),s&&(s.faceIndex=Math.floor(m/3),e.push(s))}}}};function dc(i,t,e,n,s,r,a,o){let c;if(t.side===we?c=n.intersectTriangle(a,r,s,!0,o):c=n.intersectTriangle(s,r,a,t.side===Mn,o),c===null)return null;nr.copy(o),nr.applyMatrix4(i.matrixWorld);let l=e.ray.origin.distanceTo(nr);return l<e.near||l>e.far?null:{distance:l,point:nr.clone(),object:i}}function ir(i,t,e,n,s,r,a,o,c,l){i.getVertexPosition(o,js),i.getVertexPosition(c,Qs),i.getVertexPosition(l,tr);let h=dc(i,t,e,n,js,Qs,tr,Ho);if(h){let d=new U;Nn.getBarycoord(Ho,js,Qs,tr,d),s&&(h.uv=Nn.getInterpolatedAttribute(s,o,c,l,d,new It)),r&&(h.uv1=Nn.getInterpolatedAttribute(r,o,c,l,d,new It)),a&&(h.normal=Nn.getInterpolatedAttribute(a,o,c,l,d,new U),h.normal.dot(n.direction)>0&&h.normal.multiplyScalar(-1));let f={a:o,b:c,c:l,normal:new U,materialIndex:0};Nn.getNormal(js,Qs,tr,f.normal),h.face=f,h.barycoord=d}return h}var Oi=class i extends Ze{constructor(t=1,e=1,n=1,s=1,r=1,a=1){super(),this.type="BoxGeometry",this.parameters={width:t,height:e,depth:n,widthSegments:s,heightSegments:r,depthSegments:a};let o=this;s=Math.floor(s),r=Math.floor(r),a=Math.floor(a);let c=[],l=[],h=[],d=[],f=0,p=0;_("z","y","x",-1,-1,n,e,t,a,r,0),_("z","y","x",1,-1,n,e,-t,a,r,1),_("x","z","y",1,1,t,n,e,s,a,2),_("x","z","y",1,-1,t,n,-e,s,a,3),_("x","y","z",1,-1,t,e,n,s,r,4),_("x","y","z",-1,-1,t,e,-n,s,r,5),this.setIndex(c),this.setAttribute("position",new Me(l,3)),this.setAttribute("normal",new Me(h,3)),this.setAttribute("uv",new Me(d,2));function _(y,m,u,w,T,b,R,A,P,F,M){let v=b/P,I=R/F,z=b/2,H=R/2,X=A/2,Z=P+1,W=F+1,et=0,k=0,rt=new U;for(let ct=0;ct<W;ct++){let St=ct*I-H;for(let zt=0;zt<Z;zt++){let Kt=zt*v-z;rt[y]=Kt*w,rt[m]=St*T,rt[u]=X,l.push(rt.x,rt.y,rt.z),rt[y]=0,rt[m]=0,rt[u]=A>0?1:-1,h.push(rt.x,rt.y,rt.z),d.push(zt/P),d.push(1-ct/F),et+=1}}for(let ct=0;ct<F;ct++)for(let St=0;St<P;St++){let zt=f+St+Z*ct,Kt=f+St+Z*(ct+1),ee=f+(St+1)+Z*(ct+1),Wt=f+(St+1)+Z*ct;c.push(zt,Kt,Wt),c.push(Kt,ee,Wt),k+=6}o.addGroup(p,k,M),p+=k,f+=et}}copy(t){return super.copy(t),this.parameters=Object.assign({},t.parameters),this}static fromJSON(t){return new i(t.width,t.height,t.depth,t.widthSegments,t.heightSegments,t.depthSegments)}};function hi(i){let t={};for(let e in i){t[e]={};for(let n in i[e]){let s=i[e][n];s&&(s.isColor||s.isMatrix3||s.isMatrix4||s.isVector2||s.isVector3||s.isVector4||s.isTexture||s.isQuaternion)?s.isRenderTargetTexture?(console.warn("UniformsUtils: Textures of render targets cannot be cloned via cloneUniforms() or mergeUniforms()."),t[e][n]=null):t[e][n]=s.clone():Array.isArray(s)?t[e][n]=s.slice():t[e][n]=s}}return t}function Se(i){let t={};for(let e=0;e<i.length;e++){let n=hi(i[e]);for(let s in n)t[s]=n[s]}return t}function fc(i){let t=[];for(let e=0;e<i.length;e++)t.push(i[e].clone());return t}function Ga(i){let t=i.getRenderTarget();return t===null?i.outputColorSpace:t.isXRRenderTarget===!0?t.texture.colorSpace:Ht.workingColorSpace}var V1={clone:hi,merge:Se},pc=`void main() {
	gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 );
}`,mc=`void main() {
	gl_FragColor = vec4( 1.0, 0.0, 0.0, 1.0 );
}`,nn=class extends Sn{constructor(t){super(),this.isShaderMaterial=!0,this.type="ShaderMaterial",this.defines={},this.uniforms={},this.uniformsGroups=[],this.vertexShader=pc,this.fragmentShader=mc,this.linewidth=1,this.wireframe=!1,this.wireframeLinewidth=1,this.fog=!1,this.lights=!1,this.clipping=!1,this.forceSinglePass=!0,this.extensions={clipCullDistance:!1,multiDraw:!1},this.defaultAttributeValues={color:[1,1,1],uv:[0,0],uv1:[0,0]},this.index0AttributeName=void 0,this.uniformsNeedUpdate=!1,this.glslVersion=null,t!==void 0&&this.setValues(t)}copy(t){return super.copy(t),this.fragmentShader=t.fragmentShader,this.vertexShader=t.vertexShader,this.uniforms=hi(t.uniforms),this.uniformsGroups=fc(t.uniformsGroups),this.defines=Object.assign({},t.defines),this.wireframe=t.wireframe,this.wireframeLinewidth=t.wireframeLinewidth,this.fog=t.fog,this.lights=t.lights,this.clipping=t.clipping,this.extensions=Object.assign({},t.extensions),this.glslVersion=t.glslVersion,this}toJSON(t){let e=super.toJSON(t);e.glslVersion=this.glslVersion,e.uniforms={};for(let s in this.uniforms){let a=this.uniforms[s].value;a&&a.isTexture?e.uniforms[s]={type:"t",value:a.toJSON(t).uuid}:a&&a.isColor?e.uniforms[s]={type:"c",value:a.getHex()}:a&&a.isVector2?e.uniforms[s]={type:"v2",value:a.toArray()}:a&&a.isVector3?e.uniforms[s]={type:"v3",value:a.toArray()}:a&&a.isVector4?e.uniforms[s]={type:"v4",value:a.toArray()}:a&&a.isMatrix3?e.uniforms[s]={type:"m3",value:a.toArray()}:a&&a.isMatrix4?e.uniforms[s]={type:"m4",value:a.toArray()}:e.uniforms[s]={value:a}}Object.keys(this.defines).length>0&&(e.defines=this.defines),e.vertexShader=this.vertexShader,e.fragmentShader=this.fragmentShader,e.lights=this.lights,e.clipping=this.clipping;let n={};for(let s in this.extensions)this.extensions[s]===!0&&(n[s]=!0);return Object.keys(n).length>0&&(e.extensions=n),e}},gs=class extends _e{constructor(){super(),this.isCamera=!0,this.type="Camera",this.matrixWorldInverse=new se,this.projectionMatrix=new se,this.projectionMatrixInverse=new se,this.coordinateSystem=Qe,this._reversedDepth=!1}get reversedDepth(){return this._reversedDepth}copy(t,e){return super.copy(t,e),this.matrixWorldInverse.copy(t.matrixWorldInverse),this.projectionMatrix.copy(t.projectionMatrix),this.projectionMatrixInverse.copy(t.projectionMatrixInverse),this.coordinateSystem=t.coordinateSystem,this}getWorldDirection(t){return super.getWorldDirection(t).negate()}updateMatrixWorld(t){super.updateMatrixWorld(t),this.matrixWorldInverse.copy(this.matrixWorld).invert()}updateWorldMatrix(t,e){super.updateWorldMatrix(t,e),this.matrixWorldInverse.copy(this.matrixWorld).invert()}clone(){return new this.constructor().copy(this)}},Un=new U,Go=new It,Wo=new It,Re=class extends gs{constructor(t=50,e=1,n=.1,s=2e3){super(),this.isPerspectiveCamera=!0,this.type="PerspectiveCamera",this.fov=t,this.zoom=1,this.near=n,this.far=s,this.focus=10,this.aspect=e,this.view=null,this.filmGauge=35,this.filmOffset=0,this.updateProjectionMatrix()}copy(t,e){return super.copy(t,e),this.fov=t.fov,this.zoom=t.zoom,this.near=t.near,this.far=t.far,this.focus=t.focus,this.aspect=t.aspect,this.view=t.view===null?null:Object.assign({},t.view),this.filmGauge=t.filmGauge,this.filmOffset=t.filmOffset,this}setFocalLength(t){let e=.5*this.getFilmHeight()/t;this.fov=Ui*2*Math.atan(e),this.updateProjectionMatrix()}getFocalLength(){let t=Math.tan(as*.5*this.fov);return .5*this.getFilmHeight()/t}getEffectiveFOV(){return Ui*2*Math.atan(Math.tan(as*.5*this.fov)/this.zoom)}getFilmWidth(){return this.filmGauge*Math.min(this.aspect,1)}getFilmHeight(){return this.filmGauge/Math.max(this.aspect,1)}getViewBounds(t,e,n){Un.set(-1,-1,.5).applyMatrix4(this.projectionMatrixInverse),e.set(Un.x,Un.y).multiplyScalar(-t/Un.z),Un.set(1,1,.5).applyMatrix4(this.projectionMatrixInverse),n.set(Un.x,Un.y).multiplyScalar(-t/Un.z)}getViewSize(t,e){return this.getViewBounds(t,Go,Wo),e.subVectors(Wo,Go)}setViewOffset(t,e,n,s,r,a){this.aspect=t/e,this.view===null&&(this.view={enabled:!0,fullWidth:1,fullHeight:1,offsetX:0,offsetY:0,width:1,height:1}),this.view.enabled=!0,this.view.fullWidth=t,this.view.fullHeight=e,this.view.offsetX=n,this.view.offsetY=s,this.view.width=r,this.view.height=a,this.updateProjectionMatrix()}clearViewOffset(){this.view!==null&&(this.view.enabled=!1),this.updateProjectionMatrix()}updateProjectionMatrix(){let t=this.near,e=t*Math.tan(as*.5*this.fov)/this.zoom,n=2*e,s=this.aspect*n,r=-.5*s,a=this.view;if(this.view!==null&&this.view.enabled){let c=a.fullWidth,l=a.fullHeight;r+=a.offsetX*s/c,e-=a.offsetY*n/l,s*=a.width/c,n*=a.height/l}let o=this.filmOffset;o!==0&&(r+=t*o/this.getFilmWidth()),this.projectionMatrix.makePerspective(r,r+s,e,e-n,t,this.far,this.coordinateSystem,this.reversedDepth),this.projectionMatrixInverse.copy(this.projectionMatrix).invert()}toJSON(t){let e=super.toJSON(t);return e.object.fov=this.fov,e.object.zoom=this.zoom,e.object.near=this.near,e.object.far=this.far,e.object.focus=this.focus,e.object.aspect=this.aspect,this.view!==null&&(e.object.view=Object.assign({},this.view)),e.object.filmGauge=this.filmGauge,e.object.filmOffset=this.filmOffset,e}},Ri=-90,Ii=1,_r=class extends _e{constructor(t,e,n){super(),this.type="CubeCamera",this.renderTarget=n,this.coordinateSystem=null,this.activeMipmapLevel=0;let s=new Re(Ri,Ii,t,e);s.layers=this.layers,this.add(s);let r=new Re(Ri,Ii,t,e);r.layers=this.layers,this.add(r);let a=new Re(Ri,Ii,t,e);a.layers=this.layers,this.add(a);let o=new Re(Ri,Ii,t,e);o.layers=this.layers,this.add(o);let c=new Re(Ri,Ii,t,e);c.layers=this.layers,this.add(c);let l=new Re(Ri,Ii,t,e);l.layers=this.layers,this.add(l)}updateCoordinateSystem(){let t=this.coordinateSystem,e=this.children.concat(),[n,s,r,a,o,c]=e;for(let l of e)this.remove(l);if(t===Qe)n.up.set(0,1,0),n.lookAt(1,0,0),s.up.set(0,1,0),s.lookAt(-1,0,0),r.up.set(0,0,-1),r.lookAt(0,1,0),a.up.set(0,0,1),a.lookAt(0,-1,0),o.up.set(0,1,0),o.lookAt(0,0,1),c.up.set(0,1,0),c.lookAt(0,0,-1);else if(t===hs)n.up.set(0,-1,0),n.lookAt(-1,0,0),s.up.set(0,-1,0),s.lookAt(1,0,0),r.up.set(0,0,1),r.lookAt(0,1,0),a.up.set(0,0,-1),a.lookAt(0,-1,0),o.up.set(0,-1,0),o.lookAt(0,0,1),c.up.set(0,-1,0),c.lookAt(0,0,-1);else throw new Error("THREE.CubeCamera.updateCoordinateSystem(): Invalid coordinate system: "+t);for(let l of e)this.add(l),l.updateMatrixWorld()}update(t,e){this.parent===null&&this.updateMatrixWorld();let{renderTarget:n,activeMipmapLevel:s}=this;this.coordinateSystem!==t.coordinateSystem&&(this.coordinateSystem=t.coordinateSystem,this.updateCoordinateSystem());let[r,a,o,c,l,h]=this.children,d=t.getRenderTarget(),f=t.getActiveCubeFace(),p=t.getActiveMipmapLevel(),_=t.xr.enabled;t.xr.enabled=!1;let y=n.texture.generateMipmaps;n.texture.generateMipmaps=!1,t.setRenderTarget(n,0,s),t.render(e,r),t.setRenderTarget(n,1,s),t.render(e,a),t.setRenderTarget(n,2,s),t.render(e,o),t.setRenderTarget(n,3,s),t.render(e,c),t.setRenderTarget(n,4,s),t.render(e,l),n.texture.generateMipmaps=y,t.setRenderTarget(n,5,s),t.render(e,h),t.setRenderTarget(d,f,p),t.xr.enabled=_,n.texture.needsPMREMUpdate=!0}},_s=class extends Ie{constructor(t=[],e=li,n,s,r,a,o,c,l,h){super(t,e,n,s,r,a,o,c,l,h),this.isCubeTexture=!0,this.flipY=!1}get images(){return this.image}set images(t){this.image=t}},xr=class extends on{constructor(t=1,e={}){super(t,t,e),this.isWebGLCubeRenderTarget=!0;let n={width:t,height:t,depth:1},s=[n,n,n,n,n,n];this.texture=new _s(s),this._setTextureOptions(e),this.texture.isRenderTargetTexture=!0}fromEquirectangularTexture(t,e){this.texture.type=e.type,this.texture.colorSpace=e.colorSpace,this.texture.generateMipmaps=e.generateMipmaps,this.texture.minFilter=e.minFilter,this.texture.magFilter=e.magFilter;let n={uniforms:{tEquirect:{value:null}},vertexShader:`

				varying vec3 vWorldDirection;

				vec3 transformDirection( in vec3 dir, in mat4 matrix ) {

					return normalize( ( matrix * vec4( dir, 0.0 ) ).xyz );

				}

				void main() {

					vWorldDirection = transformDirection( position, modelMatrix );

					#include <begin_vertex>
					#include <project_vertex>

				}
			`,fragmentShader:`

				uniform sampler2D tEquirect;

				varying vec3 vWorldDirection;

				#include <common>

				void main() {

					vec3 direction = normalize( vWorldDirection );

					vec2 sampleUV = equirectUv( direction );

					gl_FragColor = texture2D( tEquirect, sampleUV );

				}
			`},s=new Oi(5,5,5),r=new nn({name:"CubemapFromEquirect",uniforms:hi(n.uniforms),vertexShader:n.vertexShader,fragmentShader:n.fragmentShader,side:we,blending:bn});r.uniforms.tEquirect.value=e;let a=new Te(s,r),o=e.minFilter;return e.minFilter===Gn&&(e.minFilter=tn),new _r(1,10,this).update(t,a),e.minFilter=o,a.geometry.dispose(),a.material.dispose(),this}clear(t,e=!0,n=!0,s=!0){let r=t.getRenderTarget();for(let a=0;a<6;a++)t.setRenderTarget(this,a),t.clear(e,n,s);t.setRenderTarget(r)}},Xe=class extends _e{constructor(){super(),this.isGroup=!0,this.type="Group"}},gc={type:"move"},Bi=class{constructor(){this._targetRay=null,this._grip=null,this._hand=null}getHandSpace(){return this._hand===null&&(this._hand=new Xe,this._hand.matrixAutoUpdate=!1,this._hand.visible=!1,this._hand.joints={},this._hand.inputState={pinching:!1}),this._hand}getTargetRaySpace(){return this._targetRay===null&&(this._targetRay=new Xe,this._targetRay.matrixAutoUpdate=!1,this._targetRay.visible=!1,this._targetRay.hasLinearVelocity=!1,this._targetRay.linearVelocity=new U,this._targetRay.hasAngularVelocity=!1,this._targetRay.angularVelocity=new U),this._targetRay}getGripSpace(){return this._grip===null&&(this._grip=new Xe,this._grip.matrixAutoUpdate=!1,this._grip.visible=!1,this._grip.hasLinearVelocity=!1,this._grip.linearVelocity=new U,this._grip.hasAngularVelocity=!1,this._grip.angularVelocity=new U),this._grip}dispatchEvent(t){return this._targetRay!==null&&this._targetRay.dispatchEvent(t),this._grip!==null&&this._grip.dispatchEvent(t),this._hand!==null&&this._hand.dispatchEvent(t),this}connect(t){if(t&&t.hand){let e=this._hand;if(e)for(let n of t.hand.values())this._getHandJoint(e,n)}return this.dispatchEvent({type:"connected",data:t}),this}disconnect(t){return this.dispatchEvent({type:"disconnected",data:t}),this._targetRay!==null&&(this._targetRay.visible=!1),this._grip!==null&&(this._grip.visible=!1),this._hand!==null&&(this._hand.visible=!1),this}update(t,e,n){let s=null,r=null,a=null,o=this._targetRay,c=this._grip,l=this._hand;if(t&&e.session.visibilityState!=="visible-blurred"){if(l&&t.hand){a=!0;for(let y of t.hand.values()){let m=e.getJointPose(y,n),u=this._getHandJoint(l,y);m!==null&&(u.matrix.fromArray(m.transform.matrix),u.matrix.decompose(u.position,u.rotation,u.scale),u.matrixWorldNeedsUpdate=!0,u.jointRadius=m.radius),u.visible=m!==null}let h=l.joints["index-finger-tip"],d=l.joints["thumb-tip"],f=h.position.distanceTo(d.position),p=.02,_=.005;l.inputState.pinching&&f>p+_?(l.inputState.pinching=!1,this.dispatchEvent({type:"pinchend",handedness:t.handedness,target:this})):!l.inputState.pinching&&f<=p-_&&(l.inputState.pinching=!0,this.dispatchEvent({type:"pinchstart",handedness:t.handedness,target:this}))}else c!==null&&t.gripSpace&&(r=e.getPose(t.gripSpace,n),r!==null&&(c.matrix.fromArray(r.transform.matrix),c.matrix.decompose(c.position,c.rotation,c.scale),c.matrixWorldNeedsUpdate=!0,r.linearVelocity?(c.hasLinearVelocity=!0,c.linearVelocity.copy(r.linearVelocity)):c.hasLinearVelocity=!1,r.angularVelocity?(c.hasAngularVelocity=!0,c.angularVelocity.copy(r.angularVelocity)):c.hasAngularVelocity=!1));o!==null&&(s=e.getPose(t.targetRaySpace,n),s===null&&r!==null&&(s=r),s!==null&&(o.matrix.fromArray(s.transform.matrix),o.matrix.decompose(o.position,o.rotation,o.scale),o.matrixWorldNeedsUpdate=!0,s.linearVelocity?(o.hasLinearVelocity=!0,o.linearVelocity.copy(s.linearVelocity)):o.hasLinearVelocity=!1,s.angularVelocity?(o.hasAngularVelocity=!0,o.angularVelocity.copy(s.angularVelocity)):o.hasAngularVelocity=!1,this.dispatchEvent(gc)))}return o!==null&&(o.visible=s!==null),c!==null&&(c.visible=r!==null),l!==null&&(l.visible=a!==null),this}_getHandJoint(t,e){if(t.joints[e.jointName]===void 0){let n=new Xe;n.matrixAutoUpdate=!1,n.visible=!1,t.joints[e.jointName]=n,t.add(n)}return t.joints[e.jointName]}};var xs=class i{constructor(t,e=1,n=1e3){this.isFog=!0,this.name="",this.color=new Ot(t),this.near=e,this.far=n}clone(){return new i(this.color,this.near,this.far)}toJSON(){return{type:"Fog",name:this.name,color:this.color.getHex(),near:this.near,far:this.far}}},ys=class extends _e{constructor(){super(),this.isScene=!0,this.type="Scene",this.background=null,this.environment=null,this.fog=null,this.backgroundBlurriness=0,this.backgroundIntensity=1,this.backgroundRotation=new en,this.environmentIntensity=1,this.environmentRotation=new en,this.overrideMaterial=null,typeof __THREE_DEVTOOLS__<"u"&&__THREE_DEVTOOLS__.dispatchEvent(new CustomEvent("observe",{detail:this}))}copy(t,e){return super.copy(t,e),t.background!==null&&(this.background=t.background.clone()),t.environment!==null&&(this.environment=t.environment.clone()),t.fog!==null&&(this.fog=t.fog.clone()),this.backgroundBlurriness=t.backgroundBlurriness,this.backgroundIntensity=t.backgroundIntensity,this.backgroundRotation.copy(t.backgroundRotation),this.environmentIntensity=t.environmentIntensity,this.environmentRotation.copy(t.environmentRotation),t.overrideMaterial!==null&&(this.overrideMaterial=t.overrideMaterial.clone()),this.matrixAutoUpdate=t.matrixAutoUpdate,this}toJSON(t){let e=super.toJSON(t);return this.fog!==null&&(e.object.fog=this.fog.toJSON()),this.backgroundBlurriness>0&&(e.object.backgroundBlurriness=this.backgroundBlurriness),this.backgroundIntensity!==1&&(e.object.backgroundIntensity=this.backgroundIntensity),e.object.backgroundRotation=this.backgroundRotation.toArray(),this.environmentIntensity!==1&&(e.object.environmentIntensity=this.environmentIntensity),e.object.environmentRotation=this.environmentRotation.toArray(),e}};var da=new U,_c=new U,xc=new Lt,We=class{constructor(t=new U(1,0,0),e=0){this.isPlane=!0,this.normal=t,this.constant=e}set(t,e){return this.normal.copy(t),this.constant=e,this}setComponents(t,e,n,s){return this.normal.set(t,e,n),this.constant=s,this}setFromNormalAndCoplanarPoint(t,e){return this.normal.copy(t),this.constant=-e.dot(this.normal),this}setFromCoplanarPoints(t,e,n){let s=da.subVectors(n,e).cross(_c.subVectors(t,e)).normalize();return this.setFromNormalAndCoplanarPoint(s,t),this}copy(t){return this.normal.copy(t.normal),this.constant=t.constant,this}normalize(){let t=1/this.normal.length();return this.normal.multiplyScalar(t),this.constant*=t,this}negate(){return this.constant*=-1,this.normal.negate(),this}distanceToPoint(t){return this.normal.dot(t)+this.constant}distanceToSphere(t){return this.distanceToPoint(t.center)-t.radius}projectPoint(t,e){return e.copy(t).addScaledVector(this.normal,-this.distanceToPoint(t))}intersectLine(t,e){let n=t.delta(da),s=this.normal.dot(n);if(s===0)return this.distanceToPoint(t.start)===0?e.copy(t.start):null;let r=-(t.start.dot(this.normal)+this.constant)/s;return r<0||r>1?null:e.copy(t.start).addScaledVector(n,r)}intersectsLine(t){let e=this.distanceToPoint(t.start),n=this.distanceToPoint(t.end);return e<0&&n>0||n<0&&e>0}intersectsBox(t){return t.intersectsPlane(this)}intersectsSphere(t){return t.intersectsPlane(this)}coplanarPoint(t){return t.copy(this.normal).multiplyScalar(-this.constant)}applyMatrix4(t,e){let n=e||xc.getNormalMatrix(t),s=this.coplanarPoint(da).applyMatrix4(t),r=this.normal.applyMatrix3(n).normalize();return this.constant=-s.dot(r),this}translate(t){return this.constant-=t.dot(this.normal),this}equals(t){return t.normal.equals(this.normal)&&t.constant===this.constant}clone(){return new this.constructor().copy(this)}},jn=new ii,yc=new It(.5,.5),sr=new U,zi=class{constructor(t=new We,e=new We,n=new We,s=new We,r=new We,a=new We){this.planes=[t,e,n,s,r,a]}set(t,e,n,s,r,a){let o=this.planes;return o[0].copy(t),o[1].copy(e),o[2].copy(n),o[3].copy(s),o[4].copy(r),o[5].copy(a),this}copy(t){let e=this.planes;for(let n=0;n<6;n++)e[n].copy(t.planes[n]);return this}setFromProjectionMatrix(t,e=Qe,n=!1){let s=this.planes,r=t.elements,a=r[0],o=r[1],c=r[2],l=r[3],h=r[4],d=r[5],f=r[6],p=r[7],_=r[8],y=r[9],m=r[10],u=r[11],w=r[12],T=r[13],b=r[14],R=r[15];if(s[0].setComponents(l-a,p-h,u-_,R-w).normalize(),s[1].setComponents(l+a,p+h,u+_,R+w).normalize(),s[2].setComponents(l+o,p+d,u+y,R+T).normalize(),s[3].setComponents(l-o,p-d,u-y,R-T).normalize(),n)s[4].setComponents(c,f,m,b).normalize(),s[5].setComponents(l-c,p-f,u-m,R-b).normalize();else if(s[4].setComponents(l-c,p-f,u-m,R-b).normalize(),e===Qe)s[5].setComponents(l+c,p+f,u+m,R+b).normalize();else if(e===hs)s[5].setComponents(c,f,m,b).normalize();else throw new Error("THREE.Frustum.setFromProjectionMatrix(): Invalid coordinate system: "+e);return this}intersectsObject(t){if(t.boundingSphere!==void 0)t.boundingSphere===null&&t.computeBoundingSphere(),jn.copy(t.boundingSphere).applyMatrix4(t.matrixWorld);else{let e=t.geometry;e.boundingSphere===null&&e.computeBoundingSphere(),jn.copy(e.boundingSphere).applyMatrix4(t.matrixWorld)}return this.intersectsSphere(jn)}intersectsSprite(t){jn.center.set(0,0,0);let e=yc.distanceTo(t.center);return jn.radius=.7071067811865476+e,jn.applyMatrix4(t.matrixWorld),this.intersectsSphere(jn)}intersectsSphere(t){let e=this.planes,n=t.center,s=-t.radius;for(let r=0;r<6;r++)if(e[r].distanceToPoint(n)<s)return!1;return!0}intersectsBox(t){let e=this.planes;for(let n=0;n<6;n++){let s=e[n];if(sr.x=s.normal.x>0?t.max.x:t.min.x,sr.y=s.normal.y>0?t.max.y:t.min.y,sr.z=s.normal.z>0?t.max.z:t.min.z,s.distanceToPoint(sr)<0)return!1}return!0}containsPoint(t){let e=this.planes;for(let n=0;n<6;n++)if(e[n].distanceToPoint(t)<0)return!1;return!0}clone(){return new this.constructor().copy(this)}};var vs=class extends Sn{constructor(t){super(),this.isLineBasicMaterial=!0,this.type="LineBasicMaterial",this.color=new Ot(16777215),this.map=null,this.linewidth=1,this.linecap="round",this.linejoin="round",this.fog=!0,this.setValues(t)}copy(t){return super.copy(t),this.color.copy(t.color),this.map=t.map,this.linewidth=t.linewidth,this.linecap=t.linecap,this.linejoin=t.linejoin,this.fog=t.fog,this}},yr=new U,vr=new U,Xo=new se,rs=new si,rr=new ii,fa=new U,qo=new U,Mr=class extends _e{constructor(t=new Ze,e=new vs){super(),this.isLine=!0,this.type="Line",this.geometry=t,this.material=e,this.morphTargetDictionary=void 0,this.morphTargetInfluences=void 0,this.updateMorphTargets()}copy(t,e){return super.copy(t,e),this.material=Array.isArray(t.material)?t.material.slice():t.material,this.geometry=t.geometry,this}computeLineDistances(){let t=this.geometry;if(t.index===null){let e=t.attributes.position,n=[0];for(let s=1,r=e.count;s<r;s++)yr.fromBufferAttribute(e,s-1),vr.fromBufferAttribute(e,s),n[s]=n[s-1],n[s]+=yr.distanceTo(vr);t.setAttribute("lineDistance",new Me(n,1))}else console.warn("THREE.Line.computeLineDistances(): Computation only possible with non-indexed BufferGeometry.");return this}raycast(t,e){let n=this.geometry,s=this.matrixWorld,r=t.params.Line.threshold,a=n.drawRange;if(n.boundingSphere===null&&n.computeBoundingSphere(),rr.copy(n.boundingSphere),rr.applyMatrix4(s),rr.radius+=r,t.ray.intersectsSphere(rr)===!1)return;Xo.copy(s).invert(),rs.copy(t.ray).applyMatrix4(Xo);let o=r/((this.scale.x+this.scale.y+this.scale.z)/3),c=o*o,l=this.isLineSegments?2:1,h=n.index,f=n.attributes.position;if(h!==null){let p=Math.max(0,a.start),_=Math.min(h.count,a.start+a.count);for(let y=p,m=_-1;y<m;y+=l){let u=h.getX(y),w=h.getX(y+1),T=ar(this,t,rs,c,u,w,y);T&&e.push(T)}if(this.isLineLoop){let y=h.getX(_-1),m=h.getX(p),u=ar(this,t,rs,c,y,m,_-1);u&&e.push(u)}}else{let p=Math.max(0,a.start),_=Math.min(f.count,a.start+a.count);for(let y=p,m=_-1;y<m;y+=l){let u=ar(this,t,rs,c,y,y+1,y);u&&e.push(u)}if(this.isLineLoop){let y=ar(this,t,rs,c,_-1,p,_-1);y&&e.push(y)}}}updateMorphTargets(){let e=this.geometry.morphAttributes,n=Object.keys(e);if(n.length>0){let s=e[n[0]];if(s!==void 0){this.morphTargetInfluences=[],this.morphTargetDictionary={};for(let r=0,a=s.length;r<a;r++){let o=s[r].name||String(r);this.morphTargetInfluences.push(0),this.morphTargetDictionary[o]=r}}}}};function ar(i,t,e,n,s,r,a){let o=i.geometry.attributes.position;if(yr.fromBufferAttribute(o,s),vr.fromBufferAttribute(o,r),e.distanceSqToSegment(yr,vr,fa,qo)>n)return;fa.applyMatrix4(i.matrixWorld);let l=t.ray.origin.distanceTo(fa);if(!(l<t.near||l>t.far))return{distance:l,point:qo.clone().applyMatrix4(i.matrixWorld),index:a,face:null,faceIndex:null,barycoord:null,object:i}}var Yo=new U,Zo=new U,Sr=class extends Mr{constructor(t,e){super(t,e),this.isLineSegments=!0,this.type="LineSegments"}computeLineDistances(){let t=this.geometry;if(t.index===null){let e=t.attributes.position,n=[];for(let s=0,r=e.count;s<r;s+=2)Yo.fromBufferAttribute(e,s),Zo.fromBufferAttribute(e,s+1),n[s]=s===0?0:n[s-1],n[s+1]=n[s]+Yo.distanceTo(Zo);t.setAttribute("lineDistance",new Me(n,1))}else console.warn("THREE.LineSegments.computeLineDistances(): Computation only possible with non-indexed BufferGeometry.");return this}};var Ms=class extends Ie{constructor(t,e,n,s,r,a,o,c,l){super(t,e,n,s,r,a,o,c,l),this.isCanvasTexture=!0,this.needsUpdate=!0}},Ss=class extends Ie{constructor(t,e,n=Wn,s,r,a,o=qe,c=qe,l,h=Li,d=1){if(h!==Li&&h!==Wi)throw new Error("DepthTexture format must be either THREE.DepthFormat or THREE.DepthStencilFormat");let f={width:t,height:e,depth:d};super(f,s,r,a,o,c,h,n,l),this.isDepthTexture=!0,this.flipY=!1,this.generateMipmaps=!1,this.compareFunction=null}copy(t){return super.copy(t),this.source=new Fi(Object.assign({},t.image)),this.compareFunction=t.compareFunction,this}toJSON(t){let e=super.toJSON(t);return this.compareFunction!==null&&(e.compareFunction=this.compareFunction),e}},bs=class extends Ie{constructor(t=null){super(),this.sourceTexture=t,this.isExternalTexture=!0}copy(t){return super.copy(t),this.sourceTexture=t.sourceTexture,this}};var ri=class i extends Ze{constructor(t=1,e=1,n=1,s=1){super(),this.type="PlaneGeometry",this.parameters={width:t,height:e,widthSegments:n,heightSegments:s};let r=t/2,a=e/2,o=Math.floor(n),c=Math.floor(s),l=o+1,h=c+1,d=t/o,f=e/c,p=[],_=[],y=[],m=[];for(let u=0;u<h;u++){let w=u*f-a;for(let T=0;T<l;T++){let b=T*d-r;_.push(b,-w,0),y.push(0,0,1),m.push(T/o),m.push(1-u/c)}}for(let u=0;u<c;u++)for(let w=0;w<o;w++){let T=w+l*u,b=w+l*(u+1),R=w+1+l*(u+1),A=w+1+l*u;p.push(T,b,A),p.push(b,R,A)}this.setIndex(p),this.setAttribute("position",new Me(_,3)),this.setAttribute("normal",new Me(y,3)),this.setAttribute("uv",new Me(m,2))}copy(t){return super.copy(t),this.parameters=Object.assign({},t.parameters),this}static fromJSON(t){return new i(t.width,t.height,t.widthSegments,t.heightSegments)}};var Es=class extends Sn{constructor(t){super(),this.isMeshStandardMaterial=!0,this.type="MeshStandardMaterial",this.defines={STANDARD:""},this.color=new Ot(16777215),this.roughness=1,this.metalness=0,this.map=null,this.lightMap=null,this.lightMapIntensity=1,this.aoMap=null,this.aoMapIntensity=1,this.emissive=new Ot(0),this.emissiveIntensity=1,this.emissiveMap=null,this.bumpMap=null,this.bumpScale=1,this.normalMap=null,this.normalMapType=Ba,this.normalScale=new It(1,1),this.displacementMap=null,this.displacementScale=1,this.displacementBias=0,this.roughnessMap=null,this.metalnessMap=null,this.alphaMap=null,this.envMap=null,this.envMapRotation=new en,this.envMapIntensity=1,this.wireframe=!1,this.wireframeLinewidth=1,this.wireframeLinecap="round",this.wireframeLinejoin="round",this.flatShading=!1,this.fog=!0,this.setValues(t)}copy(t){return super.copy(t),this.defines={STANDARD:""},this.color.copy(t.color),this.roughness=t.roughness,this.metalness=t.metalness,this.map=t.map,this.lightMap=t.lightMap,this.lightMapIntensity=t.lightMapIntensity,this.aoMap=t.aoMap,this.aoMapIntensity=t.aoMapIntensity,this.emissive.copy(t.emissive),this.emissiveMap=t.emissiveMap,this.emissiveIntensity=t.emissiveIntensity,this.bumpMap=t.bumpMap,this.bumpScale=t.bumpScale,this.normalMap=t.normalMap,this.normalMapType=t.normalMapType,this.normalScale.copy(t.normalScale),this.displacementMap=t.displacementMap,this.displacementScale=t.displacementScale,this.displacementBias=t.displacementBias,this.roughnessMap=t.roughnessMap,this.metalnessMap=t.metalnessMap,this.alphaMap=t.alphaMap,this.envMap=t.envMap,this.envMapRotation.copy(t.envMapRotation),this.envMapIntensity=t.envMapIntensity,this.wireframe=t.wireframe,this.wireframeLinewidth=t.wireframeLinewidth,this.wireframeLinecap=t.wireframeLinecap,this.wireframeLinejoin=t.wireframeLinejoin,this.flatShading=t.flatShading,this.fog=t.fog,this}};var br=class extends Sn{constructor(t){super(),this.isMeshDepthMaterial=!0,this.type="MeshDepthMaterial",this.depthPacking=C1,this.map=null,this.alphaMap=null,this.displacementMap=null,this.displacementScale=1,this.displacementBias=0,this.wireframe=!1,this.wireframeLinewidth=1,this.setValues(t)}copy(t){return super.copy(t),this.depthPacking=t.depthPacking,this.map=t.map,this.alphaMap=t.alphaMap,this.displacementMap=t.displacementMap,this.displacementScale=t.displacementScale,this.displacementBias=t.displacementBias,this.wireframe=t.wireframe,this.wireframeLinewidth=t.wireframeLinewidth,this}},Er=class extends Sn{constructor(t){super(),this.isMeshDistanceMaterial=!0,this.type="MeshDistanceMaterial",this.map=null,this.alphaMap=null,this.displacementMap=null,this.displacementScale=1,this.displacementBias=0,this.setValues(t)}copy(t){return super.copy(t),this.map=t.map,this.alphaMap=t.alphaMap,this.displacementMap=t.displacementMap,this.displacementScale=t.displacementScale,this.displacementBias=t.displacementBias,this}};function or(i,t){return!i||i.constructor===t?i:typeof t.BYTES_PER_ELEMENT=="number"?new t(i):Array.prototype.slice.call(i)}function vc(i){return ArrayBuffer.isView(i)&&!(i instanceof DataView)}var ai=class{constructor(t,e,n,s){this.parameterPositions=t,this._cachedIndex=0,this.resultBuffer=s!==void 0?s:new e.constructor(n),this.sampleValues=e,this.valueSize=n,this.settings=null,this.DefaultSettings_={}}evaluate(t){let e=this.parameterPositions,n=this._cachedIndex,s=e[n],r=e[n-1];n:{t:{let a;e:{i:if(!(t<s)){for(let o=n+2;;){if(s===void 0){if(t<r)break i;return n=e.length,this._cachedIndex=n,this.copySampleValue_(n-1)}if(n===o)break;if(r=s,s=e[++n],t<s)break t}a=e.length;break e}if(!(t>=r)){let o=e[1];t<o&&(n=2,r=o);for(let c=n-2;;){if(r===void 0)return this._cachedIndex=0,this.copySampleValue_(0);if(n===c)break;if(s=r,r=e[--n-1],t>=r)break t}a=n,n=0;break e}break n}for(;n<a;){let o=n+a>>>1;t<e[o]?a=o:n=o+1}if(s=e[n],r=e[n-1],r===void 0)return this._cachedIndex=0,this.copySampleValue_(0);if(s===void 0)return n=e.length,this._cachedIndex=n,this.copySampleValue_(n-1)}this._cachedIndex=n,this.intervalChanged_(n,r,s)}return this.interpolate_(n,r,t,s)}getSettings_(){return this.settings||this.DefaultSettings_}copySampleValue_(t){let e=this.resultBuffer,n=this.sampleValues,s=this.valueSize,r=t*s;for(let a=0;a!==s;++a)e[a]=n[r+a];return e}interpolate_(){throw new Error("call to abstract method")}intervalChanged_(){}},Tr=class extends ai{constructor(t,e,n,s){super(t,e,n,s),this._weightPrev=-0,this._offsetPrev=-0,this._weightNext=-0,this._offsetNext=-0,this.DefaultSettings_={endingStart:ma,endingEnd:ma}}intervalChanged_(t,e,n){let s=this.parameterPositions,r=t-2,a=t+1,o=s[r],c=s[a];if(o===void 0)switch(this.getSettings_().endingStart){case ga:r=t,o=2*e-n;break;case _a:r=s.length-2,o=e+s[r]-s[r+1];break;default:r=t,o=n}if(c===void 0)switch(this.getSettings_().endingEnd){case ga:a=t,c=2*n-e;break;case _a:a=1,c=n+s[1]-s[0];break;default:a=t-1,c=e}let l=(n-e)*.5,h=this.valueSize;this._weightPrev=l/(e-o),this._weightNext=l/(c-n),this._offsetPrev=r*h,this._offsetNext=a*h}interpolate_(t,e,n,s){let r=this.resultBuffer,a=this.sampleValues,o=this.valueSize,c=t*o,l=c-o,h=this._offsetPrev,d=this._offsetNext,f=this._weightPrev,p=this._weightNext,_=(n-e)/(s-e),y=_*_,m=y*_,u=-f*m+2*f*y-f*_,w=(1+f)*m+(-1.5-2*f)*y+(-.5+f)*_+1,T=(-1-p)*m+(1.5+p)*y+.5*_,b=p*m-p*y;for(let R=0;R!==o;++R)r[R]=u*a[h+R]+w*a[l+R]+T*a[c+R]+b*a[d+R];return r}},wr=class extends ai{constructor(t,e,n,s){super(t,e,n,s)}interpolate_(t,e,n,s){let r=this.resultBuffer,a=this.sampleValues,o=this.valueSize,c=t*o,l=c-o,h=(n-e)/(s-e),d=1-h;for(let f=0;f!==o;++f)r[f]=a[l+f]*d+a[c+f]*h;return r}},Ar=class extends ai{constructor(t,e,n,s){super(t,e,n,s)}interpolate_(t){return this.copySampleValue_(t-1)}},Be=class{constructor(t,e,n,s){if(t===void 0)throw new Error("THREE.KeyframeTrack: track name is undefined");if(e===void 0||e.length===0)throw new Error("THREE.KeyframeTrack: no keyframes in track named "+t);this.name=t,this.times=or(e,this.TimeBufferType),this.values=or(n,this.ValueBufferType),this.setInterpolation(s||this.DefaultInterpolation)}static toJSON(t){let e=t.constructor,n;if(e.toJSON!==this.toJSON)n=e.toJSON(t);else{n={name:t.name,times:or(t.times,Array),values:or(t.values,Array)};let s=t.getInterpolation();s!==t.DefaultInterpolation&&(n.interpolation=s)}return n.type=t.ValueTypeName,n}InterpolantFactoryMethodDiscrete(t){return new Ar(this.times,this.values,this.getValueSize(),t)}InterpolantFactoryMethodLinear(t){return new wr(this.times,this.values,this.getValueSize(),t)}InterpolantFactoryMethodSmooth(t){return new Tr(this.times,this.values,this.getValueSize(),t)}setInterpolation(t){let e;switch(t){case ls:e=this.InterpolantFactoryMethodDiscrete;break;case fr:e=this.InterpolantFactoryMethodLinear;break;case lr:e=this.InterpolantFactoryMethodSmooth;break}if(e===void 0){let n="unsupported interpolation for "+this.ValueTypeName+" keyframe track named "+this.name;if(this.createInterpolant===void 0)if(t!==this.DefaultInterpolation)this.setInterpolation(this.DefaultInterpolation);else throw new Error(n);return console.warn("THREE.KeyframeTrack:",n),this}return this.createInterpolant=e,this}getInterpolation(){switch(this.createInterpolant){case this.InterpolantFactoryMethodDiscrete:return ls;case this.InterpolantFactoryMethodLinear:return fr;case this.InterpolantFactoryMethodSmooth:return lr}}getValueSize(){return this.values.length/this.times.length}shift(t){if(t!==0){let e=this.times;for(let n=0,s=e.length;n!==s;++n)e[n]+=t}return this}scale(t){if(t!==1){let e=this.times;for(let n=0,s=e.length;n!==s;++n)e[n]*=t}return this}trim(t,e){let n=this.times,s=n.length,r=0,a=s-1;for(;r!==s&&n[r]<t;)++r;for(;a!==-1&&n[a]>e;)--a;if(++a,r!==0||a!==s){r>=a&&(a=Math.max(a,1),r=a-1);let o=this.getValueSize();this.times=n.slice(r,a),this.values=this.values.slice(r*o,a*o)}return this}validate(){let t=!0,e=this.getValueSize();e-Math.floor(e)!==0&&(console.error("THREE.KeyframeTrack: Invalid value size in track.",this),t=!1);let n=this.times,s=this.values,r=n.length;r===0&&(console.error("THREE.KeyframeTrack: Track is empty.",this),t=!1);let a=null;for(let o=0;o!==r;o++){let c=n[o];if(typeof c=="number"&&isNaN(c)){console.error("THREE.KeyframeTrack: Time is not a valid number.",this,o,c),t=!1;break}if(a!==null&&a>c){console.error("THREE.KeyframeTrack: Out of order keys.",this,o,c,a),t=!1;break}a=c}if(s!==void 0&&vc(s))for(let o=0,c=s.length;o!==c;++o){let l=s[o];if(isNaN(l)){console.error("THREE.KeyframeTrack: Value is not a valid number.",this,o,l),t=!1;break}}return t}optimize(){let t=this.times.slice(),e=this.values.slice(),n=this.getValueSize(),s=this.getInterpolation()===lr,r=t.length-1,a=1;for(let o=1;o<r;++o){let c=!1,l=t[o],h=t[o+1];if(l!==h&&(o!==1||l!==t[0]))if(s)c=!0;else{let d=o*n,f=d-n,p=d+n;for(let _=0;_!==n;++_){let y=e[d+_];if(y!==e[f+_]||y!==e[p+_]){c=!0;break}}}if(c){if(o!==a){t[a]=t[o];let d=o*n,f=a*n;for(let p=0;p!==n;++p)e[f+p]=e[d+p]}++a}}if(r>0){t[a]=t[r];for(let o=r*n,c=a*n,l=0;l!==n;++l)e[c+l]=e[o+l];++a}return a!==t.length?(this.times=t.slice(0,a),this.values=e.slice(0,a*n)):(this.times=t,this.values=e),this}clone(){let t=this.times.slice(),e=this.values.slice(),n=this.constructor,s=new n(this.name,t,e);return s.createInterpolant=this.createInterpolant,s}};Be.prototype.ValueTypeName="";Be.prototype.TimeBufferType=Float32Array;Be.prototype.ValueBufferType=Float32Array;Be.prototype.DefaultInterpolation=fr;var zn=class extends Be{constructor(t,e,n){super(t,e,n)}};zn.prototype.ValueTypeName="bool";zn.prototype.ValueBufferType=Array;zn.prototype.DefaultInterpolation=ls;zn.prototype.InterpolantFactoryMethodLinear=void 0;zn.prototype.InterpolantFactoryMethodSmooth=void 0;var Cr=class extends Be{constructor(t,e,n,s){super(t,e,n,s)}};Cr.prototype.ValueTypeName="color";var Rr=class extends Be{constructor(t,e,n,s){super(t,e,n,s)}};Rr.prototype.ValueTypeName="number";var Ir=class extends ai{constructor(t,e,n,s){super(t,e,n,s)}interpolate_(t,e,n,s){let r=this.resultBuffer,a=this.sampleValues,o=this.valueSize,c=(n-e)/(s-e),l=t*o;for(let h=l+o;l!==h;l+=4)Ye.slerpFlat(r,0,a,l-o,a,l,c);return r}},Ts=class extends Be{constructor(t,e,n,s){super(t,e,n,s)}InterpolantFactoryMethodLinear(t){return new Ir(this.times,this.values,this.getValueSize(),t)}};Ts.prototype.ValueTypeName="quaternion";Ts.prototype.InterpolantFactoryMethodSmooth=void 0;var kn=class extends Be{constructor(t,e,n){super(t,e,n)}};kn.prototype.ValueTypeName="string";kn.prototype.ValueBufferType=Array;kn.prototype.DefaultInterpolation=ls;kn.prototype.InterpolantFactoryMethodLinear=void 0;kn.prototype.InterpolantFactoryMethodSmooth=void 0;var Pr=class extends Be{constructor(t,e,n,s){super(t,e,n,s)}};Pr.prototype.ValueTypeName="vector";var Dr=class{constructor(t,e,n){let s=this,r=!1,a=0,o=0,c,l=[];this.onStart=void 0,this.onLoad=t,this.onProgress=e,this.onError=n,this.abortController=new AbortController,this.itemStart=function(h){o++,r===!1&&s.onStart!==void 0&&s.onStart(h,a,o),r=!0},this.itemEnd=function(h){a++,s.onProgress!==void 0&&s.onProgress(h,a,o),a===o&&(r=!1,s.onLoad!==void 0&&s.onLoad())},this.itemError=function(h){s.onError!==void 0&&s.onError(h)},this.resolveURL=function(h){return c?c(h):h},this.setURLModifier=function(h){return c=h,this},this.addHandler=function(h,d){return l.push(h,d),this},this.removeHandler=function(h){let d=l.indexOf(h);return d!==-1&&l.splice(d,2),this},this.getHandler=function(h){for(let d=0,f=l.length;d<f;d+=2){let p=l[d],_=l[d+1];if(p.global&&(p.lastIndex=0),p.test(h))return _}return null},this.abort=function(){return this.abortController.abort(),this.abortController=new AbortController,this}}},H1=new Dr,Lr=class{constructor(t){this.manager=t!==void 0?t:H1,this.crossOrigin="anonymous",this.withCredentials=!1,this.path="",this.resourcePath="",this.requestHeader={}}load(){}loadAsync(t,e){let n=this;return new Promise(function(s,r){n.load(t,s,e,r)})}parse(){}setCrossOrigin(t){return this.crossOrigin=t,this}setWithCredentials(t){return this.withCredentials=t,this}setPath(t){return this.path=t,this}setResourcePath(t){return this.resourcePath=t,this}setRequestHeader(t){return this.requestHeader=t,this}abort(){return this}};Lr.DEFAULT_MATERIAL_NAME="__DEFAULT";var ws=class extends _e{constructor(t,e=1){super(),this.isLight=!0,this.type="Light",this.color=new Ot(t),this.intensity=e}dispose(){}copy(t,e){return super.copy(t,e),this.color.copy(t.color),this.intensity=t.intensity,this}toJSON(t){let e=super.toJSON(t);return e.object.color=this.color.getHex(),e.object.intensity=this.intensity,this.groundColor!==void 0&&(e.object.groundColor=this.groundColor.getHex()),this.distance!==void 0&&(e.object.distance=this.distance),this.angle!==void 0&&(e.object.angle=this.angle),this.decay!==void 0&&(e.object.decay=this.decay),this.penumbra!==void 0&&(e.object.penumbra=this.penumbra),this.shadow!==void 0&&(e.object.shadow=this.shadow.toJSON()),this.target!==void 0&&(e.object.target=this.target.uuid),e}},As=class extends ws{constructor(t,e,n){super(t,n),this.isHemisphereLight=!0,this.type="HemisphereLight",this.position.copy(_e.DEFAULT_UP),this.updateMatrix(),this.groundColor=new Ot(e)}copy(t,e){return super.copy(t,e),this.groundColor.copy(t.groundColor),this}},pa=new se,Jo=new U,$o=new U,va=class{constructor(t){this.camera=t,this.intensity=1,this.bias=0,this.normalBias=0,this.radius=1,this.blurSamples=8,this.mapSize=new It(512,512),this.mapType=sn,this.map=null,this.mapPass=null,this.matrix=new se,this.autoUpdate=!0,this.needsUpdate=!1,this._frustum=new zi,this._frameExtents=new It(1,1),this._viewportCount=1,this._viewports=[new oe(0,0,1,1)]}getViewportCount(){return this._viewportCount}getFrustum(){return this._frustum}updateMatrices(t){let e=this.camera,n=this.matrix;Jo.setFromMatrixPosition(t.matrixWorld),e.position.copy(Jo),$o.setFromMatrixPosition(t.target.matrixWorld),e.lookAt($o),e.updateMatrixWorld(),pa.multiplyMatrices(e.projectionMatrix,e.matrixWorldInverse),this._frustum.setFromProjectionMatrix(pa,e.coordinateSystem,e.reversedDepth),e.reversedDepth?n.set(.5,0,0,.5,0,.5,0,.5,0,0,1,0,0,0,0,1):n.set(.5,0,0,.5,0,.5,0,.5,0,0,.5,.5,0,0,0,1),n.multiply(pa)}getViewport(t){return this._viewports[t]}getFrameExtents(){return this._frameExtents}dispose(){this.map&&this.map.dispose(),this.mapPass&&this.mapPass.dispose()}copy(t){return this.camera=t.camera.clone(),this.intensity=t.intensity,this.bias=t.bias,this.radius=t.radius,this.autoUpdate=t.autoUpdate,this.needsUpdate=t.needsUpdate,this.normalBias=t.normalBias,this.blurSamples=t.blurSamples,this.mapSize.copy(t.mapSize),this}clone(){return new this.constructor().copy(this)}toJSON(){let t={};return this.intensity!==1&&(t.intensity=this.intensity),this.bias!==0&&(t.bias=this.bias),this.normalBias!==0&&(t.normalBias=this.normalBias),this.radius!==1&&(t.radius=this.radius),(this.mapSize.x!==512||this.mapSize.y!==512)&&(t.mapSize=this.mapSize.toArray()),t.camera=this.camera.toJSON(!1).object,delete t.camera.matrix,t}};var oi=class extends gs{constructor(t=-1,e=1,n=1,s=-1,r=.1,a=2e3){super(),this.isOrthographicCamera=!0,this.type="OrthographicCamera",this.zoom=1,this.view=null,this.left=t,this.right=e,this.top=n,this.bottom=s,this.near=r,this.far=a,this.updateProjectionMatrix()}copy(t,e){return super.copy(t,e),this.left=t.left,this.right=t.right,this.top=t.top,this.bottom=t.bottom,this.near=t.near,this.far=t.far,this.zoom=t.zoom,this.view=t.view===null?null:Object.assign({},t.view),this}setViewOffset(t,e,n,s,r,a){this.view===null&&(this.view={enabled:!0,fullWidth:1,fullHeight:1,offsetX:0,offsetY:0,width:1,height:1}),this.view.enabled=!0,this.view.fullWidth=t,this.view.fullHeight=e,this.view.offsetX=n,this.view.offsetY=s,this.view.width=r,this.view.height=a,this.updateProjectionMatrix()}clearViewOffset(){this.view!==null&&(this.view.enabled=!1),this.updateProjectionMatrix()}updateProjectionMatrix(){let t=(this.right-this.left)/(2*this.zoom),e=(this.top-this.bottom)/(2*this.zoom),n=(this.right+this.left)/2,s=(this.top+this.bottom)/2,r=n-t,a=n+t,o=s+e,c=s-e;if(this.view!==null&&this.view.enabled){let l=(this.right-this.left)/this.view.fullWidth/this.zoom,h=(this.top-this.bottom)/this.view.fullHeight/this.zoom;r+=l*this.view.offsetX,a=r+l*this.view.width,o-=h*this.view.offsetY,c=o-h*this.view.height}this.projectionMatrix.makeOrthographic(r,a,o,c,this.near,this.far,this.coordinateSystem,this.reversedDepth),this.projectionMatrixInverse.copy(this.projectionMatrix).invert()}toJSON(t){let e=super.toJSON(t);return e.object.zoom=this.zoom,e.object.left=this.left,e.object.right=this.right,e.object.top=this.top,e.object.bottom=this.bottom,e.object.near=this.near,e.object.far=this.far,this.view!==null&&(e.object.view=Object.assign({},this.view)),e}},Ma=class extends va{constructor(){super(new oi(-5,5,5,-5,.5,500)),this.isDirectionalLightShadow=!0}},Cs=class extends ws{constructor(t,e){super(t,e),this.isDirectionalLight=!0,this.type="DirectionalLight",this.position.copy(_e.DEFAULT_UP),this.updateMatrix(),this.target=new _e,this.shadow=new Ma}dispose(){this.shadow.dispose()}copy(t){return super.copy(t),this.target=t.target.clone(),this.shadow=t.shadow.clone(),this}};var Ur=class extends Re{constructor(t=[]){super(),this.isArrayCamera=!0,this.isMultiViewCamera=!1,this.cameras=t}};var Wa="\\[\\]\\.:\\/",Mc=new RegExp("["+Wa+"]","g"),Xa="[^"+Wa+"]",Sc="[^"+Wa.replace("\\.","")+"]",bc=/((?:WC+[\/:])*)/.source.replace("WC",Xa),Ec=/(WCOD+)?/.source.replace("WCOD",Sc),Tc=/(?:\.(WC+)(?:\[(.+)\])?)?/.source.replace("WC",Xa),wc=/\.(WC+)(?:\[(.+)\])?/.source.replace("WC",Xa),Ac=new RegExp("^"+bc+Ec+Tc+wc+"$"),Cc=["material","materials","bones","map"],Sa=class{constructor(t,e,n){let s=n||te.parseTrackName(e);this._targetGroup=t,this._bindings=t.subscribe_(e,s)}getValue(t,e){this.bind();let n=this._targetGroup.nCachedObjects_,s=this._bindings[n];s!==void 0&&s.getValue(t,e)}setValue(t,e){let n=this._bindings;for(let s=this._targetGroup.nCachedObjects_,r=n.length;s!==r;++s)n[s].setValue(t,e)}bind(){let t=this._bindings;for(let e=this._targetGroup.nCachedObjects_,n=t.length;e!==n;++e)t[e].bind()}unbind(){let t=this._bindings;for(let e=this._targetGroup.nCachedObjects_,n=t.length;e!==n;++e)t[e].unbind()}},te=class i{constructor(t,e,n){this.path=e,this.parsedPath=n||i.parseTrackName(e),this.node=i.findNode(t,this.parsedPath.nodeName),this.rootNode=t,this.getValue=this._getValue_unbound,this.setValue=this._setValue_unbound}static create(t,e,n){return t&&t.isAnimationObjectGroup?new i.Composite(t,e,n):new i(t,e,n)}static sanitizeNodeName(t){return t.replace(/\s/g,"_").replace(Mc,"")}static parseTrackName(t){let e=Ac.exec(t);if(e===null)throw new Error("PropertyBinding: Cannot parse trackName: "+t);let n={nodeName:e[2],objectName:e[3],objectIndex:e[4],propertyName:e[5],propertyIndex:e[6]},s=n.nodeName&&n.nodeName.lastIndexOf(".");if(s!==void 0&&s!==-1){let r=n.nodeName.substring(s+1);Cc.indexOf(r)!==-1&&(n.nodeName=n.nodeName.substring(0,s),n.objectName=r)}if(n.propertyName===null||n.propertyName.length===0)throw new Error("PropertyBinding: can not parse propertyName from trackName: "+t);return n}static findNode(t,e){if(e===void 0||e===""||e==="."||e===-1||e===t.name||e===t.uuid)return t;if(t.skeleton){let n=t.skeleton.getBoneByName(e);if(n!==void 0)return n}if(t.children){let n=function(r){for(let a=0;a<r.length;a++){let o=r[a];if(o.name===e||o.uuid===e)return o;let c=n(o.children);if(c)return c}return null},s=n(t.children);if(s)return s}return null}_getValue_unavailable(){}_setValue_unavailable(){}_getValue_direct(t,e){t[e]=this.targetObject[this.propertyName]}_getValue_array(t,e){let n=this.resolvedProperty;for(let s=0,r=n.length;s!==r;++s)t[e++]=n[s]}_getValue_arrayElement(t,e){t[e]=this.resolvedProperty[this.propertyIndex]}_getValue_toArray(t,e){this.resolvedProperty.toArray(t,e)}_setValue_direct(t,e){this.targetObject[this.propertyName]=t[e]}_setValue_direct_setNeedsUpdate(t,e){this.targetObject[this.propertyName]=t[e],this.targetObject.needsUpdate=!0}_setValue_direct_setMatrixWorldNeedsUpdate(t,e){this.targetObject[this.propertyName]=t[e],this.targetObject.matrixWorldNeedsUpdate=!0}_setValue_array(t,e){let n=this.resolvedProperty;for(let s=0,r=n.length;s!==r;++s)n[s]=t[e++]}_setValue_array_setNeedsUpdate(t,e){let n=this.resolvedProperty;for(let s=0,r=n.length;s!==r;++s)n[s]=t[e++];this.targetObject.needsUpdate=!0}_setValue_array_setMatrixWorldNeedsUpdate(t,e){let n=this.resolvedProperty;for(let s=0,r=n.length;s!==r;++s)n[s]=t[e++];this.targetObject.matrixWorldNeedsUpdate=!0}_setValue_arrayElement(t,e){this.resolvedProperty[this.propertyIndex]=t[e]}_setValue_arrayElement_setNeedsUpdate(t,e){this.resolvedProperty[this.propertyIndex]=t[e],this.targetObject.needsUpdate=!0}_setValue_arrayElement_setMatrixWorldNeedsUpdate(t,e){this.resolvedProperty[this.propertyIndex]=t[e],this.targetObject.matrixWorldNeedsUpdate=!0}_setValue_fromArray(t,e){this.resolvedProperty.fromArray(t,e)}_setValue_fromArray_setNeedsUpdate(t,e){this.resolvedProperty.fromArray(t,e),this.targetObject.needsUpdate=!0}_setValue_fromArray_setMatrixWorldNeedsUpdate(t,e){this.resolvedProperty.fromArray(t,e),this.targetObject.matrixWorldNeedsUpdate=!0}_getValue_unbound(t,e){this.bind(),this.getValue(t,e)}_setValue_unbound(t,e){this.bind(),this.setValue(t,e)}bind(){let t=this.node,e=this.parsedPath,n=e.objectName,s=e.propertyName,r=e.propertyIndex;if(t||(t=i.findNode(this.rootNode,e.nodeName),this.node=t),this.getValue=this._getValue_unavailable,this.setValue=this._setValue_unavailable,!t){console.warn("THREE.PropertyBinding: No target node found for track: "+this.path+".");return}if(n){let l=e.objectIndex;switch(n){case"materials":if(!t.material){console.error("THREE.PropertyBinding: Can not bind to material as node does not have a material.",this);return}if(!t.material.materials){console.error("THREE.PropertyBinding: Can not bind to material.materials as node.material does not have a materials array.",this);return}t=t.material.materials;break;case"bones":if(!t.skeleton){console.error("THREE.PropertyBinding: Can not bind to bones as node does not have a skeleton.",this);return}t=t.skeleton.bones;for(let h=0;h<t.length;h++)if(t[h].name===l){l=h;break}break;case"map":if("map"in t){t=t.map;break}if(!t.material){console.error("THREE.PropertyBinding: Can not bind to material as node does not have a material.",this);return}if(!t.material.map){console.error("THREE.PropertyBinding: Can not bind to material.map as node.material does not have a map.",this);return}t=t.material.map;break;default:if(t[n]===void 0){console.error("THREE.PropertyBinding: Can not bind to objectName of node undefined.",this);return}t=t[n]}if(l!==void 0){if(t[l]===void 0){console.error("THREE.PropertyBinding: Trying to bind to objectIndex of objectName, but is undefined.",this,t);return}t=t[l]}}let a=t[s];if(a===void 0){let l=e.nodeName;console.error("THREE.PropertyBinding: Trying to update property for track: "+l+"."+s+" but it wasn't found.",t);return}let o=this.Versioning.None;this.targetObject=t,t.isMaterial===!0?o=this.Versioning.NeedsUpdate:t.isObject3D===!0&&(o=this.Versioning.MatrixWorldNeedsUpdate);let c=this.BindingType.Direct;if(r!==void 0){if(s==="morphTargetInfluences"){if(!t.geometry){console.error("THREE.PropertyBinding: Can not bind to morphTargetInfluences because node does not have a geometry.",this);return}if(!t.geometry.morphAttributes){console.error("THREE.PropertyBinding: Can not bind to morphTargetInfluences because node does not have a geometry.morphAttributes.",this);return}t.morphTargetDictionary[r]!==void 0&&(r=t.morphTargetDictionary[r])}c=this.BindingType.ArrayElement,this.resolvedProperty=a,this.propertyIndex=r}else a.fromArray!==void 0&&a.toArray!==void 0?(c=this.BindingType.HasFromToArray,this.resolvedProperty=a):Array.isArray(a)?(c=this.BindingType.EntireArray,this.resolvedProperty=a):this.propertyName=s;this.getValue=this.GetterByBindingType[c],this.setValue=this.SetterByBindingTypeAndVersioning[c][o]}unbind(){this.node=null,this.getValue=this._getValue_unbound,this.setValue=this._setValue_unbound}};te.Composite=Sa;te.prototype.BindingType={Direct:0,EntireArray:1,ArrayElement:2,HasFromToArray:3};te.prototype.Versioning={None:0,NeedsUpdate:1,MatrixWorldNeedsUpdate:2};te.prototype.GetterByBindingType=[te.prototype._getValue_direct,te.prototype._getValue_array,te.prototype._getValue_arrayElement,te.prototype._getValue_toArray];te.prototype.SetterByBindingTypeAndVersioning=[[te.prototype._setValue_direct,te.prototype._setValue_direct_setNeedsUpdate,te.prototype._setValue_direct_setMatrixWorldNeedsUpdate],[te.prototype._setValue_array,te.prototype._setValue_array_setNeedsUpdate,te.prototype._setValue_array_setMatrixWorldNeedsUpdate],[te.prototype._setValue_arrayElement,te.prototype._setValue_arrayElement_setNeedsUpdate,te.prototype._setValue_arrayElement_setMatrixWorldNeedsUpdate],[te.prototype._setValue_fromArray,te.prototype._setValue_fromArray_setNeedsUpdate,te.prototype._setValue_fromArray_setMatrixWorldNeedsUpdate]];var Cf=new Float32Array(1);var ki=class{constructor(t=1,e=0,n=0){this.radius=t,this.phi=e,this.theta=n}set(t,e,n){return this.radius=t,this.phi=e,this.theta=n,this}copy(t){return this.radius=t.radius,this.phi=t.phi,this.theta=t.theta,this}makeSafe(){return this.phi=Bt(this.phi,1e-6,Math.PI-1e-6),this}setFromVector3(t){return this.setFromCartesianCoords(t.x,t.y,t.z)}setFromCartesianCoords(t,e,n){return this.radius=Math.sqrt(t*t+e*e+n*n),this.radius===0?(this.theta=0,this.phi=0):(this.theta=Math.atan2(t,n),this.phi=Math.acos(Bt(e/this.radius,-1,1))),this}clone(){return new this.constructor().copy(this)}};var Rs=class extends Sr{constructor(t=10,e=10,n=4473924,s=8947848){n=new Ot(n),s=new Ot(s);let r=e/2,a=t/e,o=t/2,c=[],l=[];for(let f=0,p=0,_=-o;f<=e;f++,_+=a){c.push(-o,0,_,o,0,_),c.push(_,0,-o,_,0,o);let y=f===r?n:s;y.toArray(l,p),p+=3,y.toArray(l,p),p+=3,y.toArray(l,p),p+=3,y.toArray(l,p),p+=3}let h=new Ze;h.setAttribute("position",new Me(c,3)),h.setAttribute("color",new Me(l,3));let d=new vs({vertexColors:!0,toneMapped:!1});super(h,d),this.type="GridHelper"}dispose(){this.geometry.dispose(),this.material.dispose()}};var Is=class extends an{constructor(t,e=null){super(),this.object=t,this.domElement=e,this.enabled=!0,this.state=-1,this.keys={},this.mouseButtons={LEFT:null,MIDDLE:null,RIGHT:null},this.touches={ONE:null,TWO:null}}connect(t){if(t===void 0){console.warn("THREE.Controls: connect() now requires an element.");return}this.domElement!==null&&this.disconnect(),this.domElement=t}disconnect(){}dispose(){}update(){}};function qa(i,t,e,n){let s=Rc(n);switch(e){case Ua:return i*t;case Fa:return i*t/s.components*s.byteLength;case Zr:return i*t/s.components*s.byteLength;case Oa:return i*t*2/s.components*s.byteLength;case Jr:return i*t*2/s.components*s.byteLength;case Na:return i*t*3/s.components*s.byteLength;case Je:return i*t*4/s.components*s.byteLength;case $r:return i*t*4/s.components*s.byteLength;case Ls:case Us:return Math.floor((i+3)/4)*Math.floor((t+3)/4)*8;case Ns:case Fs:return Math.floor((i+3)/4)*Math.floor((t+3)/4)*16;case jr:case t0:return Math.max(i,16)*Math.max(t,8)/4;case Kr:case Qr:return Math.max(i,8)*Math.max(t,8)/2;case e0:case n0:return Math.floor((i+3)/4)*Math.floor((t+3)/4)*8;case i0:return Math.floor((i+3)/4)*Math.floor((t+3)/4)*16;case s0:return Math.floor((i+3)/4)*Math.floor((t+3)/4)*16;case r0:return Math.floor((i+4)/5)*Math.floor((t+3)/4)*16;case a0:return Math.floor((i+4)/5)*Math.floor((t+4)/5)*16;case o0:return Math.floor((i+5)/6)*Math.floor((t+4)/5)*16;case l0:return Math.floor((i+5)/6)*Math.floor((t+5)/6)*16;case c0:return Math.floor((i+7)/8)*Math.floor((t+4)/5)*16;case h0:return Math.floor((i+7)/8)*Math.floor((t+5)/6)*16;case u0:return Math.floor((i+7)/8)*Math.floor((t+7)/8)*16;case d0:return Math.floor((i+9)/10)*Math.floor((t+4)/5)*16;case f0:return Math.floor((i+9)/10)*Math.floor((t+5)/6)*16;case p0:return Math.floor((i+9)/10)*Math.floor((t+7)/8)*16;case m0:return Math.floor((i+9)/10)*Math.floor((t+9)/10)*16;case g0:return Math.floor((i+11)/12)*Math.floor((t+9)/10)*16;case _0:return Math.floor((i+11)/12)*Math.floor((t+11)/12)*16;case x0:case y0:case v0:return Math.ceil(i/4)*Math.ceil(t/4)*16;case M0:case S0:return Math.ceil(i/4)*Math.ceil(t/4)*8;case b0:case E0:return Math.ceil(i/4)*Math.ceil(t/4)*16}throw new Error(`Unable to determine texture byte length for ${e} format.`)}function Rc(i){switch(i){case sn:case Ia:return{byteLength:1,components:1};case Vi:case Pa:case Hi:return{byteLength:2,components:1};case qr:case Yr:return{byteLength:2,components:4};case Wn:case Xr:case un:return{byteLength:4,components:1};case Da:case La:return{byteLength:4,components:3}}throw new Error(`Unknown texture type ${i}.`)}typeof __THREE_DEVTOOLS__<"u"&&__THREE_DEVTOOLS__.dispatchEvent(new CustomEvent("register",{detail:{revision:"180"}}));typeof window<"u"&&(window.__THREE__?console.warn("WARNING: Multiple instances of Three.js being imported."):window.__THREE__="180");/**
 * @license
 * Copyright 2010-2025 Three.js Authors
 * SPDX-License-Identifier: MIT
 */function dl(){let i=null,t=!1,e=null,n=null;function s(r,a){e(r,a),n=i.requestAnimationFrame(s)}return{start:function(){t!==!0&&e!==null&&(n=i.requestAnimationFrame(s),t=!0)},stop:function(){i.cancelAnimationFrame(n),t=!1},setAnimationLoop:function(r){e=r},setContext:function(r){i=r}}}function Pc(i){let t=new WeakMap;function e(o,c){let l=o.array,h=o.usage,d=l.byteLength,f=i.createBuffer();i.bindBuffer(c,f),i.bufferData(c,l,h),o.onUploadCallback();let p;if(l instanceof Float32Array)p=i.FLOAT;else if(typeof Float16Array<"u"&&l instanceof Float16Array)p=i.HALF_FLOAT;else if(l instanceof Uint16Array)o.isFloat16BufferAttribute?p=i.HALF_FLOAT:p=i.UNSIGNED_SHORT;else if(l instanceof Int16Array)p=i.SHORT;else if(l instanceof Uint32Array)p=i.UNSIGNED_INT;else if(l instanceof Int32Array)p=i.INT;else if(l instanceof Int8Array)p=i.BYTE;else if(l instanceof Uint8Array)p=i.UNSIGNED_BYTE;else if(l instanceof Uint8ClampedArray)p=i.UNSIGNED_BYTE;else throw new Error("THREE.WebGLAttributes: Unsupported buffer data format: "+l);return{buffer:f,type:p,bytesPerElement:l.BYTES_PER_ELEMENT,version:o.version,size:d}}function n(o,c,l){let h=c.array,d=c.updateRanges;if(i.bindBuffer(l,o),d.length===0)i.bufferSubData(l,0,h);else{d.sort((p,_)=>p.start-_.start);let f=0;for(let p=1;p<d.length;p++){let _=d[f],y=d[p];y.start<=_.start+_.count+1?_.count=Math.max(_.count,y.start+y.count-_.start):(++f,d[f]=y)}d.length=f+1;for(let p=0,_=d.length;p<_;p++){let y=d[p];i.bufferSubData(l,y.start*h.BYTES_PER_ELEMENT,h,y.start,y.count)}c.clearUpdateRanges()}c.onUploadCallback()}function s(o){return o.isInterleavedBufferAttribute&&(o=o.data),t.get(o)}function r(o){o.isInterleavedBufferAttribute&&(o=o.data);let c=t.get(o);c&&(i.deleteBuffer(c.buffer),t.delete(o))}function a(o,c){if(o.isInterleavedBufferAttribute&&(o=o.data),o.isGLBufferAttribute){let h=t.get(o);(!h||h.version<o.version)&&t.set(o,{buffer:o.buffer,type:o.type,bytesPerElement:o.elementSize,version:o.version});return}let l=t.get(o);if(l===void 0)t.set(o,e(o,c));else if(l.version<o.version){if(l.size!==o.array.byteLength)throw new Error("THREE.WebGLAttributes: The size of the buffer attribute's array buffer does not match the original size. Resizing buffer attributes is not supported.");n(l.buffer,o,c),l.version=o.version}}return{get:s,remove:r,update:a}}var Dc=`#ifdef USE_ALPHAHASH
	if ( diffuseColor.a < getAlphaHashThreshold( vPosition ) ) discard;
#endif`,Lc=`#ifdef USE_ALPHAHASH
	const float ALPHA_HASH_SCALE = 0.05;
	float hash2D( vec2 value ) {
		return fract( 1.0e4 * sin( 17.0 * value.x + 0.1 * value.y ) * ( 0.1 + abs( sin( 13.0 * value.y + value.x ) ) ) );
	}
	float hash3D( vec3 value ) {
		return hash2D( vec2( hash2D( value.xy ), value.z ) );
	}
	float getAlphaHashThreshold( vec3 position ) {
		float maxDeriv = max(
			length( dFdx( position.xyz ) ),
			length( dFdy( position.xyz ) )
		);
		float pixScale = 1.0 / ( ALPHA_HASH_SCALE * maxDeriv );
		vec2 pixScales = vec2(
			exp2( floor( log2( pixScale ) ) ),
			exp2( ceil( log2( pixScale ) ) )
		);
		vec2 alpha = vec2(
			hash3D( floor( pixScales.x * position.xyz ) ),
			hash3D( floor( pixScales.y * position.xyz ) )
		);
		float lerpFactor = fract( log2( pixScale ) );
		float x = ( 1.0 - lerpFactor ) * alpha.x + lerpFactor * alpha.y;
		float a = min( lerpFactor, 1.0 - lerpFactor );
		vec3 cases = vec3(
			x * x / ( 2.0 * a * ( 1.0 - a ) ),
			( x - 0.5 * a ) / ( 1.0 - a ),
			1.0 - ( ( 1.0 - x ) * ( 1.0 - x ) / ( 2.0 * a * ( 1.0 - a ) ) )
		);
		float threshold = ( x < ( 1.0 - a ) )
			? ( ( x < a ) ? cases.x : cases.y )
			: cases.z;
		return clamp( threshold , 1.0e-6, 1.0 );
	}
#endif`,Uc=`#ifdef USE_ALPHAMAP
	diffuseColor.a *= texture2D( alphaMap, vAlphaMapUv ).g;
#endif`,Nc=`#ifdef USE_ALPHAMAP
	uniform sampler2D alphaMap;
#endif`,Fc=`#ifdef USE_ALPHATEST
	#ifdef ALPHA_TO_COVERAGE
	diffuseColor.a = smoothstep( alphaTest, alphaTest + fwidth( diffuseColor.a ), diffuseColor.a );
	if ( diffuseColor.a == 0.0 ) discard;
	#else
	if ( diffuseColor.a < alphaTest ) discard;
	#endif
#endif`,Oc=`#ifdef USE_ALPHATEST
	uniform float alphaTest;
#endif`,Bc=`#ifdef USE_AOMAP
	float ambientOcclusion = ( texture2D( aoMap, vAoMapUv ).r - 1.0 ) * aoMapIntensity + 1.0;
	reflectedLight.indirectDiffuse *= ambientOcclusion;
	#if defined( USE_CLEARCOAT ) 
		clearcoatSpecularIndirect *= ambientOcclusion;
	#endif
	#if defined( USE_SHEEN ) 
		sheenSpecularIndirect *= ambientOcclusion;
	#endif
	#if defined( USE_ENVMAP ) && defined( STANDARD )
		float dotNV = saturate( dot( geometryNormal, geometryViewDir ) );
		reflectedLight.indirectSpecular *= computeSpecularOcclusion( dotNV, ambientOcclusion, material.roughness );
	#endif
#endif`,zc=`#ifdef USE_AOMAP
	uniform sampler2D aoMap;
	uniform float aoMapIntensity;
#endif`,kc=`#ifdef USE_BATCHING
	#if ! defined( GL_ANGLE_multi_draw )
	#define gl_DrawID _gl_DrawID
	uniform int _gl_DrawID;
	#endif
	uniform highp sampler2D batchingTexture;
	uniform highp usampler2D batchingIdTexture;
	mat4 getBatchingMatrix( const in float i ) {
		int size = textureSize( batchingTexture, 0 ).x;
		int j = int( i ) * 4;
		int x = j % size;
		int y = j / size;
		vec4 v1 = texelFetch( batchingTexture, ivec2( x, y ), 0 );
		vec4 v2 = texelFetch( batchingTexture, ivec2( x + 1, y ), 0 );
		vec4 v3 = texelFetch( batchingTexture, ivec2( x + 2, y ), 0 );
		vec4 v4 = texelFetch( batchingTexture, ivec2( x + 3, y ), 0 );
		return mat4( v1, v2, v3, v4 );
	}
	float getIndirectIndex( const in int i ) {
		int size = textureSize( batchingIdTexture, 0 ).x;
		int x = i % size;
		int y = i / size;
		return float( texelFetch( batchingIdTexture, ivec2( x, y ), 0 ).r );
	}
#endif
#ifdef USE_BATCHING_COLOR
	uniform sampler2D batchingColorTexture;
	vec3 getBatchingColor( const in float i ) {
		int size = textureSize( batchingColorTexture, 0 ).x;
		int j = int( i );
		int x = j % size;
		int y = j / size;
		return texelFetch( batchingColorTexture, ivec2( x, y ), 0 ).rgb;
	}
#endif`,Vc=`#ifdef USE_BATCHING
	mat4 batchingMatrix = getBatchingMatrix( getIndirectIndex( gl_DrawID ) );
#endif`,Hc=`vec3 transformed = vec3( position );
#ifdef USE_ALPHAHASH
	vPosition = vec3( position );
#endif`,Gc=`vec3 objectNormal = vec3( normal );
#ifdef USE_TANGENT
	vec3 objectTangent = vec3( tangent.xyz );
#endif`,Wc=`float G_BlinnPhong_Implicit( ) {
	return 0.25;
}
float D_BlinnPhong( const in float shininess, const in float dotNH ) {
	return RECIPROCAL_PI * ( shininess * 0.5 + 1.0 ) * pow( dotNH, shininess );
}
vec3 BRDF_BlinnPhong( const in vec3 lightDir, const in vec3 viewDir, const in vec3 normal, const in vec3 specularColor, const in float shininess ) {
	vec3 halfDir = normalize( lightDir + viewDir );
	float dotNH = saturate( dot( normal, halfDir ) );
	float dotVH = saturate( dot( viewDir, halfDir ) );
	vec3 F = F_Schlick( specularColor, 1.0, dotVH );
	float G = G_BlinnPhong_Implicit( );
	float D = D_BlinnPhong( shininess, dotNH );
	return F * ( G * D );
} // validated`,Xc=`#ifdef USE_IRIDESCENCE
	const mat3 XYZ_TO_REC709 = mat3(
		 3.2404542, -0.9692660,  0.0556434,
		-1.5371385,  1.8760108, -0.2040259,
		-0.4985314,  0.0415560,  1.0572252
	);
	vec3 Fresnel0ToIor( vec3 fresnel0 ) {
		vec3 sqrtF0 = sqrt( fresnel0 );
		return ( vec3( 1.0 ) + sqrtF0 ) / ( vec3( 1.0 ) - sqrtF0 );
	}
	vec3 IorToFresnel0( vec3 transmittedIor, float incidentIor ) {
		return pow2( ( transmittedIor - vec3( incidentIor ) ) / ( transmittedIor + vec3( incidentIor ) ) );
	}
	float IorToFresnel0( float transmittedIor, float incidentIor ) {
		return pow2( ( transmittedIor - incidentIor ) / ( transmittedIor + incidentIor ));
	}
	vec3 evalSensitivity( float OPD, vec3 shift ) {
		float phase = 2.0 * PI * OPD * 1.0e-9;
		vec3 val = vec3( 5.4856e-13, 4.4201e-13, 5.2481e-13 );
		vec3 pos = vec3( 1.6810e+06, 1.7953e+06, 2.2084e+06 );
		vec3 var = vec3( 4.3278e+09, 9.3046e+09, 6.6121e+09 );
		vec3 xyz = val * sqrt( 2.0 * PI * var ) * cos( pos * phase + shift ) * exp( - pow2( phase ) * var );
		xyz.x += 9.7470e-14 * sqrt( 2.0 * PI * 4.5282e+09 ) * cos( 2.2399e+06 * phase + shift[ 0 ] ) * exp( - 4.5282e+09 * pow2( phase ) );
		xyz /= 1.0685e-7;
		vec3 rgb = XYZ_TO_REC709 * xyz;
		return rgb;
	}
	vec3 evalIridescence( float outsideIOR, float eta2, float cosTheta1, float thinFilmThickness, vec3 baseF0 ) {
		vec3 I;
		float iridescenceIOR = mix( outsideIOR, eta2, smoothstep( 0.0, 0.03, thinFilmThickness ) );
		float sinTheta2Sq = pow2( outsideIOR / iridescenceIOR ) * ( 1.0 - pow2( cosTheta1 ) );
		float cosTheta2Sq = 1.0 - sinTheta2Sq;
		if ( cosTheta2Sq < 0.0 ) {
			return vec3( 1.0 );
		}
		float cosTheta2 = sqrt( cosTheta2Sq );
		float R0 = IorToFresnel0( iridescenceIOR, outsideIOR );
		float R12 = F_Schlick( R0, 1.0, cosTheta1 );
		float T121 = 1.0 - R12;
		float phi12 = 0.0;
		if ( iridescenceIOR < outsideIOR ) phi12 = PI;
		float phi21 = PI - phi12;
		vec3 baseIOR = Fresnel0ToIor( clamp( baseF0, 0.0, 0.9999 ) );		vec3 R1 = IorToFresnel0( baseIOR, iridescenceIOR );
		vec3 R23 = F_Schlick( R1, 1.0, cosTheta2 );
		vec3 phi23 = vec3( 0.0 );
		if ( baseIOR[ 0 ] < iridescenceIOR ) phi23[ 0 ] = PI;
		if ( baseIOR[ 1 ] < iridescenceIOR ) phi23[ 1 ] = PI;
		if ( baseIOR[ 2 ] < iridescenceIOR ) phi23[ 2 ] = PI;
		float OPD = 2.0 * iridescenceIOR * thinFilmThickness * cosTheta2;
		vec3 phi = vec3( phi21 ) + phi23;
		vec3 R123 = clamp( R12 * R23, 1e-5, 0.9999 );
		vec3 r123 = sqrt( R123 );
		vec3 Rs = pow2( T121 ) * R23 / ( vec3( 1.0 ) - R123 );
		vec3 C0 = R12 + Rs;
		I = C0;
		vec3 Cm = Rs - T121;
		for ( int m = 1; m <= 2; ++ m ) {
			Cm *= r123;
			vec3 Sm = 2.0 * evalSensitivity( float( m ) * OPD, float( m ) * phi );
			I += Cm * Sm;
		}
		return max( I, vec3( 0.0 ) );
	}
#endif`,qc=`#ifdef USE_BUMPMAP
	uniform sampler2D bumpMap;
	uniform float bumpScale;
	vec2 dHdxy_fwd() {
		vec2 dSTdx = dFdx( vBumpMapUv );
		vec2 dSTdy = dFdy( vBumpMapUv );
		float Hll = bumpScale * texture2D( bumpMap, vBumpMapUv ).x;
		float dBx = bumpScale * texture2D( bumpMap, vBumpMapUv + dSTdx ).x - Hll;
		float dBy = bumpScale * texture2D( bumpMap, vBumpMapUv + dSTdy ).x - Hll;
		return vec2( dBx, dBy );
	}
	vec3 perturbNormalArb( vec3 surf_pos, vec3 surf_norm, vec2 dHdxy, float faceDirection ) {
		vec3 vSigmaX = normalize( dFdx( surf_pos.xyz ) );
		vec3 vSigmaY = normalize( dFdy( surf_pos.xyz ) );
		vec3 vN = surf_norm;
		vec3 R1 = cross( vSigmaY, vN );
		vec3 R2 = cross( vN, vSigmaX );
		float fDet = dot( vSigmaX, R1 ) * faceDirection;
		vec3 vGrad = sign( fDet ) * ( dHdxy.x * R1 + dHdxy.y * R2 );
		return normalize( abs( fDet ) * surf_norm - vGrad );
	}
#endif`,Yc=`#if NUM_CLIPPING_PLANES > 0
	vec4 plane;
	#ifdef ALPHA_TO_COVERAGE
		float distanceToPlane, distanceGradient;
		float clipOpacity = 1.0;
		#pragma unroll_loop_start
		for ( int i = 0; i < UNION_CLIPPING_PLANES; i ++ ) {
			plane = clippingPlanes[ i ];
			distanceToPlane = - dot( vClipPosition, plane.xyz ) + plane.w;
			distanceGradient = fwidth( distanceToPlane ) / 2.0;
			clipOpacity *= smoothstep( - distanceGradient, distanceGradient, distanceToPlane );
			if ( clipOpacity == 0.0 ) discard;
		}
		#pragma unroll_loop_end
		#if UNION_CLIPPING_PLANES < NUM_CLIPPING_PLANES
			float unionClipOpacity = 1.0;
			#pragma unroll_loop_start
			for ( int i = UNION_CLIPPING_PLANES; i < NUM_CLIPPING_PLANES; i ++ ) {
				plane = clippingPlanes[ i ];
				distanceToPlane = - dot( vClipPosition, plane.xyz ) + plane.w;
				distanceGradient = fwidth( distanceToPlane ) / 2.0;
				unionClipOpacity *= 1.0 - smoothstep( - distanceGradient, distanceGradient, distanceToPlane );
			}
			#pragma unroll_loop_end
			clipOpacity *= 1.0 - unionClipOpacity;
		#endif
		diffuseColor.a *= clipOpacity;
		if ( diffuseColor.a == 0.0 ) discard;
	#else
		#pragma unroll_loop_start
		for ( int i = 0; i < UNION_CLIPPING_PLANES; i ++ ) {
			plane = clippingPlanes[ i ];
			if ( dot( vClipPosition, plane.xyz ) > plane.w ) discard;
		}
		#pragma unroll_loop_end
		#if UNION_CLIPPING_PLANES < NUM_CLIPPING_PLANES
			bool clipped = true;
			#pragma unroll_loop_start
			for ( int i = UNION_CLIPPING_PLANES; i < NUM_CLIPPING_PLANES; i ++ ) {
				plane = clippingPlanes[ i ];
				clipped = ( dot( vClipPosition, plane.xyz ) > plane.w ) && clipped;
			}
			#pragma unroll_loop_end
			if ( clipped ) discard;
		#endif
	#endif
#endif`,Zc=`#if NUM_CLIPPING_PLANES > 0
	varying vec3 vClipPosition;
	uniform vec4 clippingPlanes[ NUM_CLIPPING_PLANES ];
#endif`,Jc=`#if NUM_CLIPPING_PLANES > 0
	varying vec3 vClipPosition;
#endif`,$c=`#if NUM_CLIPPING_PLANES > 0
	vClipPosition = - mvPosition.xyz;
#endif`,Kc=`#if defined( USE_COLOR_ALPHA )
	diffuseColor *= vColor;
#elif defined( USE_COLOR )
	diffuseColor.rgb *= vColor;
#endif`,jc=`#if defined( USE_COLOR_ALPHA )
	varying vec4 vColor;
#elif defined( USE_COLOR )
	varying vec3 vColor;
#endif`,Qc=`#if defined( USE_COLOR_ALPHA )
	varying vec4 vColor;
#elif defined( USE_COLOR ) || defined( USE_INSTANCING_COLOR ) || defined( USE_BATCHING_COLOR )
	varying vec3 vColor;
#endif`,t2=`#if defined( USE_COLOR_ALPHA )
	vColor = vec4( 1.0 );
#elif defined( USE_COLOR ) || defined( USE_INSTANCING_COLOR ) || defined( USE_BATCHING_COLOR )
	vColor = vec3( 1.0 );
#endif
#ifdef USE_COLOR
	vColor *= color;
#endif
#ifdef USE_INSTANCING_COLOR
	vColor.xyz *= instanceColor.xyz;
#endif
#ifdef USE_BATCHING_COLOR
	vec3 batchingColor = getBatchingColor( getIndirectIndex( gl_DrawID ) );
	vColor.xyz *= batchingColor.xyz;
#endif`,e2=`#define PI 3.141592653589793
#define PI2 6.283185307179586
#define PI_HALF 1.5707963267948966
#define RECIPROCAL_PI 0.3183098861837907
#define RECIPROCAL_PI2 0.15915494309189535
#define EPSILON 1e-6
#ifndef saturate
#define saturate( a ) clamp( a, 0.0, 1.0 )
#endif
#define whiteComplement( a ) ( 1.0 - saturate( a ) )
float pow2( const in float x ) { return x*x; }
vec3 pow2( const in vec3 x ) { return x*x; }
float pow3( const in float x ) { return x*x*x; }
float pow4( const in float x ) { float x2 = x*x; return x2*x2; }
float max3( const in vec3 v ) { return max( max( v.x, v.y ), v.z ); }
float average( const in vec3 v ) { return dot( v, vec3( 0.3333333 ) ); }
highp float rand( const in vec2 uv ) {
	const highp float a = 12.9898, b = 78.233, c = 43758.5453;
	highp float dt = dot( uv.xy, vec2( a,b ) ), sn = mod( dt, PI );
	return fract( sin( sn ) * c );
}
#ifdef HIGH_PRECISION
	float precisionSafeLength( vec3 v ) { return length( v ); }
#else
	float precisionSafeLength( vec3 v ) {
		float maxComponent = max3( abs( v ) );
		return length( v / maxComponent ) * maxComponent;
	}
#endif
struct IncidentLight {
	vec3 color;
	vec3 direction;
	bool visible;
};
struct ReflectedLight {
	vec3 directDiffuse;
	vec3 directSpecular;
	vec3 indirectDiffuse;
	vec3 indirectSpecular;
};
#ifdef USE_ALPHAHASH
	varying vec3 vPosition;
#endif
vec3 transformDirection( in vec3 dir, in mat4 matrix ) {
	return normalize( ( matrix * vec4( dir, 0.0 ) ).xyz );
}
vec3 inverseTransformDirection( in vec3 dir, in mat4 matrix ) {
	return normalize( ( vec4( dir, 0.0 ) * matrix ).xyz );
}
mat3 transposeMat3( const in mat3 m ) {
	mat3 tmp;
	tmp[ 0 ] = vec3( m[ 0 ].x, m[ 1 ].x, m[ 2 ].x );
	tmp[ 1 ] = vec3( m[ 0 ].y, m[ 1 ].y, m[ 2 ].y );
	tmp[ 2 ] = vec3( m[ 0 ].z, m[ 1 ].z, m[ 2 ].z );
	return tmp;
}
bool isPerspectiveMatrix( mat4 m ) {
	return m[ 2 ][ 3 ] == - 1.0;
}
vec2 equirectUv( in vec3 dir ) {
	float u = atan( dir.z, dir.x ) * RECIPROCAL_PI2 + 0.5;
	float v = asin( clamp( dir.y, - 1.0, 1.0 ) ) * RECIPROCAL_PI + 0.5;
	return vec2( u, v );
}
vec3 BRDF_Lambert( const in vec3 diffuseColor ) {
	return RECIPROCAL_PI * diffuseColor;
}
vec3 F_Schlick( const in vec3 f0, const in float f90, const in float dotVH ) {
	float fresnel = exp2( ( - 5.55473 * dotVH - 6.98316 ) * dotVH );
	return f0 * ( 1.0 - fresnel ) + ( f90 * fresnel );
}
float F_Schlick( const in float f0, const in float f90, const in float dotVH ) {
	float fresnel = exp2( ( - 5.55473 * dotVH - 6.98316 ) * dotVH );
	return f0 * ( 1.0 - fresnel ) + ( f90 * fresnel );
} // validated`,n2=`#ifdef ENVMAP_TYPE_CUBE_UV
	#define cubeUV_minMipLevel 4.0
	#define cubeUV_minTileSize 16.0
	float getFace( vec3 direction ) {
		vec3 absDirection = abs( direction );
		float face = - 1.0;
		if ( absDirection.x > absDirection.z ) {
			if ( absDirection.x > absDirection.y )
				face = direction.x > 0.0 ? 0.0 : 3.0;
			else
				face = direction.y > 0.0 ? 1.0 : 4.0;
		} else {
			if ( absDirection.z > absDirection.y )
				face = direction.z > 0.0 ? 2.0 : 5.0;
			else
				face = direction.y > 0.0 ? 1.0 : 4.0;
		}
		return face;
	}
	vec2 getUV( vec3 direction, float face ) {
		vec2 uv;
		if ( face == 0.0 ) {
			uv = vec2( direction.z, direction.y ) / abs( direction.x );
		} else if ( face == 1.0 ) {
			uv = vec2( - direction.x, - direction.z ) / abs( direction.y );
		} else if ( face == 2.0 ) {
			uv = vec2( - direction.x, direction.y ) / abs( direction.z );
		} else if ( face == 3.0 ) {
			uv = vec2( - direction.z, direction.y ) / abs( direction.x );
		} else if ( face == 4.0 ) {
			uv = vec2( - direction.x, direction.z ) / abs( direction.y );
		} else {
			uv = vec2( direction.x, direction.y ) / abs( direction.z );
		}
		return 0.5 * ( uv + 1.0 );
	}
	vec3 bilinearCubeUV( sampler2D envMap, vec3 direction, float mipInt ) {
		float face = getFace( direction );
		float filterInt = max( cubeUV_minMipLevel - mipInt, 0.0 );
		mipInt = max( mipInt, cubeUV_minMipLevel );
		float faceSize = exp2( mipInt );
		highp vec2 uv = getUV( direction, face ) * ( faceSize - 2.0 ) + 1.0;
		if ( face > 2.0 ) {
			uv.y += faceSize;
			face -= 3.0;
		}
		uv.x += face * faceSize;
		uv.x += filterInt * 3.0 * cubeUV_minTileSize;
		uv.y += 4.0 * ( exp2( CUBEUV_MAX_MIP ) - faceSize );
		uv.x *= CUBEUV_TEXEL_WIDTH;
		uv.y *= CUBEUV_TEXEL_HEIGHT;
		#ifdef texture2DGradEXT
			return texture2DGradEXT( envMap, uv, vec2( 0.0 ), vec2( 0.0 ) ).rgb;
		#else
			return texture2D( envMap, uv ).rgb;
		#endif
	}
	#define cubeUV_r0 1.0
	#define cubeUV_m0 - 2.0
	#define cubeUV_r1 0.8
	#define cubeUV_m1 - 1.0
	#define cubeUV_r4 0.4
	#define cubeUV_m4 2.0
	#define cubeUV_r5 0.305
	#define cubeUV_m5 3.0
	#define cubeUV_r6 0.21
	#define cubeUV_m6 4.0
	float roughnessToMip( float roughness ) {
		float mip = 0.0;
		if ( roughness >= cubeUV_r1 ) {
			mip = ( cubeUV_r0 - roughness ) * ( cubeUV_m1 - cubeUV_m0 ) / ( cubeUV_r0 - cubeUV_r1 ) + cubeUV_m0;
		} else if ( roughness >= cubeUV_r4 ) {
			mip = ( cubeUV_r1 - roughness ) * ( cubeUV_m4 - cubeUV_m1 ) / ( cubeUV_r1 - cubeUV_r4 ) + cubeUV_m1;
		} else if ( roughness >= cubeUV_r5 ) {
			mip = ( cubeUV_r4 - roughness ) * ( cubeUV_m5 - cubeUV_m4 ) / ( cubeUV_r4 - cubeUV_r5 ) + cubeUV_m4;
		} else if ( roughness >= cubeUV_r6 ) {
			mip = ( cubeUV_r5 - roughness ) * ( cubeUV_m6 - cubeUV_m5 ) / ( cubeUV_r5 - cubeUV_r6 ) + cubeUV_m5;
		} else {
			mip = - 2.0 * log2( 1.16 * roughness );		}
		return mip;
	}
	vec4 textureCubeUV( sampler2D envMap, vec3 sampleDir, float roughness ) {
		float mip = clamp( roughnessToMip( roughness ), cubeUV_m0, CUBEUV_MAX_MIP );
		float mipF = fract( mip );
		float mipInt = floor( mip );
		vec3 color0 = bilinearCubeUV( envMap, sampleDir, mipInt );
		if ( mipF == 0.0 ) {
			return vec4( color0, 1.0 );
		} else {
			vec3 color1 = bilinearCubeUV( envMap, sampleDir, mipInt + 1.0 );
			return vec4( mix( color0, color1, mipF ), 1.0 );
		}
	}
#endif`,i2=`vec3 transformedNormal = objectNormal;
#ifdef USE_TANGENT
	vec3 transformedTangent = objectTangent;
#endif
#ifdef USE_BATCHING
	mat3 bm = mat3( batchingMatrix );
	transformedNormal /= vec3( dot( bm[ 0 ], bm[ 0 ] ), dot( bm[ 1 ], bm[ 1 ] ), dot( bm[ 2 ], bm[ 2 ] ) );
	transformedNormal = bm * transformedNormal;
	#ifdef USE_TANGENT
		transformedTangent = bm * transformedTangent;
	#endif
#endif
#ifdef USE_INSTANCING
	mat3 im = mat3( instanceMatrix );
	transformedNormal /= vec3( dot( im[ 0 ], im[ 0 ] ), dot( im[ 1 ], im[ 1 ] ), dot( im[ 2 ], im[ 2 ] ) );
	transformedNormal = im * transformedNormal;
	#ifdef USE_TANGENT
		transformedTangent = im * transformedTangent;
	#endif
#endif
transformedNormal = normalMatrix * transformedNormal;
#ifdef FLIP_SIDED
	transformedNormal = - transformedNormal;
#endif
#ifdef USE_TANGENT
	transformedTangent = ( modelViewMatrix * vec4( transformedTangent, 0.0 ) ).xyz;
	#ifdef FLIP_SIDED
		transformedTangent = - transformedTangent;
	#endif
#endif`,s2=`#ifdef USE_DISPLACEMENTMAP
	uniform sampler2D displacementMap;
	uniform float displacementScale;
	uniform float displacementBias;
#endif`,r2=`#ifdef USE_DISPLACEMENTMAP
	transformed += normalize( objectNormal ) * ( texture2D( displacementMap, vDisplacementMapUv ).x * displacementScale + displacementBias );
#endif`,a2=`#ifdef USE_EMISSIVEMAP
	vec4 emissiveColor = texture2D( emissiveMap, vEmissiveMapUv );
	#ifdef DECODE_VIDEO_TEXTURE_EMISSIVE
		emissiveColor = sRGBTransferEOTF( emissiveColor );
	#endif
	totalEmissiveRadiance *= emissiveColor.rgb;
#endif`,o2=`#ifdef USE_EMISSIVEMAP
	uniform sampler2D emissiveMap;
#endif`,l2="gl_FragColor = linearToOutputTexel( gl_FragColor );",c2=`vec4 LinearTransferOETF( in vec4 value ) {
	return value;
}
vec4 sRGBTransferEOTF( in vec4 value ) {
	return vec4( mix( pow( value.rgb * 0.9478672986 + vec3( 0.0521327014 ), vec3( 2.4 ) ), value.rgb * 0.0773993808, vec3( lessThanEqual( value.rgb, vec3( 0.04045 ) ) ) ), value.a );
}
vec4 sRGBTransferOETF( in vec4 value ) {
	return vec4( mix( pow( value.rgb, vec3( 0.41666 ) ) * 1.055 - vec3( 0.055 ), value.rgb * 12.92, vec3( lessThanEqual( value.rgb, vec3( 0.0031308 ) ) ) ), value.a );
}`,h2=`#ifdef USE_ENVMAP
	#ifdef ENV_WORLDPOS
		vec3 cameraToFrag;
		if ( isOrthographic ) {
			cameraToFrag = normalize( vec3( - viewMatrix[ 0 ][ 2 ], - viewMatrix[ 1 ][ 2 ], - viewMatrix[ 2 ][ 2 ] ) );
		} else {
			cameraToFrag = normalize( vWorldPosition - cameraPosition );
		}
		vec3 worldNormal = inverseTransformDirection( normal, viewMatrix );
		#ifdef ENVMAP_MODE_REFLECTION
			vec3 reflectVec = reflect( cameraToFrag, worldNormal );
		#else
			vec3 reflectVec = refract( cameraToFrag, worldNormal, refractionRatio );
		#endif
	#else
		vec3 reflectVec = vReflect;
	#endif
	#ifdef ENVMAP_TYPE_CUBE
		vec4 envColor = textureCube( envMap, envMapRotation * vec3( flipEnvMap * reflectVec.x, reflectVec.yz ) );
	#else
		vec4 envColor = vec4( 0.0 );
	#endif
	#ifdef ENVMAP_BLENDING_MULTIPLY
		outgoingLight = mix( outgoingLight, outgoingLight * envColor.xyz, specularStrength * reflectivity );
	#elif defined( ENVMAP_BLENDING_MIX )
		outgoingLight = mix( outgoingLight, envColor.xyz, specularStrength * reflectivity );
	#elif defined( ENVMAP_BLENDING_ADD )
		outgoingLight += envColor.xyz * specularStrength * reflectivity;
	#endif
#endif`,u2=`#ifdef USE_ENVMAP
	uniform float envMapIntensity;
	uniform float flipEnvMap;
	uniform mat3 envMapRotation;
	#ifdef ENVMAP_TYPE_CUBE
		uniform samplerCube envMap;
	#else
		uniform sampler2D envMap;
	#endif
	
#endif`,d2=`#ifdef USE_ENVMAP
	uniform float reflectivity;
	#if defined( USE_BUMPMAP ) || defined( USE_NORMALMAP ) || defined( PHONG ) || defined( LAMBERT )
		#define ENV_WORLDPOS
	#endif
	#ifdef ENV_WORLDPOS
		varying vec3 vWorldPosition;
		uniform float refractionRatio;
	#else
		varying vec3 vReflect;
	#endif
#endif`,f2=`#ifdef USE_ENVMAP
	#if defined( USE_BUMPMAP ) || defined( USE_NORMALMAP ) || defined( PHONG ) || defined( LAMBERT )
		#define ENV_WORLDPOS
	#endif
	#ifdef ENV_WORLDPOS
		
		varying vec3 vWorldPosition;
	#else
		varying vec3 vReflect;
		uniform float refractionRatio;
	#endif
#endif`,p2=`#ifdef USE_ENVMAP
	#ifdef ENV_WORLDPOS
		vWorldPosition = worldPosition.xyz;
	#else
		vec3 cameraToVertex;
		if ( isOrthographic ) {
			cameraToVertex = normalize( vec3( - viewMatrix[ 0 ][ 2 ], - viewMatrix[ 1 ][ 2 ], - viewMatrix[ 2 ][ 2 ] ) );
		} else {
			cameraToVertex = normalize( worldPosition.xyz - cameraPosition );
		}
		vec3 worldNormal = inverseTransformDirection( transformedNormal, viewMatrix );
		#ifdef ENVMAP_MODE_REFLECTION
			vReflect = reflect( cameraToVertex, worldNormal );
		#else
			vReflect = refract( cameraToVertex, worldNormal, refractionRatio );
		#endif
	#endif
#endif`,m2=`#ifdef USE_FOG
	vFogDepth = - mvPosition.z;
#endif`,g2=`#ifdef USE_FOG
	varying float vFogDepth;
#endif`,_2=`#ifdef USE_FOG
	#ifdef FOG_EXP2
		float fogFactor = 1.0 - exp( - fogDensity * fogDensity * vFogDepth * vFogDepth );
	#else
		float fogFactor = smoothstep( fogNear, fogFar, vFogDepth );
	#endif
	gl_FragColor.rgb = mix( gl_FragColor.rgb, fogColor, fogFactor );
#endif`,x2=`#ifdef USE_FOG
	uniform vec3 fogColor;
	varying float vFogDepth;
	#ifdef FOG_EXP2
		uniform float fogDensity;
	#else
		uniform float fogNear;
		uniform float fogFar;
	#endif
#endif`,y2=`#ifdef USE_GRADIENTMAP
	uniform sampler2D gradientMap;
#endif
vec3 getGradientIrradiance( vec3 normal, vec3 lightDirection ) {
	float dotNL = dot( normal, lightDirection );
	vec2 coord = vec2( dotNL * 0.5 + 0.5, 0.0 );
	#ifdef USE_GRADIENTMAP
		return vec3( texture2D( gradientMap, coord ).r );
	#else
		vec2 fw = fwidth( coord ) * 0.5;
		return mix( vec3( 0.7 ), vec3( 1.0 ), smoothstep( 0.7 - fw.x, 0.7 + fw.x, coord.x ) );
	#endif
}`,v2=`#ifdef USE_LIGHTMAP
	uniform sampler2D lightMap;
	uniform float lightMapIntensity;
#endif`,M2=`LambertMaterial material;
material.diffuseColor = diffuseColor.rgb;
material.specularStrength = specularStrength;`,S2=`varying vec3 vViewPosition;
struct LambertMaterial {
	vec3 diffuseColor;
	float specularStrength;
};
void RE_Direct_Lambert( const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in LambertMaterial material, inout ReflectedLight reflectedLight ) {
	float dotNL = saturate( dot( geometryNormal, directLight.direction ) );
	vec3 irradiance = dotNL * directLight.color;
	reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
void RE_IndirectDiffuse_Lambert( const in vec3 irradiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in LambertMaterial material, inout ReflectedLight reflectedLight ) {
	reflectedLight.indirectDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
#define RE_Direct				RE_Direct_Lambert
#define RE_IndirectDiffuse		RE_IndirectDiffuse_Lambert`,b2=`uniform bool receiveShadow;
uniform vec3 ambientLightColor;
#if defined( USE_LIGHT_PROBES )
	uniform vec3 lightProbe[ 9 ];
#endif
vec3 shGetIrradianceAt( in vec3 normal, in vec3 shCoefficients[ 9 ] ) {
	float x = normal.x, y = normal.y, z = normal.z;
	vec3 result = shCoefficients[ 0 ] * 0.886227;
	result += shCoefficients[ 1 ] * 2.0 * 0.511664 * y;
	result += shCoefficients[ 2 ] * 2.0 * 0.511664 * z;
	result += shCoefficients[ 3 ] * 2.0 * 0.511664 * x;
	result += shCoefficients[ 4 ] * 2.0 * 0.429043 * x * y;
	result += shCoefficients[ 5 ] * 2.0 * 0.429043 * y * z;
	result += shCoefficients[ 6 ] * ( 0.743125 * z * z - 0.247708 );
	result += shCoefficients[ 7 ] * 2.0 * 0.429043 * x * z;
	result += shCoefficients[ 8 ] * 0.429043 * ( x * x - y * y );
	return result;
}
vec3 getLightProbeIrradiance( const in vec3 lightProbe[ 9 ], const in vec3 normal ) {
	vec3 worldNormal = inverseTransformDirection( normal, viewMatrix );
	vec3 irradiance = shGetIrradianceAt( worldNormal, lightProbe );
	return irradiance;
}
vec3 getAmbientLightIrradiance( const in vec3 ambientLightColor ) {
	vec3 irradiance = ambientLightColor;
	return irradiance;
}
float getDistanceAttenuation( const in float lightDistance, const in float cutoffDistance, const in float decayExponent ) {
	float distanceFalloff = 1.0 / max( pow( lightDistance, decayExponent ), 0.01 );
	if ( cutoffDistance > 0.0 ) {
		distanceFalloff *= pow2( saturate( 1.0 - pow4( lightDistance / cutoffDistance ) ) );
	}
	return distanceFalloff;
}
float getSpotAttenuation( const in float coneCosine, const in float penumbraCosine, const in float angleCosine ) {
	return smoothstep( coneCosine, penumbraCosine, angleCosine );
}
#if NUM_DIR_LIGHTS > 0
	struct DirectionalLight {
		vec3 direction;
		vec3 color;
	};
	uniform DirectionalLight directionalLights[ NUM_DIR_LIGHTS ];
	void getDirectionalLightInfo( const in DirectionalLight directionalLight, out IncidentLight light ) {
		light.color = directionalLight.color;
		light.direction = directionalLight.direction;
		light.visible = true;
	}
#endif
#if NUM_POINT_LIGHTS > 0
	struct PointLight {
		vec3 position;
		vec3 color;
		float distance;
		float decay;
	};
	uniform PointLight pointLights[ NUM_POINT_LIGHTS ];
	void getPointLightInfo( const in PointLight pointLight, const in vec3 geometryPosition, out IncidentLight light ) {
		vec3 lVector = pointLight.position - geometryPosition;
		light.direction = normalize( lVector );
		float lightDistance = length( lVector );
		light.color = pointLight.color;
		light.color *= getDistanceAttenuation( lightDistance, pointLight.distance, pointLight.decay );
		light.visible = ( light.color != vec3( 0.0 ) );
	}
#endif
#if NUM_SPOT_LIGHTS > 0
	struct SpotLight {
		vec3 position;
		vec3 direction;
		vec3 color;
		float distance;
		float decay;
		float coneCos;
		float penumbraCos;
	};
	uniform SpotLight spotLights[ NUM_SPOT_LIGHTS ];
	void getSpotLightInfo( const in SpotLight spotLight, const in vec3 geometryPosition, out IncidentLight light ) {
		vec3 lVector = spotLight.position - geometryPosition;
		light.direction = normalize( lVector );
		float angleCos = dot( light.direction, spotLight.direction );
		float spotAttenuation = getSpotAttenuation( spotLight.coneCos, spotLight.penumbraCos, angleCos );
		if ( spotAttenuation > 0.0 ) {
			float lightDistance = length( lVector );
			light.color = spotLight.color * spotAttenuation;
			light.color *= getDistanceAttenuation( lightDistance, spotLight.distance, spotLight.decay );
			light.visible = ( light.color != vec3( 0.0 ) );
		} else {
			light.color = vec3( 0.0 );
			light.visible = false;
		}
	}
#endif
#if NUM_RECT_AREA_LIGHTS > 0
	struct RectAreaLight {
		vec3 color;
		vec3 position;
		vec3 halfWidth;
		vec3 halfHeight;
	};
	uniform sampler2D ltc_1;	uniform sampler2D ltc_2;
	uniform RectAreaLight rectAreaLights[ NUM_RECT_AREA_LIGHTS ];
#endif
#if NUM_HEMI_LIGHTS > 0
	struct HemisphereLight {
		vec3 direction;
		vec3 skyColor;
		vec3 groundColor;
	};
	uniform HemisphereLight hemisphereLights[ NUM_HEMI_LIGHTS ];
	vec3 getHemisphereLightIrradiance( const in HemisphereLight hemiLight, const in vec3 normal ) {
		float dotNL = dot( normal, hemiLight.direction );
		float hemiDiffuseWeight = 0.5 * dotNL + 0.5;
		vec3 irradiance = mix( hemiLight.groundColor, hemiLight.skyColor, hemiDiffuseWeight );
		return irradiance;
	}
#endif`,E2=`#ifdef USE_ENVMAP
	vec3 getIBLIrradiance( const in vec3 normal ) {
		#ifdef ENVMAP_TYPE_CUBE_UV
			vec3 worldNormal = inverseTransformDirection( normal, viewMatrix );
			vec4 envMapColor = textureCubeUV( envMap, envMapRotation * worldNormal, 1.0 );
			return PI * envMapColor.rgb * envMapIntensity;
		#else
			return vec3( 0.0 );
		#endif
	}
	vec3 getIBLRadiance( const in vec3 viewDir, const in vec3 normal, const in float roughness ) {
		#ifdef ENVMAP_TYPE_CUBE_UV
			vec3 reflectVec = reflect( - viewDir, normal );
			reflectVec = normalize( mix( reflectVec, normal, roughness * roughness) );
			reflectVec = inverseTransformDirection( reflectVec, viewMatrix );
			vec4 envMapColor = textureCubeUV( envMap, envMapRotation * reflectVec, roughness );
			return envMapColor.rgb * envMapIntensity;
		#else
			return vec3( 0.0 );
		#endif
	}
	#ifdef USE_ANISOTROPY
		vec3 getIBLAnisotropyRadiance( const in vec3 viewDir, const in vec3 normal, const in float roughness, const in vec3 bitangent, const in float anisotropy ) {
			#ifdef ENVMAP_TYPE_CUBE_UV
				vec3 bentNormal = cross( bitangent, viewDir );
				bentNormal = normalize( cross( bentNormal, bitangent ) );
				bentNormal = normalize( mix( bentNormal, normal, pow2( pow2( 1.0 - anisotropy * ( 1.0 - roughness ) ) ) ) );
				return getIBLRadiance( viewDir, bentNormal, roughness );
			#else
				return vec3( 0.0 );
			#endif
		}
	#endif
#endif`,T2=`ToonMaterial material;
material.diffuseColor = diffuseColor.rgb;`,w2=`varying vec3 vViewPosition;
struct ToonMaterial {
	vec3 diffuseColor;
};
void RE_Direct_Toon( const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in ToonMaterial material, inout ReflectedLight reflectedLight ) {
	vec3 irradiance = getGradientIrradiance( geometryNormal, directLight.direction ) * directLight.color;
	reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
void RE_IndirectDiffuse_Toon( const in vec3 irradiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in ToonMaterial material, inout ReflectedLight reflectedLight ) {
	reflectedLight.indirectDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
#define RE_Direct				RE_Direct_Toon
#define RE_IndirectDiffuse		RE_IndirectDiffuse_Toon`,A2=`BlinnPhongMaterial material;
material.diffuseColor = diffuseColor.rgb;
material.specularColor = specular;
material.specularShininess = shininess;
material.specularStrength = specularStrength;`,C2=`varying vec3 vViewPosition;
struct BlinnPhongMaterial {
	vec3 diffuseColor;
	vec3 specularColor;
	float specularShininess;
	float specularStrength;
};
void RE_Direct_BlinnPhong( const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in BlinnPhongMaterial material, inout ReflectedLight reflectedLight ) {
	float dotNL = saturate( dot( geometryNormal, directLight.direction ) );
	vec3 irradiance = dotNL * directLight.color;
	reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
	reflectedLight.directSpecular += irradiance * BRDF_BlinnPhong( directLight.direction, geometryViewDir, geometryNormal, material.specularColor, material.specularShininess ) * material.specularStrength;
}
void RE_IndirectDiffuse_BlinnPhong( const in vec3 irradiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in BlinnPhongMaterial material, inout ReflectedLight reflectedLight ) {
	reflectedLight.indirectDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
#define RE_Direct				RE_Direct_BlinnPhong
#define RE_IndirectDiffuse		RE_IndirectDiffuse_BlinnPhong`,R2=`PhysicalMaterial material;
material.diffuseColor = diffuseColor.rgb * ( 1.0 - metalnessFactor );
vec3 dxy = max( abs( dFdx( nonPerturbedNormal ) ), abs( dFdy( nonPerturbedNormal ) ) );
float geometryRoughness = max( max( dxy.x, dxy.y ), dxy.z );
material.roughness = max( roughnessFactor, 0.0525 );material.roughness += geometryRoughness;
material.roughness = min( material.roughness, 1.0 );
#ifdef IOR
	material.ior = ior;
	#ifdef USE_SPECULAR
		float specularIntensityFactor = specularIntensity;
		vec3 specularColorFactor = specularColor;
		#ifdef USE_SPECULAR_COLORMAP
			specularColorFactor *= texture2D( specularColorMap, vSpecularColorMapUv ).rgb;
		#endif
		#ifdef USE_SPECULAR_INTENSITYMAP
			specularIntensityFactor *= texture2D( specularIntensityMap, vSpecularIntensityMapUv ).a;
		#endif
		material.specularF90 = mix( specularIntensityFactor, 1.0, metalnessFactor );
	#else
		float specularIntensityFactor = 1.0;
		vec3 specularColorFactor = vec3( 1.0 );
		material.specularF90 = 1.0;
	#endif
	material.specularColor = mix( min( pow2( ( material.ior - 1.0 ) / ( material.ior + 1.0 ) ) * specularColorFactor, vec3( 1.0 ) ) * specularIntensityFactor, diffuseColor.rgb, metalnessFactor );
#else
	material.specularColor = mix( vec3( 0.04 ), diffuseColor.rgb, metalnessFactor );
	material.specularF90 = 1.0;
#endif
#ifdef USE_CLEARCOAT
	material.clearcoat = clearcoat;
	material.clearcoatRoughness = clearcoatRoughness;
	material.clearcoatF0 = vec3( 0.04 );
	material.clearcoatF90 = 1.0;
	#ifdef USE_CLEARCOATMAP
		material.clearcoat *= texture2D( clearcoatMap, vClearcoatMapUv ).x;
	#endif
	#ifdef USE_CLEARCOAT_ROUGHNESSMAP
		material.clearcoatRoughness *= texture2D( clearcoatRoughnessMap, vClearcoatRoughnessMapUv ).y;
	#endif
	material.clearcoat = saturate( material.clearcoat );	material.clearcoatRoughness = max( material.clearcoatRoughness, 0.0525 );
	material.clearcoatRoughness += geometryRoughness;
	material.clearcoatRoughness = min( material.clearcoatRoughness, 1.0 );
#endif
#ifdef USE_DISPERSION
	material.dispersion = dispersion;
#endif
#ifdef USE_IRIDESCENCE
	material.iridescence = iridescence;
	material.iridescenceIOR = iridescenceIOR;
	#ifdef USE_IRIDESCENCEMAP
		material.iridescence *= texture2D( iridescenceMap, vIridescenceMapUv ).r;
	#endif
	#ifdef USE_IRIDESCENCE_THICKNESSMAP
		material.iridescenceThickness = (iridescenceThicknessMaximum - iridescenceThicknessMinimum) * texture2D( iridescenceThicknessMap, vIridescenceThicknessMapUv ).g + iridescenceThicknessMinimum;
	#else
		material.iridescenceThickness = iridescenceThicknessMaximum;
	#endif
#endif
#ifdef USE_SHEEN
	material.sheenColor = sheenColor;
	#ifdef USE_SHEEN_COLORMAP
		material.sheenColor *= texture2D( sheenColorMap, vSheenColorMapUv ).rgb;
	#endif
	material.sheenRoughness = clamp( sheenRoughness, 0.07, 1.0 );
	#ifdef USE_SHEEN_ROUGHNESSMAP
		material.sheenRoughness *= texture2D( sheenRoughnessMap, vSheenRoughnessMapUv ).a;
	#endif
#endif
#ifdef USE_ANISOTROPY
	#ifdef USE_ANISOTROPYMAP
		mat2 anisotropyMat = mat2( anisotropyVector.x, anisotropyVector.y, - anisotropyVector.y, anisotropyVector.x );
		vec3 anisotropyPolar = texture2D( anisotropyMap, vAnisotropyMapUv ).rgb;
		vec2 anisotropyV = anisotropyMat * normalize( 2.0 * anisotropyPolar.rg - vec2( 1.0 ) ) * anisotropyPolar.b;
	#else
		vec2 anisotropyV = anisotropyVector;
	#endif
	material.anisotropy = length( anisotropyV );
	if( material.anisotropy == 0.0 ) {
		anisotropyV = vec2( 1.0, 0.0 );
	} else {
		anisotropyV /= material.anisotropy;
		material.anisotropy = saturate( material.anisotropy );
	}
	material.alphaT = mix( pow2( material.roughness ), 1.0, pow2( material.anisotropy ) );
	material.anisotropyT = tbn[ 0 ] * anisotropyV.x + tbn[ 1 ] * anisotropyV.y;
	material.anisotropyB = tbn[ 1 ] * anisotropyV.x - tbn[ 0 ] * anisotropyV.y;
#endif`,I2=`struct PhysicalMaterial {
	vec3 diffuseColor;
	float roughness;
	vec3 specularColor;
	float specularF90;
	float dispersion;
	#ifdef USE_CLEARCOAT
		float clearcoat;
		float clearcoatRoughness;
		vec3 clearcoatF0;
		float clearcoatF90;
	#endif
	#ifdef USE_IRIDESCENCE
		float iridescence;
		float iridescenceIOR;
		float iridescenceThickness;
		vec3 iridescenceFresnel;
		vec3 iridescenceF0;
	#endif
	#ifdef USE_SHEEN
		vec3 sheenColor;
		float sheenRoughness;
	#endif
	#ifdef IOR
		float ior;
	#endif
	#ifdef USE_TRANSMISSION
		float transmission;
		float transmissionAlpha;
		float thickness;
		float attenuationDistance;
		vec3 attenuationColor;
	#endif
	#ifdef USE_ANISOTROPY
		float anisotropy;
		float alphaT;
		vec3 anisotropyT;
		vec3 anisotropyB;
	#endif
};
vec3 clearcoatSpecularDirect = vec3( 0.0 );
vec3 clearcoatSpecularIndirect = vec3( 0.0 );
vec3 sheenSpecularDirect = vec3( 0.0 );
vec3 sheenSpecularIndirect = vec3(0.0 );
vec3 Schlick_to_F0( const in vec3 f, const in float f90, const in float dotVH ) {
    float x = clamp( 1.0 - dotVH, 0.0, 1.0 );
    float x2 = x * x;
    float x5 = clamp( x * x2 * x2, 0.0, 0.9999 );
    return ( f - vec3( f90 ) * x5 ) / ( 1.0 - x5 );
}
float V_GGX_SmithCorrelated( const in float alpha, const in float dotNL, const in float dotNV ) {
	float a2 = pow2( alpha );
	float gv = dotNL * sqrt( a2 + ( 1.0 - a2 ) * pow2( dotNV ) );
	float gl = dotNV * sqrt( a2 + ( 1.0 - a2 ) * pow2( dotNL ) );
	return 0.5 / max( gv + gl, EPSILON );
}
float D_GGX( const in float alpha, const in float dotNH ) {
	float a2 = pow2( alpha );
	float denom = pow2( dotNH ) * ( a2 - 1.0 ) + 1.0;
	return RECIPROCAL_PI * a2 / pow2( denom );
}
#ifdef USE_ANISOTROPY
	float V_GGX_SmithCorrelated_Anisotropic( const in float alphaT, const in float alphaB, const in float dotTV, const in float dotBV, const in float dotTL, const in float dotBL, const in float dotNV, const in float dotNL ) {
		float gv = dotNL * length( vec3( alphaT * dotTV, alphaB * dotBV, dotNV ) );
		float gl = dotNV * length( vec3( alphaT * dotTL, alphaB * dotBL, dotNL ) );
		float v = 0.5 / ( gv + gl );
		return saturate(v);
	}
	float D_GGX_Anisotropic( const in float alphaT, const in float alphaB, const in float dotNH, const in float dotTH, const in float dotBH ) {
		float a2 = alphaT * alphaB;
		highp vec3 v = vec3( alphaB * dotTH, alphaT * dotBH, a2 * dotNH );
		highp float v2 = dot( v, v );
		float w2 = a2 / v2;
		return RECIPROCAL_PI * a2 * pow2 ( w2 );
	}
#endif
#ifdef USE_CLEARCOAT
	vec3 BRDF_GGX_Clearcoat( const in vec3 lightDir, const in vec3 viewDir, const in vec3 normal, const in PhysicalMaterial material) {
		vec3 f0 = material.clearcoatF0;
		float f90 = material.clearcoatF90;
		float roughness = material.clearcoatRoughness;
		float alpha = pow2( roughness );
		vec3 halfDir = normalize( lightDir + viewDir );
		float dotNL = saturate( dot( normal, lightDir ) );
		float dotNV = saturate( dot( normal, viewDir ) );
		float dotNH = saturate( dot( normal, halfDir ) );
		float dotVH = saturate( dot( viewDir, halfDir ) );
		vec3 F = F_Schlick( f0, f90, dotVH );
		float V = V_GGX_SmithCorrelated( alpha, dotNL, dotNV );
		float D = D_GGX( alpha, dotNH );
		return F * ( V * D );
	}
#endif
vec3 BRDF_GGX( const in vec3 lightDir, const in vec3 viewDir, const in vec3 normal, const in PhysicalMaterial material ) {
	vec3 f0 = material.specularColor;
	float f90 = material.specularF90;
	float roughness = material.roughness;
	float alpha = pow2( roughness );
	vec3 halfDir = normalize( lightDir + viewDir );
	float dotNL = saturate( dot( normal, lightDir ) );
	float dotNV = saturate( dot( normal, viewDir ) );
	float dotNH = saturate( dot( normal, halfDir ) );
	float dotVH = saturate( dot( viewDir, halfDir ) );
	vec3 F = F_Schlick( f0, f90, dotVH );
	#ifdef USE_IRIDESCENCE
		F = mix( F, material.iridescenceFresnel, material.iridescence );
	#endif
	#ifdef USE_ANISOTROPY
		float dotTL = dot( material.anisotropyT, lightDir );
		float dotTV = dot( material.anisotropyT, viewDir );
		float dotTH = dot( material.anisotropyT, halfDir );
		float dotBL = dot( material.anisotropyB, lightDir );
		float dotBV = dot( material.anisotropyB, viewDir );
		float dotBH = dot( material.anisotropyB, halfDir );
		float V = V_GGX_SmithCorrelated_Anisotropic( material.alphaT, alpha, dotTV, dotBV, dotTL, dotBL, dotNV, dotNL );
		float D = D_GGX_Anisotropic( material.alphaT, alpha, dotNH, dotTH, dotBH );
	#else
		float V = V_GGX_SmithCorrelated( alpha, dotNL, dotNV );
		float D = D_GGX( alpha, dotNH );
	#endif
	return F * ( V * D );
}
vec2 LTC_Uv( const in vec3 N, const in vec3 V, const in float roughness ) {
	const float LUT_SIZE = 64.0;
	const float LUT_SCALE = ( LUT_SIZE - 1.0 ) / LUT_SIZE;
	const float LUT_BIAS = 0.5 / LUT_SIZE;
	float dotNV = saturate( dot( N, V ) );
	vec2 uv = vec2( roughness, sqrt( 1.0 - dotNV ) );
	uv = uv * LUT_SCALE + LUT_BIAS;
	return uv;
}
float LTC_ClippedSphereFormFactor( const in vec3 f ) {
	float l = length( f );
	return max( ( l * l + f.z ) / ( l + 1.0 ), 0.0 );
}
vec3 LTC_EdgeVectorFormFactor( const in vec3 v1, const in vec3 v2 ) {
	float x = dot( v1, v2 );
	float y = abs( x );
	float a = 0.8543985 + ( 0.4965155 + 0.0145206 * y ) * y;
	float b = 3.4175940 + ( 4.1616724 + y ) * y;
	float v = a / b;
	float theta_sintheta = ( x > 0.0 ) ? v : 0.5 * inversesqrt( max( 1.0 - x * x, 1e-7 ) ) - v;
	return cross( v1, v2 ) * theta_sintheta;
}
vec3 LTC_Evaluate( const in vec3 N, const in vec3 V, const in vec3 P, const in mat3 mInv, const in vec3 rectCoords[ 4 ] ) {
	vec3 v1 = rectCoords[ 1 ] - rectCoords[ 0 ];
	vec3 v2 = rectCoords[ 3 ] - rectCoords[ 0 ];
	vec3 lightNormal = cross( v1, v2 );
	if( dot( lightNormal, P - rectCoords[ 0 ] ) < 0.0 ) return vec3( 0.0 );
	vec3 T1, T2;
	T1 = normalize( V - N * dot( V, N ) );
	T2 = - cross( N, T1 );
	mat3 mat = mInv * transposeMat3( mat3( T1, T2, N ) );
	vec3 coords[ 4 ];
	coords[ 0 ] = mat * ( rectCoords[ 0 ] - P );
	coords[ 1 ] = mat * ( rectCoords[ 1 ] - P );
	coords[ 2 ] = mat * ( rectCoords[ 2 ] - P );
	coords[ 3 ] = mat * ( rectCoords[ 3 ] - P );
	coords[ 0 ] = normalize( coords[ 0 ] );
	coords[ 1 ] = normalize( coords[ 1 ] );
	coords[ 2 ] = normalize( coords[ 2 ] );
	coords[ 3 ] = normalize( coords[ 3 ] );
	vec3 vectorFormFactor = vec3( 0.0 );
	vectorFormFactor += LTC_EdgeVectorFormFactor( coords[ 0 ], coords[ 1 ] );
	vectorFormFactor += LTC_EdgeVectorFormFactor( coords[ 1 ], coords[ 2 ] );
	vectorFormFactor += LTC_EdgeVectorFormFactor( coords[ 2 ], coords[ 3 ] );
	vectorFormFactor += LTC_EdgeVectorFormFactor( coords[ 3 ], coords[ 0 ] );
	float result = LTC_ClippedSphereFormFactor( vectorFormFactor );
	return vec3( result );
}
#if defined( USE_SHEEN )
float D_Charlie( float roughness, float dotNH ) {
	float alpha = pow2( roughness );
	float invAlpha = 1.0 / alpha;
	float cos2h = dotNH * dotNH;
	float sin2h = max( 1.0 - cos2h, 0.0078125 );
	return ( 2.0 + invAlpha ) * pow( sin2h, invAlpha * 0.5 ) / ( 2.0 * PI );
}
float V_Neubelt( float dotNV, float dotNL ) {
	return saturate( 1.0 / ( 4.0 * ( dotNL + dotNV - dotNL * dotNV ) ) );
}
vec3 BRDF_Sheen( const in vec3 lightDir, const in vec3 viewDir, const in vec3 normal, vec3 sheenColor, const in float sheenRoughness ) {
	vec3 halfDir = normalize( lightDir + viewDir );
	float dotNL = saturate( dot( normal, lightDir ) );
	float dotNV = saturate( dot( normal, viewDir ) );
	float dotNH = saturate( dot( normal, halfDir ) );
	float D = D_Charlie( sheenRoughness, dotNH );
	float V = V_Neubelt( dotNV, dotNL );
	return sheenColor * ( D * V );
}
#endif
float IBLSheenBRDF( const in vec3 normal, const in vec3 viewDir, const in float roughness ) {
	float dotNV = saturate( dot( normal, viewDir ) );
	float r2 = roughness * roughness;
	float a = roughness < 0.25 ? -339.2 * r2 + 161.4 * roughness - 25.9 : -8.48 * r2 + 14.3 * roughness - 9.95;
	float b = roughness < 0.25 ? 44.0 * r2 - 23.7 * roughness + 3.26 : 1.97 * r2 - 3.27 * roughness + 0.72;
	float DG = exp( a * dotNV + b ) + ( roughness < 0.25 ? 0.0 : 0.1 * ( roughness - 0.25 ) );
	return saturate( DG * RECIPROCAL_PI );
}
vec2 DFGApprox( const in vec3 normal, const in vec3 viewDir, const in float roughness ) {
	float dotNV = saturate( dot( normal, viewDir ) );
	const vec4 c0 = vec4( - 1, - 0.0275, - 0.572, 0.022 );
	const vec4 c1 = vec4( 1, 0.0425, 1.04, - 0.04 );
	vec4 r = roughness * c0 + c1;
	float a004 = min( r.x * r.x, exp2( - 9.28 * dotNV ) ) * r.x + r.y;
	vec2 fab = vec2( - 1.04, 1.04 ) * a004 + r.zw;
	return fab;
}
vec3 EnvironmentBRDF( const in vec3 normal, const in vec3 viewDir, const in vec3 specularColor, const in float specularF90, const in float roughness ) {
	vec2 fab = DFGApprox( normal, viewDir, roughness );
	return specularColor * fab.x + specularF90 * fab.y;
}
#ifdef USE_IRIDESCENCE
void computeMultiscatteringIridescence( const in vec3 normal, const in vec3 viewDir, const in vec3 specularColor, const in float specularF90, const in float iridescence, const in vec3 iridescenceF0, const in float roughness, inout vec3 singleScatter, inout vec3 multiScatter ) {
#else
void computeMultiscattering( const in vec3 normal, const in vec3 viewDir, const in vec3 specularColor, const in float specularF90, const in float roughness, inout vec3 singleScatter, inout vec3 multiScatter ) {
#endif
	vec2 fab = DFGApprox( normal, viewDir, roughness );
	#ifdef USE_IRIDESCENCE
		vec3 Fr = mix( specularColor, iridescenceF0, iridescence );
	#else
		vec3 Fr = specularColor;
	#endif
	vec3 FssEss = Fr * fab.x + specularF90 * fab.y;
	float Ess = fab.x + fab.y;
	float Ems = 1.0 - Ess;
	vec3 Favg = Fr + ( 1.0 - Fr ) * 0.047619;	vec3 Fms = FssEss * Favg / ( 1.0 - Ems * Favg );
	singleScatter += FssEss;
	multiScatter += Fms * Ems;
}
#if NUM_RECT_AREA_LIGHTS > 0
	void RE_Direct_RectArea_Physical( const in RectAreaLight rectAreaLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material, inout ReflectedLight reflectedLight ) {
		vec3 normal = geometryNormal;
		vec3 viewDir = geometryViewDir;
		vec3 position = geometryPosition;
		vec3 lightPos = rectAreaLight.position;
		vec3 halfWidth = rectAreaLight.halfWidth;
		vec3 halfHeight = rectAreaLight.halfHeight;
		vec3 lightColor = rectAreaLight.color;
		float roughness = material.roughness;
		vec3 rectCoords[ 4 ];
		rectCoords[ 0 ] = lightPos + halfWidth - halfHeight;		rectCoords[ 1 ] = lightPos - halfWidth - halfHeight;
		rectCoords[ 2 ] = lightPos - halfWidth + halfHeight;
		rectCoords[ 3 ] = lightPos + halfWidth + halfHeight;
		vec2 uv = LTC_Uv( normal, viewDir, roughness );
		vec4 t1 = texture2D( ltc_1, uv );
		vec4 t2 = texture2D( ltc_2, uv );
		mat3 mInv = mat3(
			vec3( t1.x, 0, t1.y ),
			vec3(    0, 1,    0 ),
			vec3( t1.z, 0, t1.w )
		);
		vec3 fresnel = ( material.specularColor * t2.x + ( vec3( 1.0 ) - material.specularColor ) * t2.y );
		reflectedLight.directSpecular += lightColor * fresnel * LTC_Evaluate( normal, viewDir, position, mInv, rectCoords );
		reflectedLight.directDiffuse += lightColor * material.diffuseColor * LTC_Evaluate( normal, viewDir, position, mat3( 1.0 ), rectCoords );
	}
#endif
void RE_Direct_Physical( const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material, inout ReflectedLight reflectedLight ) {
	float dotNL = saturate( dot( geometryNormal, directLight.direction ) );
	vec3 irradiance = dotNL * directLight.color;
	#ifdef USE_CLEARCOAT
		float dotNLcc = saturate( dot( geometryClearcoatNormal, directLight.direction ) );
		vec3 ccIrradiance = dotNLcc * directLight.color;
		clearcoatSpecularDirect += ccIrradiance * BRDF_GGX_Clearcoat( directLight.direction, geometryViewDir, geometryClearcoatNormal, material );
	#endif
	#ifdef USE_SHEEN
		sheenSpecularDirect += irradiance * BRDF_Sheen( directLight.direction, geometryViewDir, geometryNormal, material.sheenColor, material.sheenRoughness );
	#endif
	reflectedLight.directSpecular += irradiance * BRDF_GGX( directLight.direction, geometryViewDir, geometryNormal, material );
	reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
void RE_IndirectDiffuse_Physical( const in vec3 irradiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material, inout ReflectedLight reflectedLight ) {
	reflectedLight.indirectDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
void RE_IndirectSpecular_Physical( const in vec3 radiance, const in vec3 irradiance, const in vec3 clearcoatRadiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material, inout ReflectedLight reflectedLight) {
	#ifdef USE_CLEARCOAT
		clearcoatSpecularIndirect += clearcoatRadiance * EnvironmentBRDF( geometryClearcoatNormal, geometryViewDir, material.clearcoatF0, material.clearcoatF90, material.clearcoatRoughness );
	#endif
	#ifdef USE_SHEEN
		sheenSpecularIndirect += irradiance * material.sheenColor * IBLSheenBRDF( geometryNormal, geometryViewDir, material.sheenRoughness );
	#endif
	vec3 singleScattering = vec3( 0.0 );
	vec3 multiScattering = vec3( 0.0 );
	vec3 cosineWeightedIrradiance = irradiance * RECIPROCAL_PI;
	#ifdef USE_IRIDESCENCE
		computeMultiscatteringIridescence( geometryNormal, geometryViewDir, material.specularColor, material.specularF90, material.iridescence, material.iridescenceFresnel, material.roughness, singleScattering, multiScattering );
	#else
		computeMultiscattering( geometryNormal, geometryViewDir, material.specularColor, material.specularF90, material.roughness, singleScattering, multiScattering );
	#endif
	vec3 totalScattering = singleScattering + multiScattering;
	vec3 diffuse = material.diffuseColor * ( 1.0 - max( max( totalScattering.r, totalScattering.g ), totalScattering.b ) );
	reflectedLight.indirectSpecular += radiance * singleScattering;
	reflectedLight.indirectSpecular += multiScattering * cosineWeightedIrradiance;
	reflectedLight.indirectDiffuse += diffuse * cosineWeightedIrradiance;
}
#define RE_Direct				RE_Direct_Physical
#define RE_Direct_RectArea		RE_Direct_RectArea_Physical
#define RE_IndirectDiffuse		RE_IndirectDiffuse_Physical
#define RE_IndirectSpecular		RE_IndirectSpecular_Physical
float computeSpecularOcclusion( const in float dotNV, const in float ambientOcclusion, const in float roughness ) {
	return saturate( pow( dotNV + ambientOcclusion, exp2( - 16.0 * roughness - 1.0 ) ) - 1.0 + ambientOcclusion );
}`,P2=`
vec3 geometryPosition = - vViewPosition;
vec3 geometryNormal = normal;
vec3 geometryViewDir = ( isOrthographic ) ? vec3( 0, 0, 1 ) : normalize( vViewPosition );
vec3 geometryClearcoatNormal = vec3( 0.0 );
#ifdef USE_CLEARCOAT
	geometryClearcoatNormal = clearcoatNormal;
#endif
#ifdef USE_IRIDESCENCE
	float dotNVi = saturate( dot( normal, geometryViewDir ) );
	if ( material.iridescenceThickness == 0.0 ) {
		material.iridescence = 0.0;
	} else {
		material.iridescence = saturate( material.iridescence );
	}
	if ( material.iridescence > 0.0 ) {
		material.iridescenceFresnel = evalIridescence( 1.0, material.iridescenceIOR, dotNVi, material.iridescenceThickness, material.specularColor );
		material.iridescenceF0 = Schlick_to_F0( material.iridescenceFresnel, 1.0, dotNVi );
	}
#endif
IncidentLight directLight;
#if ( NUM_POINT_LIGHTS > 0 ) && defined( RE_Direct )
	PointLight pointLight;
	#if defined( USE_SHADOWMAP ) && NUM_POINT_LIGHT_SHADOWS > 0
	PointLightShadow pointLightShadow;
	#endif
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_POINT_LIGHTS; i ++ ) {
		pointLight = pointLights[ i ];
		getPointLightInfo( pointLight, geometryPosition, directLight );
		#if defined( USE_SHADOWMAP ) && ( UNROLLED_LOOP_INDEX < NUM_POINT_LIGHT_SHADOWS )
		pointLightShadow = pointLightShadows[ i ];
		directLight.color *= ( directLight.visible && receiveShadow ) ? getPointShadow( pointShadowMap[ i ], pointLightShadow.shadowMapSize, pointLightShadow.shadowIntensity, pointLightShadow.shadowBias, pointLightShadow.shadowRadius, vPointShadowCoord[ i ], pointLightShadow.shadowCameraNear, pointLightShadow.shadowCameraFar ) : 1.0;
		#endif
		RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
	}
	#pragma unroll_loop_end
#endif
#if ( NUM_SPOT_LIGHTS > 0 ) && defined( RE_Direct )
	SpotLight spotLight;
	vec4 spotColor;
	vec3 spotLightCoord;
	bool inSpotLightMap;
	#if defined( USE_SHADOWMAP ) && NUM_SPOT_LIGHT_SHADOWS > 0
	SpotLightShadow spotLightShadow;
	#endif
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_SPOT_LIGHTS; i ++ ) {
		spotLight = spotLights[ i ];
		getSpotLightInfo( spotLight, geometryPosition, directLight );
		#if ( UNROLLED_LOOP_INDEX < NUM_SPOT_LIGHT_SHADOWS_WITH_MAPS )
		#define SPOT_LIGHT_MAP_INDEX UNROLLED_LOOP_INDEX
		#elif ( UNROLLED_LOOP_INDEX < NUM_SPOT_LIGHT_SHADOWS )
		#define SPOT_LIGHT_MAP_INDEX NUM_SPOT_LIGHT_MAPS
		#else
		#define SPOT_LIGHT_MAP_INDEX ( UNROLLED_LOOP_INDEX - NUM_SPOT_LIGHT_SHADOWS + NUM_SPOT_LIGHT_SHADOWS_WITH_MAPS )
		#endif
		#if ( SPOT_LIGHT_MAP_INDEX < NUM_SPOT_LIGHT_MAPS )
			spotLightCoord = vSpotLightCoord[ i ].xyz / vSpotLightCoord[ i ].w;
			inSpotLightMap = all( lessThan( abs( spotLightCoord * 2. - 1. ), vec3( 1.0 ) ) );
			spotColor = texture2D( spotLightMap[ SPOT_LIGHT_MAP_INDEX ], spotLightCoord.xy );
			directLight.color = inSpotLightMap ? directLight.color * spotColor.rgb : directLight.color;
		#endif
		#undef SPOT_LIGHT_MAP_INDEX
		#if defined( USE_SHADOWMAP ) && ( UNROLLED_LOOP_INDEX < NUM_SPOT_LIGHT_SHADOWS )
		spotLightShadow = spotLightShadows[ i ];
		directLight.color *= ( directLight.visible && receiveShadow ) ? getShadow( spotShadowMap[ i ], spotLightShadow.shadowMapSize, spotLightShadow.shadowIntensity, spotLightShadow.shadowBias, spotLightShadow.shadowRadius, vSpotLightCoord[ i ] ) : 1.0;
		#endif
		RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
	}
	#pragma unroll_loop_end
#endif
#if ( NUM_DIR_LIGHTS > 0 ) && defined( RE_Direct )
	DirectionalLight directionalLight;
	#if defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS > 0
	DirectionalLightShadow directionalLightShadow;
	#endif
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_DIR_LIGHTS; i ++ ) {
		directionalLight = directionalLights[ i ];
		getDirectionalLightInfo( directionalLight, directLight );
		#if defined( USE_SHADOWMAP ) && ( UNROLLED_LOOP_INDEX < NUM_DIR_LIGHT_SHADOWS )
		directionalLightShadow = directionalLightShadows[ i ];
		directLight.color *= ( directLight.visible && receiveShadow ) ? getShadow( directionalShadowMap[ i ], directionalLightShadow.shadowMapSize, directionalLightShadow.shadowIntensity, directionalLightShadow.shadowBias, directionalLightShadow.shadowRadius, vDirectionalShadowCoord[ i ] ) : 1.0;
		#endif
		RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
	}
	#pragma unroll_loop_end
#endif
#if ( NUM_RECT_AREA_LIGHTS > 0 ) && defined( RE_Direct_RectArea )
	RectAreaLight rectAreaLight;
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_RECT_AREA_LIGHTS; i ++ ) {
		rectAreaLight = rectAreaLights[ i ];
		RE_Direct_RectArea( rectAreaLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
	}
	#pragma unroll_loop_end
#endif
#if defined( RE_IndirectDiffuse )
	vec3 iblIrradiance = vec3( 0.0 );
	vec3 irradiance = getAmbientLightIrradiance( ambientLightColor );
	#if defined( USE_LIGHT_PROBES )
		irradiance += getLightProbeIrradiance( lightProbe, geometryNormal );
	#endif
	#if ( NUM_HEMI_LIGHTS > 0 )
		#pragma unroll_loop_start
		for ( int i = 0; i < NUM_HEMI_LIGHTS; i ++ ) {
			irradiance += getHemisphereLightIrradiance( hemisphereLights[ i ], geometryNormal );
		}
		#pragma unroll_loop_end
	#endif
#endif
#if defined( RE_IndirectSpecular )
	vec3 radiance = vec3( 0.0 );
	vec3 clearcoatRadiance = vec3( 0.0 );
#endif`,D2=`#if defined( RE_IndirectDiffuse )
	#ifdef USE_LIGHTMAP
		vec4 lightMapTexel = texture2D( lightMap, vLightMapUv );
		vec3 lightMapIrradiance = lightMapTexel.rgb * lightMapIntensity;
		irradiance += lightMapIrradiance;
	#endif
	#if defined( USE_ENVMAP ) && defined( STANDARD ) && defined( ENVMAP_TYPE_CUBE_UV )
		iblIrradiance += getIBLIrradiance( geometryNormal );
	#endif
#endif
#if defined( USE_ENVMAP ) && defined( RE_IndirectSpecular )
	#ifdef USE_ANISOTROPY
		radiance += getIBLAnisotropyRadiance( geometryViewDir, geometryNormal, material.roughness, material.anisotropyB, material.anisotropy );
	#else
		radiance += getIBLRadiance( geometryViewDir, geometryNormal, material.roughness );
	#endif
	#ifdef USE_CLEARCOAT
		clearcoatRadiance += getIBLRadiance( geometryViewDir, geometryClearcoatNormal, material.clearcoatRoughness );
	#endif
#endif`,L2=`#if defined( RE_IndirectDiffuse )
	RE_IndirectDiffuse( irradiance, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
#endif
#if defined( RE_IndirectSpecular )
	RE_IndirectSpecular( radiance, iblIrradiance, clearcoatRadiance, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
#endif`,U2=`#if defined( USE_LOGARITHMIC_DEPTH_BUFFER )
	gl_FragDepth = vIsPerspective == 0.0 ? gl_FragCoord.z : log2( vFragDepth ) * logDepthBufFC * 0.5;
#endif`,N2=`#if defined( USE_LOGARITHMIC_DEPTH_BUFFER )
	uniform float logDepthBufFC;
	varying float vFragDepth;
	varying float vIsPerspective;
#endif`,F2=`#ifdef USE_LOGARITHMIC_DEPTH_BUFFER
	varying float vFragDepth;
	varying float vIsPerspective;
#endif`,O2=`#ifdef USE_LOGARITHMIC_DEPTH_BUFFER
	vFragDepth = 1.0 + gl_Position.w;
	vIsPerspective = float( isPerspectiveMatrix( projectionMatrix ) );
#endif`,B2=`#ifdef USE_MAP
	vec4 sampledDiffuseColor = texture2D( map, vMapUv );
	#ifdef DECODE_VIDEO_TEXTURE
		sampledDiffuseColor = sRGBTransferEOTF( sampledDiffuseColor );
	#endif
	diffuseColor *= sampledDiffuseColor;
#endif`,z2=`#ifdef USE_MAP
	uniform sampler2D map;
#endif`,k2=`#if defined( USE_MAP ) || defined( USE_ALPHAMAP )
	#if defined( USE_POINTS_UV )
		vec2 uv = vUv;
	#else
		vec2 uv = ( uvTransform * vec3( gl_PointCoord.x, 1.0 - gl_PointCoord.y, 1 ) ).xy;
	#endif
#endif
#ifdef USE_MAP
	diffuseColor *= texture2D( map, uv );
#endif
#ifdef USE_ALPHAMAP
	diffuseColor.a *= texture2D( alphaMap, uv ).g;
#endif`,V2=`#if defined( USE_POINTS_UV )
	varying vec2 vUv;
#else
	#if defined( USE_MAP ) || defined( USE_ALPHAMAP )
		uniform mat3 uvTransform;
	#endif
#endif
#ifdef USE_MAP
	uniform sampler2D map;
#endif
#ifdef USE_ALPHAMAP
	uniform sampler2D alphaMap;
#endif`,H2=`float metalnessFactor = metalness;
#ifdef USE_METALNESSMAP
	vec4 texelMetalness = texture2D( metalnessMap, vMetalnessMapUv );
	metalnessFactor *= texelMetalness.b;
#endif`,G2=`#ifdef USE_METALNESSMAP
	uniform sampler2D metalnessMap;
#endif`,W2=`#ifdef USE_INSTANCING_MORPH
	float morphTargetInfluences[ MORPHTARGETS_COUNT ];
	float morphTargetBaseInfluence = texelFetch( morphTexture, ivec2( 0, gl_InstanceID ), 0 ).r;
	for ( int i = 0; i < MORPHTARGETS_COUNT; i ++ ) {
		morphTargetInfluences[i] =  texelFetch( morphTexture, ivec2( i + 1, gl_InstanceID ), 0 ).r;
	}
#endif`,X2=`#if defined( USE_MORPHCOLORS )
	vColor *= morphTargetBaseInfluence;
	for ( int i = 0; i < MORPHTARGETS_COUNT; i ++ ) {
		#if defined( USE_COLOR_ALPHA )
			if ( morphTargetInfluences[ i ] != 0.0 ) vColor += getMorph( gl_VertexID, i, 2 ) * morphTargetInfluences[ i ];
		#elif defined( USE_COLOR )
			if ( morphTargetInfluences[ i ] != 0.0 ) vColor += getMorph( gl_VertexID, i, 2 ).rgb * morphTargetInfluences[ i ];
		#endif
	}
#endif`,q2=`#ifdef USE_MORPHNORMALS
	objectNormal *= morphTargetBaseInfluence;
	for ( int i = 0; i < MORPHTARGETS_COUNT; i ++ ) {
		if ( morphTargetInfluences[ i ] != 0.0 ) objectNormal += getMorph( gl_VertexID, i, 1 ).xyz * morphTargetInfluences[ i ];
	}
#endif`,Y2=`#ifdef USE_MORPHTARGETS
	#ifndef USE_INSTANCING_MORPH
		uniform float morphTargetBaseInfluence;
		uniform float morphTargetInfluences[ MORPHTARGETS_COUNT ];
	#endif
	uniform sampler2DArray morphTargetsTexture;
	uniform ivec2 morphTargetsTextureSize;
	vec4 getMorph( const in int vertexIndex, const in int morphTargetIndex, const in int offset ) {
		int texelIndex = vertexIndex * MORPHTARGETS_TEXTURE_STRIDE + offset;
		int y = texelIndex / morphTargetsTextureSize.x;
		int x = texelIndex - y * morphTargetsTextureSize.x;
		ivec3 morphUV = ivec3( x, y, morphTargetIndex );
		return texelFetch( morphTargetsTexture, morphUV, 0 );
	}
#endif`,Z2=`#ifdef USE_MORPHTARGETS
	transformed *= morphTargetBaseInfluence;
	for ( int i = 0; i < MORPHTARGETS_COUNT; i ++ ) {
		if ( morphTargetInfluences[ i ] != 0.0 ) transformed += getMorph( gl_VertexID, i, 0 ).xyz * morphTargetInfluences[ i ];
	}
#endif`,J2=`float faceDirection = gl_FrontFacing ? 1.0 : - 1.0;
#ifdef FLAT_SHADED
	vec3 fdx = dFdx( vViewPosition );
	vec3 fdy = dFdy( vViewPosition );
	vec3 normal = normalize( cross( fdx, fdy ) );
#else
	vec3 normal = normalize( vNormal );
	#ifdef DOUBLE_SIDED
		normal *= faceDirection;
	#endif
#endif
#if defined( USE_NORMALMAP_TANGENTSPACE ) || defined( USE_CLEARCOAT_NORMALMAP ) || defined( USE_ANISOTROPY )
	#ifdef USE_TANGENT
		mat3 tbn = mat3( normalize( vTangent ), normalize( vBitangent ), normal );
	#else
		mat3 tbn = getTangentFrame( - vViewPosition, normal,
		#if defined( USE_NORMALMAP )
			vNormalMapUv
		#elif defined( USE_CLEARCOAT_NORMALMAP )
			vClearcoatNormalMapUv
		#else
			vUv
		#endif
		);
	#endif
	#if defined( DOUBLE_SIDED ) && ! defined( FLAT_SHADED )
		tbn[0] *= faceDirection;
		tbn[1] *= faceDirection;
	#endif
#endif
#ifdef USE_CLEARCOAT_NORMALMAP
	#ifdef USE_TANGENT
		mat3 tbn2 = mat3( normalize( vTangent ), normalize( vBitangent ), normal );
	#else
		mat3 tbn2 = getTangentFrame( - vViewPosition, normal, vClearcoatNormalMapUv );
	#endif
	#if defined( DOUBLE_SIDED ) && ! defined( FLAT_SHADED )
		tbn2[0] *= faceDirection;
		tbn2[1] *= faceDirection;
	#endif
#endif
vec3 nonPerturbedNormal = normal;`,$2=`#ifdef USE_NORMALMAP_OBJECTSPACE
	normal = texture2D( normalMap, vNormalMapUv ).xyz * 2.0 - 1.0;
	#ifdef FLIP_SIDED
		normal = - normal;
	#endif
	#ifdef DOUBLE_SIDED
		normal = normal * faceDirection;
	#endif
	normal = normalize( normalMatrix * normal );
#elif defined( USE_NORMALMAP_TANGENTSPACE )
	vec3 mapN = texture2D( normalMap, vNormalMapUv ).xyz * 2.0 - 1.0;
	mapN.xy *= normalScale;
	normal = normalize( tbn * mapN );
#elif defined( USE_BUMPMAP )
	normal = perturbNormalArb( - vViewPosition, normal, dHdxy_fwd(), faceDirection );
#endif`,K2=`#ifndef FLAT_SHADED
	varying vec3 vNormal;
	#ifdef USE_TANGENT
		varying vec3 vTangent;
		varying vec3 vBitangent;
	#endif
#endif`,j2=`#ifndef FLAT_SHADED
	varying vec3 vNormal;
	#ifdef USE_TANGENT
		varying vec3 vTangent;
		varying vec3 vBitangent;
	#endif
#endif`,Q2=`#ifndef FLAT_SHADED
	vNormal = normalize( transformedNormal );
	#ifdef USE_TANGENT
		vTangent = normalize( transformedTangent );
		vBitangent = normalize( cross( vNormal, vTangent ) * tangent.w );
	#endif
#endif`,th=`#ifdef USE_NORMALMAP
	uniform sampler2D normalMap;
	uniform vec2 normalScale;
#endif
#ifdef USE_NORMALMAP_OBJECTSPACE
	uniform mat3 normalMatrix;
#endif
#if ! defined ( USE_TANGENT ) && ( defined ( USE_NORMALMAP_TANGENTSPACE ) || defined ( USE_CLEARCOAT_NORMALMAP ) || defined( USE_ANISOTROPY ) )
	mat3 getTangentFrame( vec3 eye_pos, vec3 surf_norm, vec2 uv ) {
		vec3 q0 = dFdx( eye_pos.xyz );
		vec3 q1 = dFdy( eye_pos.xyz );
		vec2 st0 = dFdx( uv.st );
		vec2 st1 = dFdy( uv.st );
		vec3 N = surf_norm;
		vec3 q1perp = cross( q1, N );
		vec3 q0perp = cross( N, q0 );
		vec3 T = q1perp * st0.x + q0perp * st1.x;
		vec3 B = q1perp * st0.y + q0perp * st1.y;
		float det = max( dot( T, T ), dot( B, B ) );
		float scale = ( det == 0.0 ) ? 0.0 : inversesqrt( det );
		return mat3( T * scale, B * scale, N );
	}
#endif`,eh=`#ifdef USE_CLEARCOAT
	vec3 clearcoatNormal = nonPerturbedNormal;
#endif`,nh=`#ifdef USE_CLEARCOAT_NORMALMAP
	vec3 clearcoatMapN = texture2D( clearcoatNormalMap, vClearcoatNormalMapUv ).xyz * 2.0 - 1.0;
	clearcoatMapN.xy *= clearcoatNormalScale;
	clearcoatNormal = normalize( tbn2 * clearcoatMapN );
#endif`,ih=`#ifdef USE_CLEARCOATMAP
	uniform sampler2D clearcoatMap;
#endif
#ifdef USE_CLEARCOAT_NORMALMAP
	uniform sampler2D clearcoatNormalMap;
	uniform vec2 clearcoatNormalScale;
#endif
#ifdef USE_CLEARCOAT_ROUGHNESSMAP
	uniform sampler2D clearcoatRoughnessMap;
#endif`,sh=`#ifdef USE_IRIDESCENCEMAP
	uniform sampler2D iridescenceMap;
#endif
#ifdef USE_IRIDESCENCE_THICKNESSMAP
	uniform sampler2D iridescenceThicknessMap;
#endif`,rh=`#ifdef OPAQUE
diffuseColor.a = 1.0;
#endif
#ifdef USE_TRANSMISSION
diffuseColor.a *= material.transmissionAlpha;
#endif
gl_FragColor = vec4( outgoingLight, diffuseColor.a );`,ah=`vec3 packNormalToRGB( const in vec3 normal ) {
	return normalize( normal ) * 0.5 + 0.5;
}
vec3 unpackRGBToNormal( const in vec3 rgb ) {
	return 2.0 * rgb.xyz - 1.0;
}
const float PackUpscale = 256. / 255.;const float UnpackDownscale = 255. / 256.;const float ShiftRight8 = 1. / 256.;
const float Inv255 = 1. / 255.;
const vec4 PackFactors = vec4( 1.0, 256.0, 256.0 * 256.0, 256.0 * 256.0 * 256.0 );
const vec2 UnpackFactors2 = vec2( UnpackDownscale, 1.0 / PackFactors.g );
const vec3 UnpackFactors3 = vec3( UnpackDownscale / PackFactors.rg, 1.0 / PackFactors.b );
const vec4 UnpackFactors4 = vec4( UnpackDownscale / PackFactors.rgb, 1.0 / PackFactors.a );
vec4 packDepthToRGBA( const in float v ) {
	if( v <= 0.0 )
		return vec4( 0., 0., 0., 0. );
	if( v >= 1.0 )
		return vec4( 1., 1., 1., 1. );
	float vuf;
	float af = modf( v * PackFactors.a, vuf );
	float bf = modf( vuf * ShiftRight8, vuf );
	float gf = modf( vuf * ShiftRight8, vuf );
	return vec4( vuf * Inv255, gf * PackUpscale, bf * PackUpscale, af );
}
vec3 packDepthToRGB( const in float v ) {
	if( v <= 0.0 )
		return vec3( 0., 0., 0. );
	if( v >= 1.0 )
		return vec3( 1., 1., 1. );
	float vuf;
	float bf = modf( v * PackFactors.b, vuf );
	float gf = modf( vuf * ShiftRight8, vuf );
	return vec3( vuf * Inv255, gf * PackUpscale, bf );
}
vec2 packDepthToRG( const in float v ) {
	if( v <= 0.0 )
		return vec2( 0., 0. );
	if( v >= 1.0 )
		return vec2( 1., 1. );
	float vuf;
	float gf = modf( v * 256., vuf );
	return vec2( vuf * Inv255, gf );
}
float unpackRGBAToDepth( const in vec4 v ) {
	return dot( v, UnpackFactors4 );
}
float unpackRGBToDepth( const in vec3 v ) {
	return dot( v, UnpackFactors3 );
}
float unpackRGToDepth( const in vec2 v ) {
	return v.r * UnpackFactors2.r + v.g * UnpackFactors2.g;
}
vec4 pack2HalfToRGBA( const in vec2 v ) {
	vec4 r = vec4( v.x, fract( v.x * 255.0 ), v.y, fract( v.y * 255.0 ) );
	return vec4( r.x - r.y / 255.0, r.y, r.z - r.w / 255.0, r.w );
}
vec2 unpackRGBATo2Half( const in vec4 v ) {
	return vec2( v.x + ( v.y / 255.0 ), v.z + ( v.w / 255.0 ) );
}
float viewZToOrthographicDepth( const in float viewZ, const in float near, const in float far ) {
	return ( viewZ + near ) / ( near - far );
}
float orthographicDepthToViewZ( const in float depth, const in float near, const in float far ) {
	return depth * ( near - far ) - near;
}
float viewZToPerspectiveDepth( const in float viewZ, const in float near, const in float far ) {
	return ( ( near + viewZ ) * far ) / ( ( far - near ) * viewZ );
}
float perspectiveDepthToViewZ( const in float depth, const in float near, const in float far ) {
	return ( near * far ) / ( ( far - near ) * depth - far );
}`,oh=`#ifdef PREMULTIPLIED_ALPHA
	gl_FragColor.rgb *= gl_FragColor.a;
#endif`,lh=`vec4 mvPosition = vec4( transformed, 1.0 );
#ifdef USE_BATCHING
	mvPosition = batchingMatrix * mvPosition;
#endif
#ifdef USE_INSTANCING
	mvPosition = instanceMatrix * mvPosition;
#endif
mvPosition = modelViewMatrix * mvPosition;
gl_Position = projectionMatrix * mvPosition;`,ch=`#ifdef DITHERING
	gl_FragColor.rgb = dithering( gl_FragColor.rgb );
#endif`,hh=`#ifdef DITHERING
	vec3 dithering( vec3 color ) {
		float grid_position = rand( gl_FragCoord.xy );
		vec3 dither_shift_RGB = vec3( 0.25 / 255.0, -0.25 / 255.0, 0.25 / 255.0 );
		dither_shift_RGB = mix( 2.0 * dither_shift_RGB, -2.0 * dither_shift_RGB, grid_position );
		return color + dither_shift_RGB;
	}
#endif`,uh=`float roughnessFactor = roughness;
#ifdef USE_ROUGHNESSMAP
	vec4 texelRoughness = texture2D( roughnessMap, vRoughnessMapUv );
	roughnessFactor *= texelRoughness.g;
#endif`,dh=`#ifdef USE_ROUGHNESSMAP
	uniform sampler2D roughnessMap;
#endif`,fh=`#if NUM_SPOT_LIGHT_COORDS > 0
	varying vec4 vSpotLightCoord[ NUM_SPOT_LIGHT_COORDS ];
#endif
#if NUM_SPOT_LIGHT_MAPS > 0
	uniform sampler2D spotLightMap[ NUM_SPOT_LIGHT_MAPS ];
#endif
#ifdef USE_SHADOWMAP
	#if NUM_DIR_LIGHT_SHADOWS > 0
		uniform sampler2D directionalShadowMap[ NUM_DIR_LIGHT_SHADOWS ];
		varying vec4 vDirectionalShadowCoord[ NUM_DIR_LIGHT_SHADOWS ];
		struct DirectionalLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
		};
		uniform DirectionalLightShadow directionalLightShadows[ NUM_DIR_LIGHT_SHADOWS ];
	#endif
	#if NUM_SPOT_LIGHT_SHADOWS > 0
		uniform sampler2D spotShadowMap[ NUM_SPOT_LIGHT_SHADOWS ];
		struct SpotLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
		};
		uniform SpotLightShadow spotLightShadows[ NUM_SPOT_LIGHT_SHADOWS ];
	#endif
	#if NUM_POINT_LIGHT_SHADOWS > 0
		uniform sampler2D pointShadowMap[ NUM_POINT_LIGHT_SHADOWS ];
		varying vec4 vPointShadowCoord[ NUM_POINT_LIGHT_SHADOWS ];
		struct PointLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
			float shadowCameraNear;
			float shadowCameraFar;
		};
		uniform PointLightShadow pointLightShadows[ NUM_POINT_LIGHT_SHADOWS ];
	#endif
	float texture2DCompare( sampler2D depths, vec2 uv, float compare ) {
		float depth = unpackRGBAToDepth( texture2D( depths, uv ) );
		#ifdef USE_REVERSED_DEPTH_BUFFER
			return step( depth, compare );
		#else
			return step( compare, depth );
		#endif
	}
	vec2 texture2DDistribution( sampler2D shadow, vec2 uv ) {
		return unpackRGBATo2Half( texture2D( shadow, uv ) );
	}
	float VSMShadow( sampler2D shadow, vec2 uv, float compare ) {
		float occlusion = 1.0;
		vec2 distribution = texture2DDistribution( shadow, uv );
		#ifdef USE_REVERSED_DEPTH_BUFFER
			float hard_shadow = step( distribution.x, compare );
		#else
			float hard_shadow = step( compare, distribution.x );
		#endif
		if ( hard_shadow != 1.0 ) {
			float distance = compare - distribution.x;
			float variance = max( 0.00000, distribution.y * distribution.y );
			float softness_probability = variance / (variance + distance * distance );			softness_probability = clamp( ( softness_probability - 0.3 ) / ( 0.95 - 0.3 ), 0.0, 1.0 );			occlusion = clamp( max( hard_shadow, softness_probability ), 0.0, 1.0 );
		}
		return occlusion;
	}
	float getShadow( sampler2D shadowMap, vec2 shadowMapSize, float shadowIntensity, float shadowBias, float shadowRadius, vec4 shadowCoord ) {
		float shadow = 1.0;
		shadowCoord.xyz /= shadowCoord.w;
		shadowCoord.z += shadowBias;
		bool inFrustum = shadowCoord.x >= 0.0 && shadowCoord.x <= 1.0 && shadowCoord.y >= 0.0 && shadowCoord.y <= 1.0;
		bool frustumTest = inFrustum && shadowCoord.z <= 1.0;
		if ( frustumTest ) {
		#if defined( SHADOWMAP_TYPE_PCF )
			vec2 texelSize = vec2( 1.0 ) / shadowMapSize;
			float dx0 = - texelSize.x * shadowRadius;
			float dy0 = - texelSize.y * shadowRadius;
			float dx1 = + texelSize.x * shadowRadius;
			float dy1 = + texelSize.y * shadowRadius;
			float dx2 = dx0 / 2.0;
			float dy2 = dy0 / 2.0;
			float dx3 = dx1 / 2.0;
			float dy3 = dy1 / 2.0;
			shadow = (
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx0, dy0 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( 0.0, dy0 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx1, dy0 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx2, dy2 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( 0.0, dy2 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx3, dy2 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx0, 0.0 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx2, 0.0 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy, shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx3, 0.0 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx1, 0.0 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx2, dy3 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( 0.0, dy3 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx3, dy3 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx0, dy1 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( 0.0, dy1 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx1, dy1 ), shadowCoord.z )
			) * ( 1.0 / 17.0 );
		#elif defined( SHADOWMAP_TYPE_PCF_SOFT )
			vec2 texelSize = vec2( 1.0 ) / shadowMapSize;
			float dx = texelSize.x;
			float dy = texelSize.y;
			vec2 uv = shadowCoord.xy;
			vec2 f = fract( uv * shadowMapSize + 0.5 );
			uv -= f * texelSize;
			shadow = (
				texture2DCompare( shadowMap, uv, shadowCoord.z ) +
				texture2DCompare( shadowMap, uv + vec2( dx, 0.0 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, uv + vec2( 0.0, dy ), shadowCoord.z ) +
				texture2DCompare( shadowMap, uv + texelSize, shadowCoord.z ) +
				mix( texture2DCompare( shadowMap, uv + vec2( -dx, 0.0 ), shadowCoord.z ),
					 texture2DCompare( shadowMap, uv + vec2( 2.0 * dx, 0.0 ), shadowCoord.z ),
					 f.x ) +
				mix( texture2DCompare( shadowMap, uv + vec2( -dx, dy ), shadowCoord.z ),
					 texture2DCompare( shadowMap, uv + vec2( 2.0 * dx, dy ), shadowCoord.z ),
					 f.x ) +
				mix( texture2DCompare( shadowMap, uv + vec2( 0.0, -dy ), shadowCoord.z ),
					 texture2DCompare( shadowMap, uv + vec2( 0.0, 2.0 * dy ), shadowCoord.z ),
					 f.y ) +
				mix( texture2DCompare( shadowMap, uv + vec2( dx, -dy ), shadowCoord.z ),
					 texture2DCompare( shadowMap, uv + vec2( dx, 2.0 * dy ), shadowCoord.z ),
					 f.y ) +
				mix( mix( texture2DCompare( shadowMap, uv + vec2( -dx, -dy ), shadowCoord.z ),
						  texture2DCompare( shadowMap, uv + vec2( 2.0 * dx, -dy ), shadowCoord.z ),
						  f.x ),
					 mix( texture2DCompare( shadowMap, uv + vec2( -dx, 2.0 * dy ), shadowCoord.z ),
						  texture2DCompare( shadowMap, uv + vec2( 2.0 * dx, 2.0 * dy ), shadowCoord.z ),
						  f.x ),
					 f.y )
			) * ( 1.0 / 9.0 );
		#elif defined( SHADOWMAP_TYPE_VSM )
			shadow = VSMShadow( shadowMap, shadowCoord.xy, shadowCoord.z );
		#else
			shadow = texture2DCompare( shadowMap, shadowCoord.xy, shadowCoord.z );
		#endif
		}
		return mix( 1.0, shadow, shadowIntensity );
	}
	vec2 cubeToUV( vec3 v, float texelSizeY ) {
		vec3 absV = abs( v );
		float scaleToCube = 1.0 / max( absV.x, max( absV.y, absV.z ) );
		absV *= scaleToCube;
		v *= scaleToCube * ( 1.0 - 2.0 * texelSizeY );
		vec2 planar = v.xy;
		float almostATexel = 1.5 * texelSizeY;
		float almostOne = 1.0 - almostATexel;
		if ( absV.z >= almostOne ) {
			if ( v.z > 0.0 )
				planar.x = 4.0 - v.x;
		} else if ( absV.x >= almostOne ) {
			float signX = sign( v.x );
			planar.x = v.z * signX + 2.0 * signX;
		} else if ( absV.y >= almostOne ) {
			float signY = sign( v.y );
			planar.x = v.x + 2.0 * signY + 2.0;
			planar.y = v.z * signY - 2.0;
		}
		return vec2( 0.125, 0.25 ) * planar + vec2( 0.375, 0.75 );
	}
	float getPointShadow( sampler2D shadowMap, vec2 shadowMapSize, float shadowIntensity, float shadowBias, float shadowRadius, vec4 shadowCoord, float shadowCameraNear, float shadowCameraFar ) {
		float shadow = 1.0;
		vec3 lightToPosition = shadowCoord.xyz;
		
		float lightToPositionLength = length( lightToPosition );
		if ( lightToPositionLength - shadowCameraFar <= 0.0 && lightToPositionLength - shadowCameraNear >= 0.0 ) {
			float dp = ( lightToPositionLength - shadowCameraNear ) / ( shadowCameraFar - shadowCameraNear );			dp += shadowBias;
			vec3 bd3D = normalize( lightToPosition );
			vec2 texelSize = vec2( 1.0 ) / ( shadowMapSize * vec2( 4.0, 2.0 ) );
			#if defined( SHADOWMAP_TYPE_PCF ) || defined( SHADOWMAP_TYPE_PCF_SOFT ) || defined( SHADOWMAP_TYPE_VSM )
				vec2 offset = vec2( - 1, 1 ) * shadowRadius * texelSize.y;
				shadow = (
					texture2DCompare( shadowMap, cubeToUV( bd3D + offset.xyy, texelSize.y ), dp ) +
					texture2DCompare( shadowMap, cubeToUV( bd3D + offset.yyy, texelSize.y ), dp ) +
					texture2DCompare( shadowMap, cubeToUV( bd3D + offset.xyx, texelSize.y ), dp ) +
					texture2DCompare( shadowMap, cubeToUV( bd3D + offset.yyx, texelSize.y ), dp ) +
					texture2DCompare( shadowMap, cubeToUV( bd3D, texelSize.y ), dp ) +
					texture2DCompare( shadowMap, cubeToUV( bd3D + offset.xxy, texelSize.y ), dp ) +
					texture2DCompare( shadowMap, cubeToUV( bd3D + offset.yxy, texelSize.y ), dp ) +
					texture2DCompare( shadowMap, cubeToUV( bd3D + offset.xxx, texelSize.y ), dp ) +
					texture2DCompare( shadowMap, cubeToUV( bd3D + offset.yxx, texelSize.y ), dp )
				) * ( 1.0 / 9.0 );
			#else
				shadow = texture2DCompare( shadowMap, cubeToUV( bd3D, texelSize.y ), dp );
			#endif
		}
		return mix( 1.0, shadow, shadowIntensity );
	}
#endif`,ph=`#if NUM_SPOT_LIGHT_COORDS > 0
	uniform mat4 spotLightMatrix[ NUM_SPOT_LIGHT_COORDS ];
	varying vec4 vSpotLightCoord[ NUM_SPOT_LIGHT_COORDS ];
#endif
#ifdef USE_SHADOWMAP
	#if NUM_DIR_LIGHT_SHADOWS > 0
		uniform mat4 directionalShadowMatrix[ NUM_DIR_LIGHT_SHADOWS ];
		varying vec4 vDirectionalShadowCoord[ NUM_DIR_LIGHT_SHADOWS ];
		struct DirectionalLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
		};
		uniform DirectionalLightShadow directionalLightShadows[ NUM_DIR_LIGHT_SHADOWS ];
	#endif
	#if NUM_SPOT_LIGHT_SHADOWS > 0
		struct SpotLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
		};
		uniform SpotLightShadow spotLightShadows[ NUM_SPOT_LIGHT_SHADOWS ];
	#endif
	#if NUM_POINT_LIGHT_SHADOWS > 0
		uniform mat4 pointShadowMatrix[ NUM_POINT_LIGHT_SHADOWS ];
		varying vec4 vPointShadowCoord[ NUM_POINT_LIGHT_SHADOWS ];
		struct PointLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
			float shadowCameraNear;
			float shadowCameraFar;
		};
		uniform PointLightShadow pointLightShadows[ NUM_POINT_LIGHT_SHADOWS ];
	#endif
#endif`,mh=`#if ( defined( USE_SHADOWMAP ) && ( NUM_DIR_LIGHT_SHADOWS > 0 || NUM_POINT_LIGHT_SHADOWS > 0 ) ) || ( NUM_SPOT_LIGHT_COORDS > 0 )
	vec3 shadowWorldNormal = inverseTransformDirection( transformedNormal, viewMatrix );
	vec4 shadowWorldPosition;
#endif
#if defined( USE_SHADOWMAP )
	#if NUM_DIR_LIGHT_SHADOWS > 0
		#pragma unroll_loop_start
		for ( int i = 0; i < NUM_DIR_LIGHT_SHADOWS; i ++ ) {
			shadowWorldPosition = worldPosition + vec4( shadowWorldNormal * directionalLightShadows[ i ].shadowNormalBias, 0 );
			vDirectionalShadowCoord[ i ] = directionalShadowMatrix[ i ] * shadowWorldPosition;
		}
		#pragma unroll_loop_end
	#endif
	#if NUM_POINT_LIGHT_SHADOWS > 0
		#pragma unroll_loop_start
		for ( int i = 0; i < NUM_POINT_LIGHT_SHADOWS; i ++ ) {
			shadowWorldPosition = worldPosition + vec4( shadowWorldNormal * pointLightShadows[ i ].shadowNormalBias, 0 );
			vPointShadowCoord[ i ] = pointShadowMatrix[ i ] * shadowWorldPosition;
		}
		#pragma unroll_loop_end
	#endif
#endif
#if NUM_SPOT_LIGHT_COORDS > 0
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_SPOT_LIGHT_COORDS; i ++ ) {
		shadowWorldPosition = worldPosition;
		#if ( defined( USE_SHADOWMAP ) && UNROLLED_LOOP_INDEX < NUM_SPOT_LIGHT_SHADOWS )
			shadowWorldPosition.xyz += shadowWorldNormal * spotLightShadows[ i ].shadowNormalBias;
		#endif
		vSpotLightCoord[ i ] = spotLightMatrix[ i ] * shadowWorldPosition;
	}
	#pragma unroll_loop_end
#endif`,gh=`float getShadowMask() {
	float shadow = 1.0;
	#ifdef USE_SHADOWMAP
	#if NUM_DIR_LIGHT_SHADOWS > 0
	DirectionalLightShadow directionalLight;
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_DIR_LIGHT_SHADOWS; i ++ ) {
		directionalLight = directionalLightShadows[ i ];
		shadow *= receiveShadow ? getShadow( directionalShadowMap[ i ], directionalLight.shadowMapSize, directionalLight.shadowIntensity, directionalLight.shadowBias, directionalLight.shadowRadius, vDirectionalShadowCoord[ i ] ) : 1.0;
	}
	#pragma unroll_loop_end
	#endif
	#if NUM_SPOT_LIGHT_SHADOWS > 0
	SpotLightShadow spotLight;
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_SPOT_LIGHT_SHADOWS; i ++ ) {
		spotLight = spotLightShadows[ i ];
		shadow *= receiveShadow ? getShadow( spotShadowMap[ i ], spotLight.shadowMapSize, spotLight.shadowIntensity, spotLight.shadowBias, spotLight.shadowRadius, vSpotLightCoord[ i ] ) : 1.0;
	}
	#pragma unroll_loop_end
	#endif
	#if NUM_POINT_LIGHT_SHADOWS > 0
	PointLightShadow pointLight;
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_POINT_LIGHT_SHADOWS; i ++ ) {
		pointLight = pointLightShadows[ i ];
		shadow *= receiveShadow ? getPointShadow( pointShadowMap[ i ], pointLight.shadowMapSize, pointLight.shadowIntensity, pointLight.shadowBias, pointLight.shadowRadius, vPointShadowCoord[ i ], pointLight.shadowCameraNear, pointLight.shadowCameraFar ) : 1.0;
	}
	#pragma unroll_loop_end
	#endif
	#endif
	return shadow;
}`,_h=`#ifdef USE_SKINNING
	mat4 boneMatX = getBoneMatrix( skinIndex.x );
	mat4 boneMatY = getBoneMatrix( skinIndex.y );
	mat4 boneMatZ = getBoneMatrix( skinIndex.z );
	mat4 boneMatW = getBoneMatrix( skinIndex.w );
#endif`,xh=`#ifdef USE_SKINNING
	uniform mat4 bindMatrix;
	uniform mat4 bindMatrixInverse;
	uniform highp sampler2D boneTexture;
	mat4 getBoneMatrix( const in float i ) {
		int size = textureSize( boneTexture, 0 ).x;
		int j = int( i ) * 4;
		int x = j % size;
		int y = j / size;
		vec4 v1 = texelFetch( boneTexture, ivec2( x, y ), 0 );
		vec4 v2 = texelFetch( boneTexture, ivec2( x + 1, y ), 0 );
		vec4 v3 = texelFetch( boneTexture, ivec2( x + 2, y ), 0 );
		vec4 v4 = texelFetch( boneTexture, ivec2( x + 3, y ), 0 );
		return mat4( v1, v2, v3, v4 );
	}
#endif`,yh=`#ifdef USE_SKINNING
	vec4 skinVertex = bindMatrix * vec4( transformed, 1.0 );
	vec4 skinned = vec4( 0.0 );
	skinned += boneMatX * skinVertex * skinWeight.x;
	skinned += boneMatY * skinVertex * skinWeight.y;
	skinned += boneMatZ * skinVertex * skinWeight.z;
	skinned += boneMatW * skinVertex * skinWeight.w;
	transformed = ( bindMatrixInverse * skinned ).xyz;
#endif`,vh=`#ifdef USE_SKINNING
	mat4 skinMatrix = mat4( 0.0 );
	skinMatrix += skinWeight.x * boneMatX;
	skinMatrix += skinWeight.y * boneMatY;
	skinMatrix += skinWeight.z * boneMatZ;
	skinMatrix += skinWeight.w * boneMatW;
	skinMatrix = bindMatrixInverse * skinMatrix * bindMatrix;
	objectNormal = vec4( skinMatrix * vec4( objectNormal, 0.0 ) ).xyz;
	#ifdef USE_TANGENT
		objectTangent = vec4( skinMatrix * vec4( objectTangent, 0.0 ) ).xyz;
	#endif
#endif`,Mh=`float specularStrength;
#ifdef USE_SPECULARMAP
	vec4 texelSpecular = texture2D( specularMap, vSpecularMapUv );
	specularStrength = texelSpecular.r;
#else
	specularStrength = 1.0;
#endif`,Sh=`#ifdef USE_SPECULARMAP
	uniform sampler2D specularMap;
#endif`,bh=`#if defined( TONE_MAPPING )
	gl_FragColor.rgb = toneMapping( gl_FragColor.rgb );
#endif`,Eh=`#ifndef saturate
#define saturate( a ) clamp( a, 0.0, 1.0 )
#endif
uniform float toneMappingExposure;
vec3 LinearToneMapping( vec3 color ) {
	return saturate( toneMappingExposure * color );
}
vec3 ReinhardToneMapping( vec3 color ) {
	color *= toneMappingExposure;
	return saturate( color / ( vec3( 1.0 ) + color ) );
}
vec3 CineonToneMapping( vec3 color ) {
	color *= toneMappingExposure;
	color = max( vec3( 0.0 ), color - 0.004 );
	return pow( ( color * ( 6.2 * color + 0.5 ) ) / ( color * ( 6.2 * color + 1.7 ) + 0.06 ), vec3( 2.2 ) );
}
vec3 RRTAndODTFit( vec3 v ) {
	vec3 a = v * ( v + 0.0245786 ) - 0.000090537;
	vec3 b = v * ( 0.983729 * v + 0.4329510 ) + 0.238081;
	return a / b;
}
vec3 ACESFilmicToneMapping( vec3 color ) {
	const mat3 ACESInputMat = mat3(
		vec3( 0.59719, 0.07600, 0.02840 ),		vec3( 0.35458, 0.90834, 0.13383 ),
		vec3( 0.04823, 0.01566, 0.83777 )
	);
	const mat3 ACESOutputMat = mat3(
		vec3(  1.60475, -0.10208, -0.00327 ),		vec3( -0.53108,  1.10813, -0.07276 ),
		vec3( -0.07367, -0.00605,  1.07602 )
	);
	color *= toneMappingExposure / 0.6;
	color = ACESInputMat * color;
	color = RRTAndODTFit( color );
	color = ACESOutputMat * color;
	return saturate( color );
}
const mat3 LINEAR_REC2020_TO_LINEAR_SRGB = mat3(
	vec3( 1.6605, - 0.1246, - 0.0182 ),
	vec3( - 0.5876, 1.1329, - 0.1006 ),
	vec3( - 0.0728, - 0.0083, 1.1187 )
);
const mat3 LINEAR_SRGB_TO_LINEAR_REC2020 = mat3(
	vec3( 0.6274, 0.0691, 0.0164 ),
	vec3( 0.3293, 0.9195, 0.0880 ),
	vec3( 0.0433, 0.0113, 0.8956 )
);
vec3 agxDefaultContrastApprox( vec3 x ) {
	vec3 x2 = x * x;
	vec3 x4 = x2 * x2;
	return + 15.5 * x4 * x2
		- 40.14 * x4 * x
		+ 31.96 * x4
		- 6.868 * x2 * x
		+ 0.4298 * x2
		+ 0.1191 * x
		- 0.00232;
}
vec3 AgXToneMapping( vec3 color ) {
	const mat3 AgXInsetMatrix = mat3(
		vec3( 0.856627153315983, 0.137318972929847, 0.11189821299995 ),
		vec3( 0.0951212405381588, 0.761241990602591, 0.0767994186031903 ),
		vec3( 0.0482516061458583, 0.101439036467562, 0.811302368396859 )
	);
	const mat3 AgXOutsetMatrix = mat3(
		vec3( 1.1271005818144368, - 0.1413297634984383, - 0.14132976349843826 ),
		vec3( - 0.11060664309660323, 1.157823702216272, - 0.11060664309660294 ),
		vec3( - 0.016493938717834573, - 0.016493938717834257, 1.2519364065950405 )
	);
	const float AgxMinEv = - 12.47393;	const float AgxMaxEv = 4.026069;
	color *= toneMappingExposure;
	color = LINEAR_SRGB_TO_LINEAR_REC2020 * color;
	color = AgXInsetMatrix * color;
	color = max( color, 1e-10 );	color = log2( color );
	color = ( color - AgxMinEv ) / ( AgxMaxEv - AgxMinEv );
	color = clamp( color, 0.0, 1.0 );
	color = agxDefaultContrastApprox( color );
	color = AgXOutsetMatrix * color;
	color = pow( max( vec3( 0.0 ), color ), vec3( 2.2 ) );
	color = LINEAR_REC2020_TO_LINEAR_SRGB * color;
	color = clamp( color, 0.0, 1.0 );
	return color;
}
vec3 NeutralToneMapping( vec3 color ) {
	const float StartCompression = 0.8 - 0.04;
	const float Desaturation = 0.15;
	color *= toneMappingExposure;
	float x = min( color.r, min( color.g, color.b ) );
	float offset = x < 0.08 ? x - 6.25 * x * x : 0.04;
	color -= offset;
	float peak = max( color.r, max( color.g, color.b ) );
	if ( peak < StartCompression ) return color;
	float d = 1. - StartCompression;
	float newPeak = 1. - d * d / ( peak + d - StartCompression );
	color *= newPeak / peak;
	float g = 1. - 1. / ( Desaturation * ( peak - newPeak ) + 1. );
	return mix( color, vec3( newPeak ), g );
}
vec3 CustomToneMapping( vec3 color ) { return color; }`,Th=`#ifdef USE_TRANSMISSION
	material.transmission = transmission;
	material.transmissionAlpha = 1.0;
	material.thickness = thickness;
	material.attenuationDistance = attenuationDistance;
	material.attenuationColor = attenuationColor;
	#ifdef USE_TRANSMISSIONMAP
		material.transmission *= texture2D( transmissionMap, vTransmissionMapUv ).r;
	#endif
	#ifdef USE_THICKNESSMAP
		material.thickness *= texture2D( thicknessMap, vThicknessMapUv ).g;
	#endif
	vec3 pos = vWorldPosition;
	vec3 v = normalize( cameraPosition - pos );
	vec3 n = inverseTransformDirection( normal, viewMatrix );
	vec4 transmitted = getIBLVolumeRefraction(
		n, v, material.roughness, material.diffuseColor, material.specularColor, material.specularF90,
		pos, modelMatrix, viewMatrix, projectionMatrix, material.dispersion, material.ior, material.thickness,
		material.attenuationColor, material.attenuationDistance );
	material.transmissionAlpha = mix( material.transmissionAlpha, transmitted.a, material.transmission );
	totalDiffuse = mix( totalDiffuse, transmitted.rgb, material.transmission );
#endif`,wh=`#ifdef USE_TRANSMISSION
	uniform float transmission;
	uniform float thickness;
	uniform float attenuationDistance;
	uniform vec3 attenuationColor;
	#ifdef USE_TRANSMISSIONMAP
		uniform sampler2D transmissionMap;
	#endif
	#ifdef USE_THICKNESSMAP
		uniform sampler2D thicknessMap;
	#endif
	uniform vec2 transmissionSamplerSize;
	uniform sampler2D transmissionSamplerMap;
	uniform mat4 modelMatrix;
	uniform mat4 projectionMatrix;
	varying vec3 vWorldPosition;
	float w0( float a ) {
		return ( 1.0 / 6.0 ) * ( a * ( a * ( - a + 3.0 ) - 3.0 ) + 1.0 );
	}
	float w1( float a ) {
		return ( 1.0 / 6.0 ) * ( a *  a * ( 3.0 * a - 6.0 ) + 4.0 );
	}
	float w2( float a ){
		return ( 1.0 / 6.0 ) * ( a * ( a * ( - 3.0 * a + 3.0 ) + 3.0 ) + 1.0 );
	}
	float w3( float a ) {
		return ( 1.0 / 6.0 ) * ( a * a * a );
	}
	float g0( float a ) {
		return w0( a ) + w1( a );
	}
	float g1( float a ) {
		return w2( a ) + w3( a );
	}
	float h0( float a ) {
		return - 1.0 + w1( a ) / ( w0( a ) + w1( a ) );
	}
	float h1( float a ) {
		return 1.0 + w3( a ) / ( w2( a ) + w3( a ) );
	}
	vec4 bicubic( sampler2D tex, vec2 uv, vec4 texelSize, float lod ) {
		uv = uv * texelSize.zw + 0.5;
		vec2 iuv = floor( uv );
		vec2 fuv = fract( uv );
		float g0x = g0( fuv.x );
		float g1x = g1( fuv.x );
		float h0x = h0( fuv.x );
		float h1x = h1( fuv.x );
		float h0y = h0( fuv.y );
		float h1y = h1( fuv.y );
		vec2 p0 = ( vec2( iuv.x + h0x, iuv.y + h0y ) - 0.5 ) * texelSize.xy;
		vec2 p1 = ( vec2( iuv.x + h1x, iuv.y + h0y ) - 0.5 ) * texelSize.xy;
		vec2 p2 = ( vec2( iuv.x + h0x, iuv.y + h1y ) - 0.5 ) * texelSize.xy;
		vec2 p3 = ( vec2( iuv.x + h1x, iuv.y + h1y ) - 0.5 ) * texelSize.xy;
		return g0( fuv.y ) * ( g0x * textureLod( tex, p0, lod ) + g1x * textureLod( tex, p1, lod ) ) +
			g1( fuv.y ) * ( g0x * textureLod( tex, p2, lod ) + g1x * textureLod( tex, p3, lod ) );
	}
	vec4 textureBicubic( sampler2D sampler, vec2 uv, float lod ) {
		vec2 fLodSize = vec2( textureSize( sampler, int( lod ) ) );
		vec2 cLodSize = vec2( textureSize( sampler, int( lod + 1.0 ) ) );
		vec2 fLodSizeInv = 1.0 / fLodSize;
		vec2 cLodSizeInv = 1.0 / cLodSize;
		vec4 fSample = bicubic( sampler, uv, vec4( fLodSizeInv, fLodSize ), floor( lod ) );
		vec4 cSample = bicubic( sampler, uv, vec4( cLodSizeInv, cLodSize ), ceil( lod ) );
		return mix( fSample, cSample, fract( lod ) );
	}
	vec3 getVolumeTransmissionRay( const in vec3 n, const in vec3 v, const in float thickness, const in float ior, const in mat4 modelMatrix ) {
		vec3 refractionVector = refract( - v, normalize( n ), 1.0 / ior );
		vec3 modelScale;
		modelScale.x = length( vec3( modelMatrix[ 0 ].xyz ) );
		modelScale.y = length( vec3( modelMatrix[ 1 ].xyz ) );
		modelScale.z = length( vec3( modelMatrix[ 2 ].xyz ) );
		return normalize( refractionVector ) * thickness * modelScale;
	}
	float applyIorToRoughness( const in float roughness, const in float ior ) {
		return roughness * clamp( ior * 2.0 - 2.0, 0.0, 1.0 );
	}
	vec4 getTransmissionSample( const in vec2 fragCoord, const in float roughness, const in float ior ) {
		float lod = log2( transmissionSamplerSize.x ) * applyIorToRoughness( roughness, ior );
		return textureBicubic( transmissionSamplerMap, fragCoord.xy, lod );
	}
	vec3 volumeAttenuation( const in float transmissionDistance, const in vec3 attenuationColor, const in float attenuationDistance ) {
		if ( isinf( attenuationDistance ) ) {
			return vec3( 1.0 );
		} else {
			vec3 attenuationCoefficient = -log( attenuationColor ) / attenuationDistance;
			vec3 transmittance = exp( - attenuationCoefficient * transmissionDistance );			return transmittance;
		}
	}
	vec4 getIBLVolumeRefraction( const in vec3 n, const in vec3 v, const in float roughness, const in vec3 diffuseColor,
		const in vec3 specularColor, const in float specularF90, const in vec3 position, const in mat4 modelMatrix,
		const in mat4 viewMatrix, const in mat4 projMatrix, const in float dispersion, const in float ior, const in float thickness,
		const in vec3 attenuationColor, const in float attenuationDistance ) {
		vec4 transmittedLight;
		vec3 transmittance;
		#ifdef USE_DISPERSION
			float halfSpread = ( ior - 1.0 ) * 0.025 * dispersion;
			vec3 iors = vec3( ior - halfSpread, ior, ior + halfSpread );
			for ( int i = 0; i < 3; i ++ ) {
				vec3 transmissionRay = getVolumeTransmissionRay( n, v, thickness, iors[ i ], modelMatrix );
				vec3 refractedRayExit = position + transmissionRay;
				vec4 ndcPos = projMatrix * viewMatrix * vec4( refractedRayExit, 1.0 );
				vec2 refractionCoords = ndcPos.xy / ndcPos.w;
				refractionCoords += 1.0;
				refractionCoords /= 2.0;
				vec4 transmissionSample = getTransmissionSample( refractionCoords, roughness, iors[ i ] );
				transmittedLight[ i ] = transmissionSample[ i ];
				transmittedLight.a += transmissionSample.a;
				transmittance[ i ] = diffuseColor[ i ] * volumeAttenuation( length( transmissionRay ), attenuationColor, attenuationDistance )[ i ];
			}
			transmittedLight.a /= 3.0;
		#else
			vec3 transmissionRay = getVolumeTransmissionRay( n, v, thickness, ior, modelMatrix );
			vec3 refractedRayExit = position + transmissionRay;
			vec4 ndcPos = projMatrix * viewMatrix * vec4( refractedRayExit, 1.0 );
			vec2 refractionCoords = ndcPos.xy / ndcPos.w;
			refractionCoords += 1.0;
			refractionCoords /= 2.0;
			transmittedLight = getTransmissionSample( refractionCoords, roughness, ior );
			transmittance = diffuseColor * volumeAttenuation( length( transmissionRay ), attenuationColor, attenuationDistance );
		#endif
		vec3 attenuatedColor = transmittance * transmittedLight.rgb;
		vec3 F = EnvironmentBRDF( n, v, specularColor, specularF90, roughness );
		float transmittanceFactor = ( transmittance.r + transmittance.g + transmittance.b ) / 3.0;
		return vec4( ( 1.0 - F ) * attenuatedColor, 1.0 - ( 1.0 - transmittedLight.a ) * transmittanceFactor );
	}
#endif`,Ah=`#if defined( USE_UV ) || defined( USE_ANISOTROPY )
	varying vec2 vUv;
#endif
#ifdef USE_MAP
	varying vec2 vMapUv;
#endif
#ifdef USE_ALPHAMAP
	varying vec2 vAlphaMapUv;
#endif
#ifdef USE_LIGHTMAP
	varying vec2 vLightMapUv;
#endif
#ifdef USE_AOMAP
	varying vec2 vAoMapUv;
#endif
#ifdef USE_BUMPMAP
	varying vec2 vBumpMapUv;
#endif
#ifdef USE_NORMALMAP
	varying vec2 vNormalMapUv;
#endif
#ifdef USE_EMISSIVEMAP
	varying vec2 vEmissiveMapUv;
#endif
#ifdef USE_METALNESSMAP
	varying vec2 vMetalnessMapUv;
#endif
#ifdef USE_ROUGHNESSMAP
	varying vec2 vRoughnessMapUv;
#endif
#ifdef USE_ANISOTROPYMAP
	varying vec2 vAnisotropyMapUv;
#endif
#ifdef USE_CLEARCOATMAP
	varying vec2 vClearcoatMapUv;
#endif
#ifdef USE_CLEARCOAT_NORMALMAP
	varying vec2 vClearcoatNormalMapUv;
#endif
#ifdef USE_CLEARCOAT_ROUGHNESSMAP
	varying vec2 vClearcoatRoughnessMapUv;
#endif
#ifdef USE_IRIDESCENCEMAP
	varying vec2 vIridescenceMapUv;
#endif
#ifdef USE_IRIDESCENCE_THICKNESSMAP
	varying vec2 vIridescenceThicknessMapUv;
#endif
#ifdef USE_SHEEN_COLORMAP
	varying vec2 vSheenColorMapUv;
#endif
#ifdef USE_SHEEN_ROUGHNESSMAP
	varying vec2 vSheenRoughnessMapUv;
#endif
#ifdef USE_SPECULARMAP
	varying vec2 vSpecularMapUv;
#endif
#ifdef USE_SPECULAR_COLORMAP
	varying vec2 vSpecularColorMapUv;
#endif
#ifdef USE_SPECULAR_INTENSITYMAP
	varying vec2 vSpecularIntensityMapUv;
#endif
#ifdef USE_TRANSMISSIONMAP
	uniform mat3 transmissionMapTransform;
	varying vec2 vTransmissionMapUv;
#endif
#ifdef USE_THICKNESSMAP
	uniform mat3 thicknessMapTransform;
	varying vec2 vThicknessMapUv;
#endif`,Ch=`#if defined( USE_UV ) || defined( USE_ANISOTROPY )
	varying vec2 vUv;
#endif
#ifdef USE_MAP
	uniform mat3 mapTransform;
	varying vec2 vMapUv;
#endif
#ifdef USE_ALPHAMAP
	uniform mat3 alphaMapTransform;
	varying vec2 vAlphaMapUv;
#endif
#ifdef USE_LIGHTMAP
	uniform mat3 lightMapTransform;
	varying vec2 vLightMapUv;
#endif
#ifdef USE_AOMAP
	uniform mat3 aoMapTransform;
	varying vec2 vAoMapUv;
#endif
#ifdef USE_BUMPMAP
	uniform mat3 bumpMapTransform;
	varying vec2 vBumpMapUv;
#endif
#ifdef USE_NORMALMAP
	uniform mat3 normalMapTransform;
	varying vec2 vNormalMapUv;
#endif
#ifdef USE_DISPLACEMENTMAP
	uniform mat3 displacementMapTransform;
	varying vec2 vDisplacementMapUv;
#endif
#ifdef USE_EMISSIVEMAP
	uniform mat3 emissiveMapTransform;
	varying vec2 vEmissiveMapUv;
#endif
#ifdef USE_METALNESSMAP
	uniform mat3 metalnessMapTransform;
	varying vec2 vMetalnessMapUv;
#endif
#ifdef USE_ROUGHNESSMAP
	uniform mat3 roughnessMapTransform;
	varying vec2 vRoughnessMapUv;
#endif
#ifdef USE_ANISOTROPYMAP
	uniform mat3 anisotropyMapTransform;
	varying vec2 vAnisotropyMapUv;
#endif
#ifdef USE_CLEARCOATMAP
	uniform mat3 clearcoatMapTransform;
	varying vec2 vClearcoatMapUv;
#endif
#ifdef USE_CLEARCOAT_NORMALMAP
	uniform mat3 clearcoatNormalMapTransform;
	varying vec2 vClearcoatNormalMapUv;
#endif
#ifdef USE_CLEARCOAT_ROUGHNESSMAP
	uniform mat3 clearcoatRoughnessMapTransform;
	varying vec2 vClearcoatRoughnessMapUv;
#endif
#ifdef USE_SHEEN_COLORMAP
	uniform mat3 sheenColorMapTransform;
	varying vec2 vSheenColorMapUv;
#endif
#ifdef USE_SHEEN_ROUGHNESSMAP
	uniform mat3 sheenRoughnessMapTransform;
	varying vec2 vSheenRoughnessMapUv;
#endif
#ifdef USE_IRIDESCENCEMAP
	uniform mat3 iridescenceMapTransform;
	varying vec2 vIridescenceMapUv;
#endif
#ifdef USE_IRIDESCENCE_THICKNESSMAP
	uniform mat3 iridescenceThicknessMapTransform;
	varying vec2 vIridescenceThicknessMapUv;
#endif
#ifdef USE_SPECULARMAP
	uniform mat3 specularMapTransform;
	varying vec2 vSpecularMapUv;
#endif
#ifdef USE_SPECULAR_COLORMAP
	uniform mat3 specularColorMapTransform;
	varying vec2 vSpecularColorMapUv;
#endif
#ifdef USE_SPECULAR_INTENSITYMAP
	uniform mat3 specularIntensityMapTransform;
	varying vec2 vSpecularIntensityMapUv;
#endif
#ifdef USE_TRANSMISSIONMAP
	uniform mat3 transmissionMapTransform;
	varying vec2 vTransmissionMapUv;
#endif
#ifdef USE_THICKNESSMAP
	uniform mat3 thicknessMapTransform;
	varying vec2 vThicknessMapUv;
#endif`,Rh=`#if defined( USE_UV ) || defined( USE_ANISOTROPY )
	vUv = vec3( uv, 1 ).xy;
#endif
#ifdef USE_MAP
	vMapUv = ( mapTransform * vec3( MAP_UV, 1 ) ).xy;
#endif
#ifdef USE_ALPHAMAP
	vAlphaMapUv = ( alphaMapTransform * vec3( ALPHAMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_LIGHTMAP
	vLightMapUv = ( lightMapTransform * vec3( LIGHTMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_AOMAP
	vAoMapUv = ( aoMapTransform * vec3( AOMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_BUMPMAP
	vBumpMapUv = ( bumpMapTransform * vec3( BUMPMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_NORMALMAP
	vNormalMapUv = ( normalMapTransform * vec3( NORMALMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_DISPLACEMENTMAP
	vDisplacementMapUv = ( displacementMapTransform * vec3( DISPLACEMENTMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_EMISSIVEMAP
	vEmissiveMapUv = ( emissiveMapTransform * vec3( EMISSIVEMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_METALNESSMAP
	vMetalnessMapUv = ( metalnessMapTransform * vec3( METALNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_ROUGHNESSMAP
	vRoughnessMapUv = ( roughnessMapTransform * vec3( ROUGHNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_ANISOTROPYMAP
	vAnisotropyMapUv = ( anisotropyMapTransform * vec3( ANISOTROPYMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_CLEARCOATMAP
	vClearcoatMapUv = ( clearcoatMapTransform * vec3( CLEARCOATMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_CLEARCOAT_NORMALMAP
	vClearcoatNormalMapUv = ( clearcoatNormalMapTransform * vec3( CLEARCOAT_NORMALMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_CLEARCOAT_ROUGHNESSMAP
	vClearcoatRoughnessMapUv = ( clearcoatRoughnessMapTransform * vec3( CLEARCOAT_ROUGHNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_IRIDESCENCEMAP
	vIridescenceMapUv = ( iridescenceMapTransform * vec3( IRIDESCENCEMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_IRIDESCENCE_THICKNESSMAP
	vIridescenceThicknessMapUv = ( iridescenceThicknessMapTransform * vec3( IRIDESCENCE_THICKNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_SHEEN_COLORMAP
	vSheenColorMapUv = ( sheenColorMapTransform * vec3( SHEEN_COLORMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_SHEEN_ROUGHNESSMAP
	vSheenRoughnessMapUv = ( sheenRoughnessMapTransform * vec3( SHEEN_ROUGHNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_SPECULARMAP
	vSpecularMapUv = ( specularMapTransform * vec3( SPECULARMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_SPECULAR_COLORMAP
	vSpecularColorMapUv = ( specularColorMapTransform * vec3( SPECULAR_COLORMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_SPECULAR_INTENSITYMAP
	vSpecularIntensityMapUv = ( specularIntensityMapTransform * vec3( SPECULAR_INTENSITYMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_TRANSMISSIONMAP
	vTransmissionMapUv = ( transmissionMapTransform * vec3( TRANSMISSIONMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_THICKNESSMAP
	vThicknessMapUv = ( thicknessMapTransform * vec3( THICKNESSMAP_UV, 1 ) ).xy;
#endif`,Ih=`#if defined( USE_ENVMAP ) || defined( DISTANCE ) || defined ( USE_SHADOWMAP ) || defined ( USE_TRANSMISSION ) || NUM_SPOT_LIGHT_COORDS > 0
	vec4 worldPosition = vec4( transformed, 1.0 );
	#ifdef USE_BATCHING
		worldPosition = batchingMatrix * worldPosition;
	#endif
	#ifdef USE_INSTANCING
		worldPosition = instanceMatrix * worldPosition;
	#endif
	worldPosition = modelMatrix * worldPosition;
#endif`,Ph=`varying vec2 vUv;
uniform mat3 uvTransform;
void main() {
	vUv = ( uvTransform * vec3( uv, 1 ) ).xy;
	gl_Position = vec4( position.xy, 1.0, 1.0 );
}`,Dh=`uniform sampler2D t2D;
uniform float backgroundIntensity;
varying vec2 vUv;
void main() {
	vec4 texColor = texture2D( t2D, vUv );
	#ifdef DECODE_VIDEO_TEXTURE
		texColor = vec4( mix( pow( texColor.rgb * 0.9478672986 + vec3( 0.0521327014 ), vec3( 2.4 ) ), texColor.rgb * 0.0773993808, vec3( lessThanEqual( texColor.rgb, vec3( 0.04045 ) ) ) ), texColor.w );
	#endif
	texColor.rgb *= backgroundIntensity;
	gl_FragColor = texColor;
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}`,Lh=`varying vec3 vWorldDirection;
#include <common>
void main() {
	vWorldDirection = transformDirection( position, modelMatrix );
	#include <begin_vertex>
	#include <project_vertex>
	gl_Position.z = gl_Position.w;
}`,Uh=`#ifdef ENVMAP_TYPE_CUBE
	uniform samplerCube envMap;
#elif defined( ENVMAP_TYPE_CUBE_UV )
	uniform sampler2D envMap;
#endif
uniform float flipEnvMap;
uniform float backgroundBlurriness;
uniform float backgroundIntensity;
uniform mat3 backgroundRotation;
varying vec3 vWorldDirection;
#include <cube_uv_reflection_fragment>
void main() {
	#ifdef ENVMAP_TYPE_CUBE
		vec4 texColor = textureCube( envMap, backgroundRotation * vec3( flipEnvMap * vWorldDirection.x, vWorldDirection.yz ) );
	#elif defined( ENVMAP_TYPE_CUBE_UV )
		vec4 texColor = textureCubeUV( envMap, backgroundRotation * vWorldDirection, backgroundBlurriness );
	#else
		vec4 texColor = vec4( 0.0, 0.0, 0.0, 1.0 );
	#endif
	texColor.rgb *= backgroundIntensity;
	gl_FragColor = texColor;
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}`,Nh=`varying vec3 vWorldDirection;
#include <common>
void main() {
	vWorldDirection = transformDirection( position, modelMatrix );
	#include <begin_vertex>
	#include <project_vertex>
	gl_Position.z = gl_Position.w;
}`,Fh=`uniform samplerCube tCube;
uniform float tFlip;
uniform float opacity;
varying vec3 vWorldDirection;
void main() {
	vec4 texColor = textureCube( tCube, vec3( tFlip * vWorldDirection.x, vWorldDirection.yz ) );
	gl_FragColor = texColor;
	gl_FragColor.a *= opacity;
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}`,Oh=`#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
varying vec2 vHighPrecisionZW;
void main() {
	#include <uv_vertex>
	#include <batching_vertex>
	#include <skinbase_vertex>
	#include <morphinstance_vertex>
	#ifdef USE_DISPLACEMENTMAP
		#include <beginnormal_vertex>
		#include <morphnormal_vertex>
		#include <skinnormal_vertex>
	#endif
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	vHighPrecisionZW = gl_Position.zw;
}`,Bh=`#if DEPTH_PACKING == 3200
	uniform float opacity;
#endif
#include <common>
#include <packing>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
varying vec2 vHighPrecisionZW;
void main() {
	vec4 diffuseColor = vec4( 1.0 );
	#include <clipping_planes_fragment>
	#if DEPTH_PACKING == 3200
		diffuseColor.a = opacity;
	#endif
	#include <map_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <logdepthbuf_fragment>
	#ifdef USE_REVERSED_DEPTH_BUFFER
		float fragCoordZ = vHighPrecisionZW[ 0 ] / vHighPrecisionZW[ 1 ];
	#else
		float fragCoordZ = 0.5 * vHighPrecisionZW[ 0 ] / vHighPrecisionZW[ 1 ] + 0.5;
	#endif
	#if DEPTH_PACKING == 3200
		gl_FragColor = vec4( vec3( 1.0 - fragCoordZ ), opacity );
	#elif DEPTH_PACKING == 3201
		gl_FragColor = packDepthToRGBA( fragCoordZ );
	#elif DEPTH_PACKING == 3202
		gl_FragColor = vec4( packDepthToRGB( fragCoordZ ), 1.0 );
	#elif DEPTH_PACKING == 3203
		gl_FragColor = vec4( packDepthToRG( fragCoordZ ), 0.0, 1.0 );
	#endif
}`,zh=`#define DISTANCE
varying vec3 vWorldPosition;
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <batching_vertex>
	#include <skinbase_vertex>
	#include <morphinstance_vertex>
	#ifdef USE_DISPLACEMENTMAP
		#include <beginnormal_vertex>
		#include <morphnormal_vertex>
		#include <skinnormal_vertex>
	#endif
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <worldpos_vertex>
	#include <clipping_planes_vertex>
	vWorldPosition = worldPosition.xyz;
}`,kh=`#define DISTANCE
uniform vec3 referencePosition;
uniform float nearDistance;
uniform float farDistance;
varying vec3 vWorldPosition;
#include <common>
#include <packing>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <clipping_planes_pars_fragment>
void main () {
	vec4 diffuseColor = vec4( 1.0 );
	#include <clipping_planes_fragment>
	#include <map_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	float dist = length( vWorldPosition - referencePosition );
	dist = ( dist - nearDistance ) / ( farDistance - nearDistance );
	dist = saturate( dist );
	gl_FragColor = packDepthToRGBA( dist );
}`,Vh=`varying vec3 vWorldDirection;
#include <common>
void main() {
	vWorldDirection = transformDirection( position, modelMatrix );
	#include <begin_vertex>
	#include <project_vertex>
}`,Hh=`uniform sampler2D tEquirect;
varying vec3 vWorldDirection;
#include <common>
void main() {
	vec3 direction = normalize( vWorldDirection );
	vec2 sampleUV = equirectUv( direction );
	gl_FragColor = texture2D( tEquirect, sampleUV );
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}`,Gh=`uniform float scale;
attribute float lineDistance;
varying float vLineDistance;
#include <common>
#include <uv_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <morphtarget_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	vLineDistance = scale * lineDistance;
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	#include <fog_vertex>
}`,Wh=`uniform vec3 diffuse;
uniform float opacity;
uniform float dashSize;
uniform float totalSize;
varying float vLineDistance;
#include <common>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <fog_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	if ( mod( vLineDistance, totalSize ) > dashSize ) {
		discard;
	}
	vec3 outgoingLight = vec3( 0.0 );
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	outgoingLight = diffuseColor.rgb;
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
}`,Xh=`#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <envmap_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#if defined ( USE_ENVMAP ) || defined ( USE_SKINNING )
		#include <beginnormal_vertex>
		#include <morphnormal_vertex>
		#include <skinbase_vertex>
		#include <skinnormal_vertex>
		#include <defaultnormal_vertex>
	#endif
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	#include <worldpos_vertex>
	#include <envmap_vertex>
	#include <fog_vertex>
}`,qh=`uniform vec3 diffuse;
uniform float opacity;
#ifndef FLAT_SHADED
	varying vec3 vNormal;
#endif
#include <common>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <aomap_pars_fragment>
#include <lightmap_pars_fragment>
#include <envmap_common_pars_fragment>
#include <envmap_pars_fragment>
#include <fog_pars_fragment>
#include <specularmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <specularmap_fragment>
	ReflectedLight reflectedLight = ReflectedLight( vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ) );
	#ifdef USE_LIGHTMAP
		vec4 lightMapTexel = texture2D( lightMap, vLightMapUv );
		reflectedLight.indirectDiffuse += lightMapTexel.rgb * lightMapIntensity * RECIPROCAL_PI;
	#else
		reflectedLight.indirectDiffuse += vec3( 1.0 );
	#endif
	#include <aomap_fragment>
	reflectedLight.indirectDiffuse *= diffuseColor.rgb;
	vec3 outgoingLight = reflectedLight.indirectDiffuse;
	#include <envmap_fragment>
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,Yh=`#define LAMBERT
varying vec3 vViewPosition;
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <envmap_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <shadowmap_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	vViewPosition = - mvPosition.xyz;
	#include <worldpos_vertex>
	#include <envmap_vertex>
	#include <shadowmap_vertex>
	#include <fog_vertex>
}`,Zh=`#define LAMBERT
uniform vec3 diffuse;
uniform vec3 emissive;
uniform float opacity;
#include <common>
#include <packing>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <aomap_pars_fragment>
#include <lightmap_pars_fragment>
#include <emissivemap_pars_fragment>
#include <envmap_common_pars_fragment>
#include <envmap_pars_fragment>
#include <fog_pars_fragment>
#include <bsdfs>
#include <lights_pars_begin>
#include <normal_pars_fragment>
#include <lights_lambert_pars_fragment>
#include <shadowmap_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <specularmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	ReflectedLight reflectedLight = ReflectedLight( vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ) );
	vec3 totalEmissiveRadiance = emissive;
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <specularmap_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	#include <emissivemap_fragment>
	#include <lights_lambert_fragment>
	#include <lights_fragment_begin>
	#include <lights_fragment_maps>
	#include <lights_fragment_end>
	#include <aomap_fragment>
	vec3 outgoingLight = reflectedLight.directDiffuse + reflectedLight.indirectDiffuse + totalEmissiveRadiance;
	#include <envmap_fragment>
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,Jh=`#define MATCAP
varying vec3 vViewPosition;
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <color_pars_vertex>
#include <displacementmap_pars_vertex>
#include <fog_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	#include <fog_vertex>
	vViewPosition = - mvPosition.xyz;
}`,$h=`#define MATCAP
uniform vec3 diffuse;
uniform float opacity;
uniform sampler2D matcap;
varying vec3 vViewPosition;
#include <common>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <fog_pars_fragment>
#include <normal_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	vec3 viewDir = normalize( vViewPosition );
	vec3 x = normalize( vec3( viewDir.z, 0.0, - viewDir.x ) );
	vec3 y = cross( viewDir, x );
	vec2 uv = vec2( dot( x, normal ), dot( y, normal ) ) * 0.495 + 0.5;
	#ifdef USE_MATCAP
		vec4 matcapColor = texture2D( matcap, uv );
	#else
		vec4 matcapColor = vec4( vec3( mix( 0.2, 0.8, uv.y ) ), 1.0 );
	#endif
	vec3 outgoingLight = diffuseColor.rgb * matcapColor.rgb;
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,Kh=`#define NORMAL
#if defined( FLAT_SHADED ) || defined( USE_BUMPMAP ) || defined( USE_NORMALMAP_TANGENTSPACE )
	varying vec3 vViewPosition;
#endif
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphinstance_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
#if defined( FLAT_SHADED ) || defined( USE_BUMPMAP ) || defined( USE_NORMALMAP_TANGENTSPACE )
	vViewPosition = - mvPosition.xyz;
#endif
}`,jh=`#define NORMAL
uniform float opacity;
#if defined( FLAT_SHADED ) || defined( USE_BUMPMAP ) || defined( USE_NORMALMAP_TANGENTSPACE )
	varying vec3 vViewPosition;
#endif
#include <packing>
#include <uv_pars_fragment>
#include <normal_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( 0.0, 0.0, 0.0, opacity );
	#include <clipping_planes_fragment>
	#include <logdepthbuf_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	gl_FragColor = vec4( packNormalToRGB( normal ), diffuseColor.a );
	#ifdef OPAQUE
		gl_FragColor.a = 1.0;
	#endif
}`,Qh=`#define PHONG
varying vec3 vViewPosition;
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <envmap_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <shadowmap_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphinstance_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	vViewPosition = - mvPosition.xyz;
	#include <worldpos_vertex>
	#include <envmap_vertex>
	#include <shadowmap_vertex>
	#include <fog_vertex>
}`,tu=`#define PHONG
uniform vec3 diffuse;
uniform vec3 emissive;
uniform vec3 specular;
uniform float shininess;
uniform float opacity;
#include <common>
#include <packing>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <aomap_pars_fragment>
#include <lightmap_pars_fragment>
#include <emissivemap_pars_fragment>
#include <envmap_common_pars_fragment>
#include <envmap_pars_fragment>
#include <fog_pars_fragment>
#include <bsdfs>
#include <lights_pars_begin>
#include <normal_pars_fragment>
#include <lights_phong_pars_fragment>
#include <shadowmap_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <specularmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	ReflectedLight reflectedLight = ReflectedLight( vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ) );
	vec3 totalEmissiveRadiance = emissive;
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <specularmap_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	#include <emissivemap_fragment>
	#include <lights_phong_fragment>
	#include <lights_fragment_begin>
	#include <lights_fragment_maps>
	#include <lights_fragment_end>
	#include <aomap_fragment>
	vec3 outgoingLight = reflectedLight.directDiffuse + reflectedLight.indirectDiffuse + reflectedLight.directSpecular + reflectedLight.indirectSpecular + totalEmissiveRadiance;
	#include <envmap_fragment>
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,eu=`#define STANDARD
varying vec3 vViewPosition;
#ifdef USE_TRANSMISSION
	varying vec3 vWorldPosition;
#endif
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <shadowmap_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	vViewPosition = - mvPosition.xyz;
	#include <worldpos_vertex>
	#include <shadowmap_vertex>
	#include <fog_vertex>
#ifdef USE_TRANSMISSION
	vWorldPosition = worldPosition.xyz;
#endif
}`,nu=`#define STANDARD
#ifdef PHYSICAL
	#define IOR
	#define USE_SPECULAR
#endif
uniform vec3 diffuse;
uniform vec3 emissive;
uniform float roughness;
uniform float metalness;
uniform float opacity;
#ifdef IOR
	uniform float ior;
#endif
#ifdef USE_SPECULAR
	uniform float specularIntensity;
	uniform vec3 specularColor;
	#ifdef USE_SPECULAR_COLORMAP
		uniform sampler2D specularColorMap;
	#endif
	#ifdef USE_SPECULAR_INTENSITYMAP
		uniform sampler2D specularIntensityMap;
	#endif
#endif
#ifdef USE_CLEARCOAT
	uniform float clearcoat;
	uniform float clearcoatRoughness;
#endif
#ifdef USE_DISPERSION
	uniform float dispersion;
#endif
#ifdef USE_IRIDESCENCE
	uniform float iridescence;
	uniform float iridescenceIOR;
	uniform float iridescenceThicknessMinimum;
	uniform float iridescenceThicknessMaximum;
#endif
#ifdef USE_SHEEN
	uniform vec3 sheenColor;
	uniform float sheenRoughness;
	#ifdef USE_SHEEN_COLORMAP
		uniform sampler2D sheenColorMap;
	#endif
	#ifdef USE_SHEEN_ROUGHNESSMAP
		uniform sampler2D sheenRoughnessMap;
	#endif
#endif
#ifdef USE_ANISOTROPY
	uniform vec2 anisotropyVector;
	#ifdef USE_ANISOTROPYMAP
		uniform sampler2D anisotropyMap;
	#endif
#endif
varying vec3 vViewPosition;
#include <common>
#include <packing>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <aomap_pars_fragment>
#include <lightmap_pars_fragment>
#include <emissivemap_pars_fragment>
#include <iridescence_fragment>
#include <cube_uv_reflection_fragment>
#include <envmap_common_pars_fragment>
#include <envmap_physical_pars_fragment>
#include <fog_pars_fragment>
#include <lights_pars_begin>
#include <normal_pars_fragment>
#include <lights_physical_pars_fragment>
#include <transmission_pars_fragment>
#include <shadowmap_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <clearcoat_pars_fragment>
#include <iridescence_pars_fragment>
#include <roughnessmap_pars_fragment>
#include <metalnessmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	ReflectedLight reflectedLight = ReflectedLight( vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ) );
	vec3 totalEmissiveRadiance = emissive;
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <roughnessmap_fragment>
	#include <metalnessmap_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	#include <clearcoat_normal_fragment_begin>
	#include <clearcoat_normal_fragment_maps>
	#include <emissivemap_fragment>
	#include <lights_physical_fragment>
	#include <lights_fragment_begin>
	#include <lights_fragment_maps>
	#include <lights_fragment_end>
	#include <aomap_fragment>
	vec3 totalDiffuse = reflectedLight.directDiffuse + reflectedLight.indirectDiffuse;
	vec3 totalSpecular = reflectedLight.directSpecular + reflectedLight.indirectSpecular;
	#include <transmission_fragment>
	vec3 outgoingLight = totalDiffuse + totalSpecular + totalEmissiveRadiance;
	#ifdef USE_SHEEN
		float sheenEnergyComp = 1.0 - 0.157 * max3( material.sheenColor );
		outgoingLight = outgoingLight * sheenEnergyComp + sheenSpecularDirect + sheenSpecularIndirect;
	#endif
	#ifdef USE_CLEARCOAT
		float dotNVcc = saturate( dot( geometryClearcoatNormal, geometryViewDir ) );
		vec3 Fcc = F_Schlick( material.clearcoatF0, material.clearcoatF90, dotNVcc );
		outgoingLight = outgoingLight * ( 1.0 - material.clearcoat * Fcc ) + ( clearcoatSpecularDirect + clearcoatSpecularIndirect ) * material.clearcoat;
	#endif
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,iu=`#define TOON
varying vec3 vViewPosition;
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <shadowmap_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	vViewPosition = - mvPosition.xyz;
	#include <worldpos_vertex>
	#include <shadowmap_vertex>
	#include <fog_vertex>
}`,su=`#define TOON
uniform vec3 diffuse;
uniform vec3 emissive;
uniform float opacity;
#include <common>
#include <packing>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <aomap_pars_fragment>
#include <lightmap_pars_fragment>
#include <emissivemap_pars_fragment>
#include <gradientmap_pars_fragment>
#include <fog_pars_fragment>
#include <bsdfs>
#include <lights_pars_begin>
#include <normal_pars_fragment>
#include <lights_toon_pars_fragment>
#include <shadowmap_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	ReflectedLight reflectedLight = ReflectedLight( vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ) );
	vec3 totalEmissiveRadiance = emissive;
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	#include <emissivemap_fragment>
	#include <lights_toon_fragment>
	#include <lights_fragment_begin>
	#include <lights_fragment_maps>
	#include <lights_fragment_end>
	#include <aomap_fragment>
	vec3 outgoingLight = reflectedLight.directDiffuse + reflectedLight.indirectDiffuse + totalEmissiveRadiance;
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,ru=`uniform float size;
uniform float scale;
#include <common>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <morphtarget_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
#ifdef USE_POINTS_UV
	varying vec2 vUv;
	uniform mat3 uvTransform;
#endif
void main() {
	#ifdef USE_POINTS_UV
		vUv = ( uvTransform * vec3( uv, 1 ) ).xy;
	#endif
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <project_vertex>
	gl_PointSize = size;
	#ifdef USE_SIZEATTENUATION
		bool isPerspective = isPerspectiveMatrix( projectionMatrix );
		if ( isPerspective ) gl_PointSize *= ( scale / - mvPosition.z );
	#endif
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	#include <worldpos_vertex>
	#include <fog_vertex>
}`,au=`uniform vec3 diffuse;
uniform float opacity;
#include <common>
#include <color_pars_fragment>
#include <map_particle_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <fog_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	vec3 outgoingLight = vec3( 0.0 );
	#include <logdepthbuf_fragment>
	#include <map_particle_fragment>
	#include <color_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	outgoingLight = diffuseColor.rgb;
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
}`,ou=`#include <common>
#include <batching_pars_vertex>
#include <fog_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <shadowmap_pars_vertex>
void main() {
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphinstance_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <worldpos_vertex>
	#include <shadowmap_vertex>
	#include <fog_vertex>
}`,lu=`uniform vec3 color;
uniform float opacity;
#include <common>
#include <packing>
#include <fog_pars_fragment>
#include <bsdfs>
#include <lights_pars_begin>
#include <logdepthbuf_pars_fragment>
#include <shadowmap_pars_fragment>
#include <shadowmask_pars_fragment>
void main() {
	#include <logdepthbuf_fragment>
	gl_FragColor = vec4( color, opacity * ( 1.0 - getShadowMask() ) );
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
}`,cu=`uniform float rotation;
uniform vec2 center;
#include <common>
#include <uv_pars_vertex>
#include <fog_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	vec4 mvPosition = modelViewMatrix[ 3 ];
	vec2 scale = vec2( length( modelMatrix[ 0 ].xyz ), length( modelMatrix[ 1 ].xyz ) );
	#ifndef USE_SIZEATTENUATION
		bool isPerspective = isPerspectiveMatrix( projectionMatrix );
		if ( isPerspective ) scale *= - mvPosition.z;
	#endif
	vec2 alignedPosition = ( position.xy - ( center - vec2( 0.5 ) ) ) * scale;
	vec2 rotatedPosition;
	rotatedPosition.x = cos( rotation ) * alignedPosition.x - sin( rotation ) * alignedPosition.y;
	rotatedPosition.y = sin( rotation ) * alignedPosition.x + cos( rotation ) * alignedPosition.y;
	mvPosition.xy += rotatedPosition;
	gl_Position = projectionMatrix * mvPosition;
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	#include <fog_vertex>
}`,hu=`uniform vec3 diffuse;
uniform float opacity;
#include <common>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <fog_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	vec3 outgoingLight = vec3( 0.0 );
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	outgoingLight = diffuseColor.rgb;
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
}`,Ft={alphahash_fragment:Dc,alphahash_pars_fragment:Lc,alphamap_fragment:Uc,alphamap_pars_fragment:Nc,alphatest_fragment:Fc,alphatest_pars_fragment:Oc,aomap_fragment:Bc,aomap_pars_fragment:zc,batching_pars_vertex:kc,batching_vertex:Vc,begin_vertex:Hc,beginnormal_vertex:Gc,bsdfs:Wc,iridescence_fragment:Xc,bumpmap_pars_fragment:qc,clipping_planes_fragment:Yc,clipping_planes_pars_fragment:Zc,clipping_planes_pars_vertex:Jc,clipping_planes_vertex:$c,color_fragment:Kc,color_pars_fragment:jc,color_pars_vertex:Qc,color_vertex:t2,common:e2,cube_uv_reflection_fragment:n2,defaultnormal_vertex:i2,displacementmap_pars_vertex:s2,displacementmap_vertex:r2,emissivemap_fragment:a2,emissivemap_pars_fragment:o2,colorspace_fragment:l2,colorspace_pars_fragment:c2,envmap_fragment:h2,envmap_common_pars_fragment:u2,envmap_pars_fragment:d2,envmap_pars_vertex:f2,envmap_physical_pars_fragment:E2,envmap_vertex:p2,fog_vertex:m2,fog_pars_vertex:g2,fog_fragment:_2,fog_pars_fragment:x2,gradientmap_pars_fragment:y2,lightmap_pars_fragment:v2,lights_lambert_fragment:M2,lights_lambert_pars_fragment:S2,lights_pars_begin:b2,lights_toon_fragment:T2,lights_toon_pars_fragment:w2,lights_phong_fragment:A2,lights_phong_pars_fragment:C2,lights_physical_fragment:R2,lights_physical_pars_fragment:I2,lights_fragment_begin:P2,lights_fragment_maps:D2,lights_fragment_end:L2,logdepthbuf_fragment:U2,logdepthbuf_pars_fragment:N2,logdepthbuf_pars_vertex:F2,logdepthbuf_vertex:O2,map_fragment:B2,map_pars_fragment:z2,map_particle_fragment:k2,map_particle_pars_fragment:V2,metalnessmap_fragment:H2,metalnessmap_pars_fragment:G2,morphinstance_vertex:W2,morphcolor_vertex:X2,morphnormal_vertex:q2,morphtarget_pars_vertex:Y2,morphtarget_vertex:Z2,normal_fragment_begin:J2,normal_fragment_maps:$2,normal_pars_fragment:K2,normal_pars_vertex:j2,normal_vertex:Q2,normalmap_pars_fragment:th,clearcoat_normal_fragment_begin:eh,clearcoat_normal_fragment_maps:nh,clearcoat_pars_fragment:ih,iridescence_pars_fragment:sh,opaque_fragment:rh,packing:ah,premultiplied_alpha_fragment:oh,project_vertex:lh,dithering_fragment:ch,dithering_pars_fragment:hh,roughnessmap_fragment:uh,roughnessmap_pars_fragment:dh,shadowmap_pars_fragment:fh,shadowmap_pars_vertex:ph,shadowmap_vertex:mh,shadowmask_pars_fragment:gh,skinbase_vertex:_h,skinning_pars_vertex:xh,skinning_vertex:yh,skinnormal_vertex:vh,specularmap_fragment:Mh,specularmap_pars_fragment:Sh,tonemapping_fragment:bh,tonemapping_pars_fragment:Eh,transmission_fragment:Th,transmission_pars_fragment:wh,uv_pars_fragment:Ah,uv_pars_vertex:Ch,uv_vertex:Rh,worldpos_vertex:Ih,background_vert:Ph,background_frag:Dh,backgroundCube_vert:Lh,backgroundCube_frag:Uh,cube_vert:Nh,cube_frag:Fh,depth_vert:Oh,depth_frag:Bh,distanceRGBA_vert:zh,distanceRGBA_frag:kh,equirect_vert:Vh,equirect_frag:Hh,linedashed_vert:Gh,linedashed_frag:Wh,meshbasic_vert:Xh,meshbasic_frag:qh,meshlambert_vert:Yh,meshlambert_frag:Zh,meshmatcap_vert:Jh,meshmatcap_frag:$h,meshnormal_vert:Kh,meshnormal_frag:jh,meshphong_vert:Qh,meshphong_frag:tu,meshphysical_vert:eu,meshphysical_frag:nu,meshtoon_vert:iu,meshtoon_frag:su,points_vert:ru,points_frag:au,shadow_vert:ou,shadow_frag:lu,sprite_vert:cu,sprite_frag:hu},st={common:{diffuse:{value:new Ot(16777215)},opacity:{value:1},map:{value:null},mapTransform:{value:new Lt},alphaMap:{value:null},alphaMapTransform:{value:new Lt},alphaTest:{value:0}},specularmap:{specularMap:{value:null},specularMapTransform:{value:new Lt}},envmap:{envMap:{value:null},envMapRotation:{value:new Lt},flipEnvMap:{value:-1},reflectivity:{value:1},ior:{value:1.5},refractionRatio:{value:.98}},aomap:{aoMap:{value:null},aoMapIntensity:{value:1},aoMapTransform:{value:new Lt}},lightmap:{lightMap:{value:null},lightMapIntensity:{value:1},lightMapTransform:{value:new Lt}},bumpmap:{bumpMap:{value:null},bumpMapTransform:{value:new Lt},bumpScale:{value:1}},normalmap:{normalMap:{value:null},normalMapTransform:{value:new Lt},normalScale:{value:new It(1,1)}},displacementmap:{displacementMap:{value:null},displacementMapTransform:{value:new Lt},displacementScale:{value:1},displacementBias:{value:0}},emissivemap:{emissiveMap:{value:null},emissiveMapTransform:{value:new Lt}},metalnessmap:{metalnessMap:{value:null},metalnessMapTransform:{value:new Lt}},roughnessmap:{roughnessMap:{value:null},roughnessMapTransform:{value:new Lt}},gradientmap:{gradientMap:{value:null}},fog:{fogDensity:{value:25e-5},fogNear:{value:1},fogFar:{value:2e3},fogColor:{value:new Ot(16777215)}},lights:{ambientLightColor:{value:[]},lightProbe:{value:[]},directionalLights:{value:[],properties:{direction:{},color:{}}},directionalLightShadows:{value:[],properties:{shadowIntensity:1,shadowBias:{},shadowNormalBias:{},shadowRadius:{},shadowMapSize:{}}},directionalShadowMap:{value:[]},directionalShadowMatrix:{value:[]},spotLights:{value:[],properties:{color:{},position:{},direction:{},distance:{},coneCos:{},penumbraCos:{},decay:{}}},spotLightShadows:{value:[],properties:{shadowIntensity:1,shadowBias:{},shadowNormalBias:{},shadowRadius:{},shadowMapSize:{}}},spotLightMap:{value:[]},spotShadowMap:{value:[]},spotLightMatrix:{value:[]},pointLights:{value:[],properties:{color:{},position:{},decay:{},distance:{}}},pointLightShadows:{value:[],properties:{shadowIntensity:1,shadowBias:{},shadowNormalBias:{},shadowRadius:{},shadowMapSize:{},shadowCameraNear:{},shadowCameraFar:{}}},pointShadowMap:{value:[]},pointShadowMatrix:{value:[]},hemisphereLights:{value:[],properties:{direction:{},skyColor:{},groundColor:{}}},rectAreaLights:{value:[],properties:{color:{},position:{},width:{},height:{}}},ltc_1:{value:null},ltc_2:{value:null}},points:{diffuse:{value:new Ot(16777215)},opacity:{value:1},size:{value:1},scale:{value:1},map:{value:null},alphaMap:{value:null},alphaMapTransform:{value:new Lt},alphaTest:{value:0},uvTransform:{value:new Lt}},sprite:{diffuse:{value:new Ot(16777215)},opacity:{value:1},center:{value:new It(.5,.5)},rotation:{value:0},map:{value:null},mapTransform:{value:new Lt},alphaMap:{value:null},alphaMapTransform:{value:new Lt},alphaTest:{value:0}}},dn={basic:{uniforms:Se([st.common,st.specularmap,st.envmap,st.aomap,st.lightmap,st.fog]),vertexShader:Ft.meshbasic_vert,fragmentShader:Ft.meshbasic_frag},lambert:{uniforms:Se([st.common,st.specularmap,st.envmap,st.aomap,st.lightmap,st.emissivemap,st.bumpmap,st.normalmap,st.displacementmap,st.fog,st.lights,{emissive:{value:new Ot(0)}}]),vertexShader:Ft.meshlambert_vert,fragmentShader:Ft.meshlambert_frag},phong:{uniforms:Se([st.common,st.specularmap,st.envmap,st.aomap,st.lightmap,st.emissivemap,st.bumpmap,st.normalmap,st.displacementmap,st.fog,st.lights,{emissive:{value:new Ot(0)},specular:{value:new Ot(1118481)},shininess:{value:30}}]),vertexShader:Ft.meshphong_vert,fragmentShader:Ft.meshphong_frag},standard:{uniforms:Se([st.common,st.envmap,st.aomap,st.lightmap,st.emissivemap,st.bumpmap,st.normalmap,st.displacementmap,st.roughnessmap,st.metalnessmap,st.fog,st.lights,{emissive:{value:new Ot(0)},roughness:{value:1},metalness:{value:0},envMapIntensity:{value:1}}]),vertexShader:Ft.meshphysical_vert,fragmentShader:Ft.meshphysical_frag},toon:{uniforms:Se([st.common,st.aomap,st.lightmap,st.emissivemap,st.bumpmap,st.normalmap,st.displacementmap,st.gradientmap,st.fog,st.lights,{emissive:{value:new Ot(0)}}]),vertexShader:Ft.meshtoon_vert,fragmentShader:Ft.meshtoon_frag},matcap:{uniforms:Se([st.common,st.bumpmap,st.normalmap,st.displacementmap,st.fog,{matcap:{value:null}}]),vertexShader:Ft.meshmatcap_vert,fragmentShader:Ft.meshmatcap_frag},points:{uniforms:Se([st.points,st.fog]),vertexShader:Ft.points_vert,fragmentShader:Ft.points_frag},dashed:{uniforms:Se([st.common,st.fog,{scale:{value:1},dashSize:{value:1},totalSize:{value:2}}]),vertexShader:Ft.linedashed_vert,fragmentShader:Ft.linedashed_frag},depth:{uniforms:Se([st.common,st.displacementmap]),vertexShader:Ft.depth_vert,fragmentShader:Ft.depth_frag},normal:{uniforms:Se([st.common,st.bumpmap,st.normalmap,st.displacementmap,{opacity:{value:1}}]),vertexShader:Ft.meshnormal_vert,fragmentShader:Ft.meshnormal_frag},sprite:{uniforms:Se([st.sprite,st.fog]),vertexShader:Ft.sprite_vert,fragmentShader:Ft.sprite_frag},background:{uniforms:{uvTransform:{value:new Lt},t2D:{value:null},backgroundIntensity:{value:1}},vertexShader:Ft.background_vert,fragmentShader:Ft.background_frag},backgroundCube:{uniforms:{envMap:{value:null},flipEnvMap:{value:-1},backgroundBlurriness:{value:0},backgroundIntensity:{value:1},backgroundRotation:{value:new Lt}},vertexShader:Ft.backgroundCube_vert,fragmentShader:Ft.backgroundCube_frag},cube:{uniforms:{tCube:{value:null},tFlip:{value:-1},opacity:{value:1}},vertexShader:Ft.cube_vert,fragmentShader:Ft.cube_frag},equirect:{uniforms:{tEquirect:{value:null}},vertexShader:Ft.equirect_vert,fragmentShader:Ft.equirect_frag},distanceRGBA:{uniforms:Se([st.common,st.displacementmap,{referencePosition:{value:new U},nearDistance:{value:1},farDistance:{value:1e3}}]),vertexShader:Ft.distanceRGBA_vert,fragmentShader:Ft.distanceRGBA_frag},shadow:{uniforms:Se([st.lights,st.fog,{color:{value:new Ot(0)},opacity:{value:1}}]),vertexShader:Ft.shadow_vert,fragmentShader:Ft.shadow_frag}};dn.physical={uniforms:Se([dn.standard.uniforms,{clearcoat:{value:0},clearcoatMap:{value:null},clearcoatMapTransform:{value:new Lt},clearcoatNormalMap:{value:null},clearcoatNormalMapTransform:{value:new Lt},clearcoatNormalScale:{value:new It(1,1)},clearcoatRoughness:{value:0},clearcoatRoughnessMap:{value:null},clearcoatRoughnessMapTransform:{value:new Lt},dispersion:{value:0},iridescence:{value:0},iridescenceMap:{value:null},iridescenceMapTransform:{value:new Lt},iridescenceIOR:{value:1.3},iridescenceThicknessMinimum:{value:100},iridescenceThicknessMaximum:{value:400},iridescenceThicknessMap:{value:null},iridescenceThicknessMapTransform:{value:new Lt},sheen:{value:0},sheenColor:{value:new Ot(0)},sheenColorMap:{value:null},sheenColorMapTransform:{value:new Lt},sheenRoughness:{value:1},sheenRoughnessMap:{value:null},sheenRoughnessMapTransform:{value:new Lt},transmission:{value:0},transmissionMap:{value:null},transmissionMapTransform:{value:new Lt},transmissionSamplerSize:{value:new It},transmissionSamplerMap:{value:null},thickness:{value:0},thicknessMap:{value:null},thicknessMapTransform:{value:new Lt},attenuationDistance:{value:0},attenuationColor:{value:new Ot(0)},specularColor:{value:new Ot(1,1,1)},specularColorMap:{value:null},specularColorMapTransform:{value:new Lt},specularIntensity:{value:1},specularIntensityMap:{value:null},specularIntensityMapTransform:{value:new Lt},anisotropyVector:{value:new It},anisotropyMap:{value:null},anisotropyMapTransform:{value:new Lt}}]),vertexShader:Ft.meshphysical_vert,fragmentShader:Ft.meshphysical_frag};var T0={r:0,b:0,g:0},ui=new en,uu=new se;function du(i,t,e,n,s,r,a){let o=new Ot(0),c=r===!0?0:1,l,h,d=null,f=0,p=null;function _(T){let b=T.isScene===!0?T.background:null;return b&&b.isTexture&&(b=(T.backgroundBlurriness>0?e:t).get(b)),b}function y(T){let b=!1,R=_(T);R===null?u(o,c):R&&R.isColor&&(u(R,1),b=!0);let A=i.xr.getEnvironmentBlendMode();A==="additive"?n.buffers.color.setClear(0,0,0,1,a):A==="alpha-blend"&&n.buffers.color.setClear(0,0,0,0,a),(i.autoClear||b)&&(n.buffers.depth.setTest(!0),n.buffers.depth.setMask(!0),n.buffers.color.setMask(!0),i.clear(i.autoClearColor,i.autoClearDepth,i.autoClearStencil))}function m(T,b){let R=_(b);R&&(R.isCubeTexture||R.mapping===Ps)?(h===void 0&&(h=new Te(new Oi(1,1,1),new nn({name:"BackgroundCubeMaterial",uniforms:hi(dn.backgroundCube.uniforms),vertexShader:dn.backgroundCube.vertexShader,fragmentShader:dn.backgroundCube.fragmentShader,side:we,depthTest:!1,depthWrite:!1,fog:!1,allowOverride:!1})),h.geometry.deleteAttribute("normal"),h.geometry.deleteAttribute("uv"),h.onBeforeRender=function(A,P,F){this.matrixWorld.copyPosition(F.matrixWorld)},Object.defineProperty(h.material,"envMap",{get:function(){return this.uniforms.envMap.value}}),s.update(h)),ui.copy(b.backgroundRotation),ui.x*=-1,ui.y*=-1,ui.z*=-1,R.isCubeTexture&&R.isRenderTargetTexture===!1&&(ui.y*=-1,ui.z*=-1),h.material.uniforms.envMap.value=R,h.material.uniforms.flipEnvMap.value=R.isCubeTexture&&R.isRenderTargetTexture===!1?-1:1,h.material.uniforms.backgroundBlurriness.value=b.backgroundBlurriness,h.material.uniforms.backgroundIntensity.value=b.backgroundIntensity,h.material.uniforms.backgroundRotation.value.setFromMatrix4(uu.makeRotationFromEuler(ui)),h.material.toneMapped=Ht.getTransfer(R.colorSpace)!==Yt,(d!==R||f!==R.version||p!==i.toneMapping)&&(h.material.needsUpdate=!0,d=R,f=R.version,p=i.toneMapping),h.layers.enableAll(),T.unshift(h,h.geometry,h.material,0,0,null)):R&&R.isTexture&&(l===void 0&&(l=new Te(new ri(2,2),new nn({name:"BackgroundMaterial",uniforms:hi(dn.background.uniforms),vertexShader:dn.background.vertexShader,fragmentShader:dn.background.fragmentShader,side:Mn,depthTest:!1,depthWrite:!1,fog:!1,allowOverride:!1})),l.geometry.deleteAttribute("normal"),Object.defineProperty(l.material,"map",{get:function(){return this.uniforms.t2D.value}}),s.update(l)),l.material.uniforms.t2D.value=R,l.material.uniforms.backgroundIntensity.value=b.backgroundIntensity,l.material.toneMapped=Ht.getTransfer(R.colorSpace)!==Yt,R.matrixAutoUpdate===!0&&R.updateMatrix(),l.material.uniforms.uvTransform.value.copy(R.matrix),(d!==R||f!==R.version||p!==i.toneMapping)&&(l.material.needsUpdate=!0,d=R,f=R.version,p=i.toneMapping),l.layers.enableAll(),T.unshift(l,l.geometry,l.material,0,0,null))}function u(T,b){T.getRGB(T0,Ga(i)),n.buffers.color.setClear(T0.r,T0.g,T0.b,b,a)}function w(){h!==void 0&&(h.geometry.dispose(),h.material.dispose(),h=void 0),l!==void 0&&(l.geometry.dispose(),l.material.dispose(),l=void 0)}return{getClearColor:function(){return o},setClearColor:function(T,b=1){o.set(T),c=b,u(o,c)},getClearAlpha:function(){return c},setClearAlpha:function(T){c=T,u(o,c)},render:y,addToRenderList:m,dispose:w}}function fu(i,t){let e=i.getParameter(i.MAX_VERTEX_ATTRIBS),n={},s=f(null),r=s,a=!1;function o(v,I,z,H,X){let Z=!1,W=d(H,z,I);r!==W&&(r=W,l(r.object)),Z=p(v,H,z,X),Z&&_(v,H,z,X),X!==null&&t.update(X,i.ELEMENT_ARRAY_BUFFER),(Z||a)&&(a=!1,b(v,I,z,H),X!==null&&i.bindBuffer(i.ELEMENT_ARRAY_BUFFER,t.get(X).buffer))}function c(){return i.createVertexArray()}function l(v){return i.bindVertexArray(v)}function h(v){return i.deleteVertexArray(v)}function d(v,I,z){let H=z.wireframe===!0,X=n[v.id];X===void 0&&(X={},n[v.id]=X);let Z=X[I.id];Z===void 0&&(Z={},X[I.id]=Z);let W=Z[H];return W===void 0&&(W=f(c()),Z[H]=W),W}function f(v){let I=[],z=[],H=[];for(let X=0;X<e;X++)I[X]=0,z[X]=0,H[X]=0;return{geometry:null,program:null,wireframe:!1,newAttributes:I,enabledAttributes:z,attributeDivisors:H,object:v,attributes:{},index:null}}function p(v,I,z,H){let X=r.attributes,Z=I.attributes,W=0,et=z.getAttributes();for(let k in et)if(et[k].location>=0){let ct=X[k],St=Z[k];if(St===void 0&&(k==="instanceMatrix"&&v.instanceMatrix&&(St=v.instanceMatrix),k==="instanceColor"&&v.instanceColor&&(St=v.instanceColor)),ct===void 0||ct.attribute!==St||St&&ct.data!==St.data)return!0;W++}return r.attributesNum!==W||r.index!==H}function _(v,I,z,H){let X={},Z=I.attributes,W=0,et=z.getAttributes();for(let k in et)if(et[k].location>=0){let ct=Z[k];ct===void 0&&(k==="instanceMatrix"&&v.instanceMatrix&&(ct=v.instanceMatrix),k==="instanceColor"&&v.instanceColor&&(ct=v.instanceColor));let St={};St.attribute=ct,ct&&ct.data&&(St.data=ct.data),X[k]=St,W++}r.attributes=X,r.attributesNum=W,r.index=H}function y(){let v=r.newAttributes;for(let I=0,z=v.length;I<z;I++)v[I]=0}function m(v){u(v,0)}function u(v,I){let z=r.newAttributes,H=r.enabledAttributes,X=r.attributeDivisors;z[v]=1,H[v]===0&&(i.enableVertexAttribArray(v),H[v]=1),X[v]!==I&&(i.vertexAttribDivisor(v,I),X[v]=I)}function w(){let v=r.newAttributes,I=r.enabledAttributes;for(let z=0,H=I.length;z<H;z++)I[z]!==v[z]&&(i.disableVertexAttribArray(z),I[z]=0)}function T(v,I,z,H,X,Z,W){W===!0?i.vertexAttribIPointer(v,I,z,X,Z):i.vertexAttribPointer(v,I,z,H,X,Z)}function b(v,I,z,H){y();let X=H.attributes,Z=z.getAttributes(),W=I.defaultAttributeValues;for(let et in Z){let k=Z[et];if(k.location>=0){let rt=X[et];if(rt===void 0&&(et==="instanceMatrix"&&v.instanceMatrix&&(rt=v.instanceMatrix),et==="instanceColor"&&v.instanceColor&&(rt=v.instanceColor)),rt!==void 0){let ct=rt.normalized,St=rt.itemSize,zt=t.get(rt);if(zt===void 0)continue;let Kt=zt.buffer,ee=zt.type,Wt=zt.bytesPerElement,q=ee===i.INT||ee===i.UNSIGNED_INT||rt.gpuType===Xr;if(rt.isInterleavedBufferAttribute){let $=rt.data,dt=$.stride,Rt=rt.offset;if($.isInstancedInterleavedBuffer){for(let Mt=0;Mt<k.locationSize;Mt++)u(k.location+Mt,$.meshPerAttribute);v.isInstancedMesh!==!0&&H._maxInstanceCount===void 0&&(H._maxInstanceCount=$.meshPerAttribute*$.count)}else for(let Mt=0;Mt<k.locationSize;Mt++)m(k.location+Mt);i.bindBuffer(i.ARRAY_BUFFER,Kt);for(let Mt=0;Mt<k.locationSize;Mt++)T(k.location+Mt,St/k.locationSize,ee,ct,dt*Wt,(Rt+St/k.locationSize*Mt)*Wt,q)}else{if(rt.isInstancedBufferAttribute){for(let $=0;$<k.locationSize;$++)u(k.location+$,rt.meshPerAttribute);v.isInstancedMesh!==!0&&H._maxInstanceCount===void 0&&(H._maxInstanceCount=rt.meshPerAttribute*rt.count)}else for(let $=0;$<k.locationSize;$++)m(k.location+$);i.bindBuffer(i.ARRAY_BUFFER,Kt);for(let $=0;$<k.locationSize;$++)T(k.location+$,St/k.locationSize,ee,ct,St*Wt,St/k.locationSize*$*Wt,q)}}else if(W!==void 0){let ct=W[et];if(ct!==void 0)switch(ct.length){case 2:i.vertexAttrib2fv(k.location,ct);break;case 3:i.vertexAttrib3fv(k.location,ct);break;case 4:i.vertexAttrib4fv(k.location,ct);break;default:i.vertexAttrib1fv(k.location,ct)}}}}w()}function R(){F();for(let v in n){let I=n[v];for(let z in I){let H=I[z];for(let X in H)h(H[X].object),delete H[X];delete I[z]}delete n[v]}}function A(v){if(n[v.id]===void 0)return;let I=n[v.id];for(let z in I){let H=I[z];for(let X in H)h(H[X].object),delete H[X];delete I[z]}delete n[v.id]}function P(v){for(let I in n){let z=n[I];if(z[v.id]===void 0)continue;let H=z[v.id];for(let X in H)h(H[X].object),delete H[X];delete z[v.id]}}function F(){M(),a=!0,r!==s&&(r=s,l(r.object))}function M(){s.geometry=null,s.program=null,s.wireframe=!1}return{setup:o,reset:F,resetDefaultState:M,dispose:R,releaseStatesOfGeometry:A,releaseStatesOfProgram:P,initAttributes:y,enableAttribute:m,disableUnusedAttributes:w}}function pu(i,t,e){let n;function s(l){n=l}function r(l,h){i.drawArrays(n,l,h),e.update(h,n,1)}function a(l,h,d){d!==0&&(i.drawArraysInstanced(n,l,h,d),e.update(h,n,d))}function o(l,h,d){if(d===0)return;t.get("WEBGL_multi_draw").multiDrawArraysWEBGL(n,l,0,h,0,d);let p=0;for(let _=0;_<d;_++)p+=h[_];e.update(p,n,1)}function c(l,h,d,f){if(d===0)return;let p=t.get("WEBGL_multi_draw");if(p===null)for(let _=0;_<l.length;_++)a(l[_],h[_],f[_]);else{p.multiDrawArraysInstancedWEBGL(n,l,0,h,0,f,0,d);let _=0;for(let y=0;y<d;y++)_+=h[y]*f[y];e.update(_,n,1)}}this.setMode=s,this.render=r,this.renderInstances=a,this.renderMultiDraw=o,this.renderMultiDrawInstances=c}function mu(i,t,e,n){let s;function r(){if(s!==void 0)return s;if(t.has("EXT_texture_filter_anisotropic")===!0){let P=t.get("EXT_texture_filter_anisotropic");s=i.getParameter(P.MAX_TEXTURE_MAX_ANISOTROPY_EXT)}else s=0;return s}function a(P){return!(P!==Je&&n.convert(P)!==i.getParameter(i.IMPLEMENTATION_COLOR_READ_FORMAT))}function o(P){let F=P===Hi&&(t.has("EXT_color_buffer_half_float")||t.has("EXT_color_buffer_float"));return!(P!==sn&&n.convert(P)!==i.getParameter(i.IMPLEMENTATION_COLOR_READ_TYPE)&&P!==un&&!F)}function c(P){if(P==="highp"){if(i.getShaderPrecisionFormat(i.VERTEX_SHADER,i.HIGH_FLOAT).precision>0&&i.getShaderPrecisionFormat(i.FRAGMENT_SHADER,i.HIGH_FLOAT).precision>0)return"highp";P="mediump"}return P==="mediump"&&i.getShaderPrecisionFormat(i.VERTEX_SHADER,i.MEDIUM_FLOAT).precision>0&&i.getShaderPrecisionFormat(i.FRAGMENT_SHADER,i.MEDIUM_FLOAT).precision>0?"mediump":"lowp"}let l=e.precision!==void 0?e.precision:"highp",h=c(l);h!==l&&(console.warn("THREE.WebGLRenderer:",l,"not supported, using",h,"instead."),l=h);let d=e.logarithmicDepthBuffer===!0,f=e.reversedDepthBuffer===!0&&t.has("EXT_clip_control"),p=i.getParameter(i.MAX_TEXTURE_IMAGE_UNITS),_=i.getParameter(i.MAX_VERTEX_TEXTURE_IMAGE_UNITS),y=i.getParameter(i.MAX_TEXTURE_SIZE),m=i.getParameter(i.MAX_CUBE_MAP_TEXTURE_SIZE),u=i.getParameter(i.MAX_VERTEX_ATTRIBS),w=i.getParameter(i.MAX_VERTEX_UNIFORM_VECTORS),T=i.getParameter(i.MAX_VARYING_VECTORS),b=i.getParameter(i.MAX_FRAGMENT_UNIFORM_VECTORS),R=_>0,A=i.getParameter(i.MAX_SAMPLES);return{isWebGL2:!0,getMaxAnisotropy:r,getMaxPrecision:c,textureFormatReadable:a,textureTypeReadable:o,precision:l,logarithmicDepthBuffer:d,reversedDepthBuffer:f,maxTextures:p,maxVertexTextures:_,maxTextureSize:y,maxCubemapSize:m,maxAttributes:u,maxVertexUniforms:w,maxVaryings:T,maxFragmentUniforms:b,vertexTextures:R,maxSamples:A}}function gu(i){let t=this,e=null,n=0,s=!1,r=!1,a=new We,o=new Lt,c={value:null,needsUpdate:!1};this.uniform=c,this.numPlanes=0,this.numIntersection=0,this.init=function(d,f){let p=d.length!==0||f||n!==0||s;return s=f,n=d.length,p},this.beginShadows=function(){r=!0,h(null)},this.endShadows=function(){r=!1},this.setGlobalState=function(d,f){e=h(d,f,0)},this.setState=function(d,f,p){let _=d.clippingPlanes,y=d.clipIntersection,m=d.clipShadows,u=i.get(d);if(!s||_===null||_.length===0||r&&!m)r?h(null):l();else{let w=r?0:n,T=w*4,b=u.clippingState||null;c.value=b,b=h(_,f,T,p);for(let R=0;R!==T;++R)b[R]=e[R];u.clippingState=b,this.numIntersection=y?this.numPlanes:0,this.numPlanes+=w}};function l(){c.value!==e&&(c.value=e,c.needsUpdate=n>0),t.numPlanes=n,t.numIntersection=0}function h(d,f,p,_){let y=d!==null?d.length:0,m=null;if(y!==0){if(m=c.value,_!==!0||m===null){let u=p+y*4,w=f.matrixWorldInverse;o.getNormalMatrix(w),(m===null||m.length<u)&&(m=new Float32Array(u));for(let T=0,b=p;T!==y;++T,b+=4)a.copy(d[T]).applyMatrix4(w,o),a.normal.toArray(m,b),m[b+3]=a.constant}c.value=m,c.needsUpdate=!0}return t.numPlanes=y,t.numIntersection=0,m}}function _u(i){let t=new WeakMap;function e(a,o){return o===Hr?a.mapping=li:o===Gr&&(a.mapping=ci),a}function n(a){if(a&&a.isTexture){let o=a.mapping;if(o===Hr||o===Gr)if(t.has(a)){let c=t.get(a).texture;return e(c,a.mapping)}else{let c=a.image;if(c&&c.height>0){let l=new xr(c.height);return l.fromEquirectangularTexture(i,a),t.set(a,l),a.addEventListener("dispose",s),e(l.texture,a.mapping)}else return null}}return a}function s(a){let o=a.target;o.removeEventListener("dispose",s);let c=t.get(o);c!==void 0&&(t.delete(o),c.dispose())}function r(){t=new WeakMap}return{get:n,dispose:r}}var Zi=4,G1=[.125,.215,.35,.446,.526,.582],pi=20,Ya=new oi,W1=new Ot,Za=null,Ja=0,$a=0,Ka=!1,fi=(1+Math.sqrt(5))/2,Yi=1/fi,X1=[new U(-fi,Yi,0),new U(fi,Yi,0),new U(-Yi,0,fi),new U(Yi,0,fi),new U(0,fi,-Yi),new U(0,fi,Yi),new U(-1,1,-1),new U(1,1,-1),new U(-1,1,1),new U(1,1,1)],xu=new U,C0=class{constructor(t){this._renderer=t,this._pingPongRenderTarget=null,this._lodMax=0,this._cubeSize=0,this._lodPlanes=[],this._sizeLods=[],this._sigmas=[],this._blurMaterial=null,this._cubemapMaterial=null,this._equirectMaterial=null,this._compileMaterial(this._blurMaterial)}fromScene(t,e=0,n=.1,s=100,r={}){let{size:a=256,position:o=xu}=r;Za=this._renderer.getRenderTarget(),Ja=this._renderer.getActiveCubeFace(),$a=this._renderer.getActiveMipmapLevel(),Ka=this._renderer.xr.enabled,this._renderer.xr.enabled=!1,this._setSize(a);let c=this._allocateTargets();return c.depthBuffer=!0,this._sceneToCubeUV(t,n,s,c,o),e>0&&this._blur(c,0,0,e),this._applyPMREM(c),this._cleanup(c),c}fromEquirectangular(t,e=null){return this._fromTexture(t,e)}fromCubemap(t,e=null){return this._fromTexture(t,e)}compileCubemapShader(){this._cubemapMaterial===null&&(this._cubemapMaterial=Z1(),this._compileMaterial(this._cubemapMaterial))}compileEquirectangularShader(){this._equirectMaterial===null&&(this._equirectMaterial=Y1(),this._compileMaterial(this._equirectMaterial))}dispose(){this._dispose(),this._cubemapMaterial!==null&&this._cubemapMaterial.dispose(),this._equirectMaterial!==null&&this._equirectMaterial.dispose()}_setSize(t){this._lodMax=Math.floor(Math.log2(t)),this._cubeSize=Math.pow(2,this._lodMax)}_dispose(){this._blurMaterial!==null&&this._blurMaterial.dispose(),this._pingPongRenderTarget!==null&&this._pingPongRenderTarget.dispose();for(let t=0;t<this._lodPlanes.length;t++)this._lodPlanes[t].dispose()}_cleanup(t){this._renderer.setRenderTarget(Za,Ja,$a),this._renderer.xr.enabled=Ka,t.scissorTest=!1,w0(t,0,0,t.width,t.height)}_fromTexture(t,e){t.mapping===li||t.mapping===ci?this._setSize(t.image.length===0?16:t.image[0].width||t.image[0].image.width):this._setSize(t.image.width/4),Za=this._renderer.getRenderTarget(),Ja=this._renderer.getActiveCubeFace(),$a=this._renderer.getActiveMipmapLevel(),Ka=this._renderer.xr.enabled,this._renderer.xr.enabled=!1;let n=e||this._allocateTargets();return this._textureToCubeUV(t,n),this._applyPMREM(n),this._cleanup(n),n}_allocateTargets(){let t=3*Math.max(this._cubeSize,112),e=4*this._cubeSize,n={magFilter:tn,minFilter:tn,generateMipmaps:!1,type:Hi,format:Je,colorSpace:ni,depthBuffer:!1},s=q1(t,e,n);if(this._pingPongRenderTarget===null||this._pingPongRenderTarget.width!==t||this._pingPongRenderTarget.height!==e){this._pingPongRenderTarget!==null&&this._dispose(),this._pingPongRenderTarget=q1(t,e,n);let{_lodMax:r}=this;({sizeLods:this._sizeLods,lodPlanes:this._lodPlanes,sigmas:this._sigmas}=yu(r)),this._blurMaterial=vu(r,t,e)}return s}_compileMaterial(t){let e=new Te(this._lodPlanes[0],t);this._renderer.compile(e,Ya)}_sceneToCubeUV(t,e,n,s,r){let c=new Re(90,1,e,n),l=[1,-1,1,1,1,1],h=[1,1,1,-1,-1,-1],d=this._renderer,f=d.autoClear,p=d.toneMapping;d.getClearColor(W1),d.toneMapping=En,d.autoClear=!1,d.state.buffers.depth.getReversed()&&(d.setRenderTarget(s),d.clearDepth(),d.setRenderTarget(null));let y=new Bn({name:"PMREM.Background",side:we,depthWrite:!1,depthTest:!1}),m=new Te(new Oi,y),u=!1,w=t.background;w?w.isColor&&(y.color.copy(w),t.background=null,u=!0):(y.color.copy(W1),u=!0);for(let T=0;T<6;T++){let b=T%3;b===0?(c.up.set(0,l[T],0),c.position.set(r.x,r.y,r.z),c.lookAt(r.x+h[T],r.y,r.z)):b===1?(c.up.set(0,0,l[T]),c.position.set(r.x,r.y,r.z),c.lookAt(r.x,r.y+h[T],r.z)):(c.up.set(0,l[T],0),c.position.set(r.x,r.y,r.z),c.lookAt(r.x,r.y,r.z+h[T]));let R=this._cubeSize;w0(s,b*R,T>2?R:0,R,R),d.setRenderTarget(s),u&&d.render(m,c),d.render(t,c)}m.geometry.dispose(),m.material.dispose(),d.toneMapping=p,d.autoClear=f,t.background=w}_textureToCubeUV(t,e){let n=this._renderer,s=t.mapping===li||t.mapping===ci;s?(this._cubemapMaterial===null&&(this._cubemapMaterial=Z1()),this._cubemapMaterial.uniforms.flipEnvMap.value=t.isRenderTargetTexture===!1?-1:1):this._equirectMaterial===null&&(this._equirectMaterial=Y1());let r=s?this._cubemapMaterial:this._equirectMaterial,a=new Te(this._lodPlanes[0],r),o=r.uniforms;o.envMap.value=t;let c=this._cubeSize;w0(e,0,0,3*c,2*c),n.setRenderTarget(e),n.render(a,Ya)}_applyPMREM(t){let e=this._renderer,n=e.autoClear;e.autoClear=!1;let s=this._lodPlanes.length;for(let r=1;r<s;r++){let a=Math.sqrt(this._sigmas[r]*this._sigmas[r]-this._sigmas[r-1]*this._sigmas[r-1]),o=X1[(s-r-1)%X1.length];this._blur(t,r-1,r,a,o)}e.autoClear=n}_blur(t,e,n,s,r){let a=this._pingPongRenderTarget;this._halfBlur(t,a,e,n,s,"latitudinal",r),this._halfBlur(a,t,n,n,s,"longitudinal",r)}_halfBlur(t,e,n,s,r,a,o){let c=this._renderer,l=this._blurMaterial;a!=="latitudinal"&&a!=="longitudinal"&&console.error("blur direction must be either latitudinal or longitudinal!");let h=3,d=new Te(this._lodPlanes[s],l),f=l.uniforms,p=this._sizeLods[n]-1,_=isFinite(r)?Math.PI/(2*p):2*Math.PI/(2*pi-1),y=r/_,m=isFinite(r)?1+Math.floor(h*y):pi;m>pi&&console.warn(`sigmaRadians, ${r}, is too large and will clip, as it requested ${m} samples when the maximum is set to ${pi}`);let u=[],w=0;for(let P=0;P<pi;++P){let F=P/y,M=Math.exp(-F*F/2);u.push(M),P===0?w+=M:P<m&&(w+=2*M)}for(let P=0;P<u.length;P++)u[P]=u[P]/w;f.envMap.value=t.texture,f.samples.value=m,f.weights.value=u,f.latitudinal.value=a==="latitudinal",o&&(f.poleAxis.value=o);let{_lodMax:T}=this;f.dTheta.value=_,f.mipInt.value=T-n;let b=this._sizeLods[s],R=3*b*(s>T-Zi?s-T+Zi:0),A=4*(this._cubeSize-b);w0(e,R,A,3*b,2*b),c.setRenderTarget(e),c.render(d,Ya)}};function yu(i){let t=[],e=[],n=[],s=i,r=i-Zi+1+G1.length;for(let a=0;a<r;a++){let o=Math.pow(2,s);e.push(o);let c=1/o;a>i-Zi?c=G1[a-i+Zi-1]:a===0&&(c=0),n.push(c);let l=1/(o-2),h=-l,d=1+l,f=[h,h,d,h,d,d,h,h,d,d,h,d],p=6,_=6,y=3,m=2,u=1,w=new Float32Array(y*_*p),T=new Float32Array(m*_*p),b=new Float32Array(u*_*p);for(let A=0;A<p;A++){let P=A%3*2/3-1,F=A>2?0:-1,M=[P,F,0,P+2/3,F,0,P+2/3,F+1,0,P,F,0,P+2/3,F+1,0,P,F+1,0];w.set(M,y*_*A),T.set(f,m*_*A);let v=[A,A,A,A,A,A];b.set(v,u*_*A)}let R=new Ze;R.setAttribute("position",new Oe(w,y)),R.setAttribute("uv",new Oe(T,m)),R.setAttribute("faceIndex",new Oe(b,u)),t.push(R),s>Zi&&s--}return{lodPlanes:t,sizeLods:e,sigmas:n}}function q1(i,t,e){let n=new on(i,t,e);return n.texture.mapping=Ps,n.texture.name="PMREM.cubeUv",n.scissorTest=!0,n}function w0(i,t,e,n,s){i.viewport.set(t,e,n,s),i.scissor.set(t,e,n,s)}function vu(i,t,e){let n=new Float32Array(pi),s=new U(0,1,0);return new nn({name:"SphericalGaussianBlur",defines:{n:pi,CUBEUV_TEXEL_WIDTH:1/t,CUBEUV_TEXEL_HEIGHT:1/e,CUBEUV_MAX_MIP:`${i}.0`},uniforms:{envMap:{value:null},samples:{value:1},weights:{value:n},latitudinal:{value:!1},dTheta:{value:0},mipInt:{value:0},poleAxis:{value:s}},vertexShader:oo(),fragmentShader:`

			precision mediump float;
			precision mediump int;

			varying vec3 vOutputDirection;

			uniform sampler2D envMap;
			uniform int samples;
			uniform float weights[ n ];
			uniform bool latitudinal;
			uniform float dTheta;
			uniform float mipInt;
			uniform vec3 poleAxis;

			#define ENVMAP_TYPE_CUBE_UV
			#include <cube_uv_reflection_fragment>

			vec3 getSample( float theta, vec3 axis ) {

				float cosTheta = cos( theta );
				// Rodrigues' axis-angle rotation
				vec3 sampleDirection = vOutputDirection * cosTheta
					+ cross( axis, vOutputDirection ) * sin( theta )
					+ axis * dot( axis, vOutputDirection ) * ( 1.0 - cosTheta );

				return bilinearCubeUV( envMap, sampleDirection, mipInt );

			}

			void main() {

				vec3 axis = latitudinal ? poleAxis : cross( poleAxis, vOutputDirection );

				if ( all( equal( axis, vec3( 0.0 ) ) ) ) {

					axis = vec3( vOutputDirection.z, 0.0, - vOutputDirection.x );

				}

				axis = normalize( axis );

				gl_FragColor = vec4( 0.0, 0.0, 0.0, 1.0 );
				gl_FragColor.rgb += weights[ 0 ] * getSample( 0.0, axis );

				for ( int i = 1; i < n; i++ ) {

					if ( i >= samples ) {

						break;

					}

					float theta = dTheta * float( i );
					gl_FragColor.rgb += weights[ i ] * getSample( -1.0 * theta, axis );
					gl_FragColor.rgb += weights[ i ] * getSample( theta, axis );

				}

			}
		`,blending:bn,depthTest:!1,depthWrite:!1})}function Y1(){return new nn({name:"EquirectangularToCubeUV",uniforms:{envMap:{value:null}},vertexShader:oo(),fragmentShader:`

			precision mediump float;
			precision mediump int;

			varying vec3 vOutputDirection;

			uniform sampler2D envMap;

			#include <common>

			void main() {

				vec3 outputDirection = normalize( vOutputDirection );
				vec2 uv = equirectUv( outputDirection );

				gl_FragColor = vec4( texture2D ( envMap, uv ).rgb, 1.0 );

			}
		`,blending:bn,depthTest:!1,depthWrite:!1})}function Z1(){return new nn({name:"CubemapToCubeUV",uniforms:{envMap:{value:null},flipEnvMap:{value:-1}},vertexShader:oo(),fragmentShader:`

			precision mediump float;
			precision mediump int;

			uniform float flipEnvMap;

			varying vec3 vOutputDirection;

			uniform samplerCube envMap;

			void main() {

				gl_FragColor = textureCube( envMap, vec3( flipEnvMap * vOutputDirection.x, vOutputDirection.yz ) );

			}
		`,blending:bn,depthTest:!1,depthWrite:!1})}function oo(){return`

		precision mediump float;
		precision mediump int;

		attribute float faceIndex;

		varying vec3 vOutputDirection;

		// RH coordinate system; PMREM face-indexing convention
		vec3 getDirection( vec2 uv, float face ) {

			uv = 2.0 * uv - 1.0;

			vec3 direction = vec3( uv, 1.0 );

			if ( face == 0.0 ) {

				direction = direction.zyx; // ( 1, v, u ) pos x

			} else if ( face == 1.0 ) {

				direction = direction.xzy;
				direction.xz *= -1.0; // ( -u, 1, -v ) pos y

			} else if ( face == 2.0 ) {

				direction.x *= -1.0; // ( -u, v, 1 ) pos z

			} else if ( face == 3.0 ) {

				direction = direction.zyx;
				direction.xz *= -1.0; // ( -1, v, -u ) neg x

			} else if ( face == 4.0 ) {

				direction = direction.xzy;
				direction.xy *= -1.0; // ( -u, -1, v ) neg y

			} else if ( face == 5.0 ) {

				direction.z *= -1.0; // ( u, v, -1 ) neg z

			}

			return direction;

		}

		void main() {

			vOutputDirection = getDirection( uv, faceIndex );
			gl_Position = vec4( position, 1.0 );

		}
	`}function Mu(i){let t=new WeakMap,e=null;function n(o){if(o&&o.isTexture){let c=o.mapping,l=c===Hr||c===Gr,h=c===li||c===ci;if(l||h){let d=t.get(o),f=d!==void 0?d.texture.pmremVersion:0;if(o.isRenderTargetTexture&&o.pmremVersion!==f)return e===null&&(e=new C0(i)),d=l?e.fromEquirectangular(o,d):e.fromCubemap(o,d),d.texture.pmremVersion=o.pmremVersion,t.set(o,d),d.texture;if(d!==void 0)return d.texture;{let p=o.image;return l&&p&&p.height>0||h&&p&&s(p)?(e===null&&(e=new C0(i)),d=l?e.fromEquirectangular(o):e.fromCubemap(o),d.texture.pmremVersion=o.pmremVersion,t.set(o,d),o.addEventListener("dispose",r),d.texture):null}}}return o}function s(o){let c=0,l=6;for(let h=0;h<l;h++)o[h]!==void 0&&c++;return c===l}function r(o){let c=o.target;c.removeEventListener("dispose",r);let l=t.get(c);l!==void 0&&(t.delete(c),l.dispose())}function a(){t=new WeakMap,e!==null&&(e.dispose(),e=null)}return{get:n,dispose:a}}function Su(i){let t={};function e(n){if(t[n]!==void 0)return t[n];let s;switch(n){case"WEBGL_depth_texture":s=i.getExtension("WEBGL_depth_texture")||i.getExtension("MOZ_WEBGL_depth_texture")||i.getExtension("WEBKIT_WEBGL_depth_texture");break;case"EXT_texture_filter_anisotropic":s=i.getExtension("EXT_texture_filter_anisotropic")||i.getExtension("MOZ_EXT_texture_filter_anisotropic")||i.getExtension("WEBKIT_EXT_texture_filter_anisotropic");break;case"WEBGL_compressed_texture_s3tc":s=i.getExtension("WEBGL_compressed_texture_s3tc")||i.getExtension("MOZ_WEBGL_compressed_texture_s3tc")||i.getExtension("WEBKIT_WEBGL_compressed_texture_s3tc");break;case"WEBGL_compressed_texture_pvrtc":s=i.getExtension("WEBGL_compressed_texture_pvrtc")||i.getExtension("WEBKIT_WEBGL_compressed_texture_pvrtc");break;default:s=i.getExtension(n)}return t[n]=s,s}return{has:function(n){return e(n)!==null},init:function(){e("EXT_color_buffer_float"),e("WEBGL_clip_cull_distance"),e("OES_texture_float_linear"),e("EXT_color_buffer_half_float"),e("WEBGL_multisampled_render_to_texture"),e("WEBGL_render_shared_exponent")},get:function(n){let s=e(n);return s===null&&Ni("THREE.WebGLRenderer: "+n+" extension not supported."),s}}}function bu(i,t,e,n){let s={},r=new WeakMap;function a(d){let f=d.target;f.index!==null&&t.remove(f.index);for(let _ in f.attributes)t.remove(f.attributes[_]);f.removeEventListener("dispose",a),delete s[f.id];let p=r.get(f);p&&(t.remove(p),r.delete(f)),n.releaseStatesOfGeometry(f),f.isInstancedBufferGeometry===!0&&delete f._maxInstanceCount,e.memory.geometries--}function o(d,f){return s[f.id]===!0||(f.addEventListener("dispose",a),s[f.id]=!0,e.memory.geometries++),f}function c(d){let f=d.attributes;for(let p in f)t.update(f[p],i.ARRAY_BUFFER)}function l(d){let f=[],p=d.index,_=d.attributes.position,y=0;if(p!==null){let w=p.array;y=p.version;for(let T=0,b=w.length;T<b;T+=3){let R=w[T+0],A=w[T+1],P=w[T+2];f.push(R,A,A,P,P,R)}}else if(_!==void 0){let w=_.array;y=_.version;for(let T=0,b=w.length/3-1;T<b;T+=3){let R=T+0,A=T+1,P=T+2;f.push(R,A,A,P,P,R)}}else return;let m=new(Ha(f)?ms:ps)(f,1);m.version=y;let u=r.get(d);u&&t.remove(u),r.set(d,m)}function h(d){let f=r.get(d);if(f){let p=d.index;p!==null&&f.version<p.version&&l(d)}else l(d);return r.get(d)}return{get:o,update:c,getWireframeAttribute:h}}function Eu(i,t,e){let n;function s(f){n=f}let r,a;function o(f){r=f.type,a=f.bytesPerElement}function c(f,p){i.drawElements(n,p,r,f*a),e.update(p,n,1)}function l(f,p,_){_!==0&&(i.drawElementsInstanced(n,p,r,f*a,_),e.update(p,n,_))}function h(f,p,_){if(_===0)return;t.get("WEBGL_multi_draw").multiDrawElementsWEBGL(n,p,0,r,f,0,_);let m=0;for(let u=0;u<_;u++)m+=p[u];e.update(m,n,1)}function d(f,p,_,y){if(_===0)return;let m=t.get("WEBGL_multi_draw");if(m===null)for(let u=0;u<f.length;u++)l(f[u]/a,p[u],y[u]);else{m.multiDrawElementsInstancedWEBGL(n,p,0,r,f,0,y,0,_);let u=0;for(let w=0;w<_;w++)u+=p[w]*y[w];e.update(u,n,1)}}this.setMode=s,this.setIndex=o,this.render=c,this.renderInstances=l,this.renderMultiDraw=h,this.renderMultiDrawInstances=d}function Tu(i){let t={geometries:0,textures:0},e={frame:0,calls:0,triangles:0,points:0,lines:0};function n(r,a,o){switch(e.calls++,a){case i.TRIANGLES:e.triangles+=o*(r/3);break;case i.LINES:e.lines+=o*(r/2);break;case i.LINE_STRIP:e.lines+=o*(r-1);break;case i.LINE_LOOP:e.lines+=o*r;break;case i.POINTS:e.points+=o*r;break;default:console.error("THREE.WebGLInfo: Unknown draw mode:",a);break}}function s(){e.calls=0,e.triangles=0,e.points=0,e.lines=0}return{memory:t,render:e,programs:null,autoReset:!0,reset:s,update:n}}function wu(i,t,e){let n=new WeakMap,s=new oe;function r(a,o,c){let l=a.morphTargetInfluences,h=o.morphAttributes.position||o.morphAttributes.normal||o.morphAttributes.color,d=h!==void 0?h.length:0,f=n.get(o);if(f===void 0||f.count!==d){let M=function(){P.dispose(),n.delete(o),o.removeEventListener("dispose",M)};f!==void 0&&f.texture.dispose();let p=o.morphAttributes.position!==void 0,_=o.morphAttributes.normal!==void 0,y=o.morphAttributes.color!==void 0,m=o.morphAttributes.position||[],u=o.morphAttributes.normal||[],w=o.morphAttributes.color||[],T=0;p===!0&&(T=1),_===!0&&(T=2),y===!0&&(T=3);let b=o.attributes.position.count*T,R=1;b>t.maxTextureSize&&(R=Math.ceil(b/t.maxTextureSize),b=t.maxTextureSize);let A=new Float32Array(b*R*4*d),P=new ds(A,b,R,d);P.type=un,P.needsUpdate=!0;let F=T*4;for(let v=0;v<d;v++){let I=m[v],z=u[v],H=w[v],X=b*R*4*v;for(let Z=0;Z<I.count;Z++){let W=Z*F;p===!0&&(s.fromBufferAttribute(I,Z),A[X+W+0]=s.x,A[X+W+1]=s.y,A[X+W+2]=s.z,A[X+W+3]=0),_===!0&&(s.fromBufferAttribute(z,Z),A[X+W+4]=s.x,A[X+W+5]=s.y,A[X+W+6]=s.z,A[X+W+7]=0),y===!0&&(s.fromBufferAttribute(H,Z),A[X+W+8]=s.x,A[X+W+9]=s.y,A[X+W+10]=s.z,A[X+W+11]=H.itemSize===4?s.w:1)}}f={count:d,texture:P,size:new It(b,R)},n.set(o,f),o.addEventListener("dispose",M)}if(a.isInstancedMesh===!0&&a.morphTexture!==null)c.getUniforms().setValue(i,"morphTexture",a.morphTexture,e);else{let p=0;for(let y=0;y<l.length;y++)p+=l[y];let _=o.morphTargetsRelative?1:1-p;c.getUniforms().setValue(i,"morphTargetBaseInfluence",_),c.getUniforms().setValue(i,"morphTargetInfluences",l)}c.getUniforms().setValue(i,"morphTargetsTexture",f.texture,e),c.getUniforms().setValue(i,"morphTargetsTextureSize",f.size)}return{update:r}}function Au(i,t,e,n){let s=new WeakMap;function r(c){let l=n.render.frame,h=c.geometry,d=t.get(c,h);if(s.get(d)!==l&&(t.update(d),s.set(d,l)),c.isInstancedMesh&&(c.hasEventListener("dispose",o)===!1&&c.addEventListener("dispose",o),s.get(c)!==l&&(e.update(c.instanceMatrix,i.ARRAY_BUFFER),c.instanceColor!==null&&e.update(c.instanceColor,i.ARRAY_BUFFER),s.set(c,l))),c.isSkinnedMesh){let f=c.skeleton;s.get(f)!==l&&(f.update(),s.set(f,l))}return d}function a(){s=new WeakMap}function o(c){let l=c.target;l.removeEventListener("dispose",o),e.remove(l.instanceMatrix),l.instanceColor!==null&&e.remove(l.instanceColor)}return{update:r,dispose:a}}var fl=new Ie,J1=new Ss(1,1),pl=new ds,ml=new gr,gl=new _s,$1=[],K1=[],j1=new Float32Array(16),Q1=new Float32Array(9),tl=new Float32Array(4);function $i(i,t,e){let n=i[0];if(n<=0||n>0)return i;let s=t*e,r=$1[s];if(r===void 0&&(r=new Float32Array(s),$1[s]=r),t!==0){n.toArray(r,0);for(let a=1,o=0;a!==t;++a)o+=e,i[a].toArray(r,o)}return r}function de(i,t){if(i.length!==t.length)return!1;for(let e=0,n=i.length;e<n;e++)if(i[e]!==t[e])return!1;return!0}function fe(i,t){for(let e=0,n=t.length;e<n;e++)i[e]=t[e]}function I0(i,t){let e=K1[t];e===void 0&&(e=new Int32Array(t),K1[t]=e);for(let n=0;n!==t;++n)e[n]=i.allocateTextureUnit();return e}function Cu(i,t){let e=this.cache;e[0]!==t&&(i.uniform1f(this.addr,t),e[0]=t)}function Ru(i,t){let e=this.cache;if(t.x!==void 0)(e[0]!==t.x||e[1]!==t.y)&&(i.uniform2f(this.addr,t.x,t.y),e[0]=t.x,e[1]=t.y);else{if(de(e,t))return;i.uniform2fv(this.addr,t),fe(e,t)}}function Iu(i,t){let e=this.cache;if(t.x!==void 0)(e[0]!==t.x||e[1]!==t.y||e[2]!==t.z)&&(i.uniform3f(this.addr,t.x,t.y,t.z),e[0]=t.x,e[1]=t.y,e[2]=t.z);else if(t.r!==void 0)(e[0]!==t.r||e[1]!==t.g||e[2]!==t.b)&&(i.uniform3f(this.addr,t.r,t.g,t.b),e[0]=t.r,e[1]=t.g,e[2]=t.b);else{if(de(e,t))return;i.uniform3fv(this.addr,t),fe(e,t)}}function Pu(i,t){let e=this.cache;if(t.x!==void 0)(e[0]!==t.x||e[1]!==t.y||e[2]!==t.z||e[3]!==t.w)&&(i.uniform4f(this.addr,t.x,t.y,t.z,t.w),e[0]=t.x,e[1]=t.y,e[2]=t.z,e[3]=t.w);else{if(de(e,t))return;i.uniform4fv(this.addr,t),fe(e,t)}}function Du(i,t){let e=this.cache,n=t.elements;if(n===void 0){if(de(e,t))return;i.uniformMatrix2fv(this.addr,!1,t),fe(e,t)}else{if(de(e,n))return;tl.set(n),i.uniformMatrix2fv(this.addr,!1,tl),fe(e,n)}}function Lu(i,t){let e=this.cache,n=t.elements;if(n===void 0){if(de(e,t))return;i.uniformMatrix3fv(this.addr,!1,t),fe(e,t)}else{if(de(e,n))return;Q1.set(n),i.uniformMatrix3fv(this.addr,!1,Q1),fe(e,n)}}function Uu(i,t){let e=this.cache,n=t.elements;if(n===void 0){if(de(e,t))return;i.uniformMatrix4fv(this.addr,!1,t),fe(e,t)}else{if(de(e,n))return;j1.set(n),i.uniformMatrix4fv(this.addr,!1,j1),fe(e,n)}}function Nu(i,t){let e=this.cache;e[0]!==t&&(i.uniform1i(this.addr,t),e[0]=t)}function Fu(i,t){let e=this.cache;if(t.x!==void 0)(e[0]!==t.x||e[1]!==t.y)&&(i.uniform2i(this.addr,t.x,t.y),e[0]=t.x,e[1]=t.y);else{if(de(e,t))return;i.uniform2iv(this.addr,t),fe(e,t)}}function Ou(i,t){let e=this.cache;if(t.x!==void 0)(e[0]!==t.x||e[1]!==t.y||e[2]!==t.z)&&(i.uniform3i(this.addr,t.x,t.y,t.z),e[0]=t.x,e[1]=t.y,e[2]=t.z);else{if(de(e,t))return;i.uniform3iv(this.addr,t),fe(e,t)}}function Bu(i,t){let e=this.cache;if(t.x!==void 0)(e[0]!==t.x||e[1]!==t.y||e[2]!==t.z||e[3]!==t.w)&&(i.uniform4i(this.addr,t.x,t.y,t.z,t.w),e[0]=t.x,e[1]=t.y,e[2]=t.z,e[3]=t.w);else{if(de(e,t))return;i.uniform4iv(this.addr,t),fe(e,t)}}function zu(i,t){let e=this.cache;e[0]!==t&&(i.uniform1ui(this.addr,t),e[0]=t)}function ku(i,t){let e=this.cache;if(t.x!==void 0)(e[0]!==t.x||e[1]!==t.y)&&(i.uniform2ui(this.addr,t.x,t.y),e[0]=t.x,e[1]=t.y);else{if(de(e,t))return;i.uniform2uiv(this.addr,t),fe(e,t)}}function Vu(i,t){let e=this.cache;if(t.x!==void 0)(e[0]!==t.x||e[1]!==t.y||e[2]!==t.z)&&(i.uniform3ui(this.addr,t.x,t.y,t.z),e[0]=t.x,e[1]=t.y,e[2]=t.z);else{if(de(e,t))return;i.uniform3uiv(this.addr,t),fe(e,t)}}function Hu(i,t){let e=this.cache;if(t.x!==void 0)(e[0]!==t.x||e[1]!==t.y||e[2]!==t.z||e[3]!==t.w)&&(i.uniform4ui(this.addr,t.x,t.y,t.z,t.w),e[0]=t.x,e[1]=t.y,e[2]=t.z,e[3]=t.w);else{if(de(e,t))return;i.uniform4uiv(this.addr,t),fe(e,t)}}function Gu(i,t,e){let n=this.cache,s=e.allocateTextureUnit();n[0]!==s&&(i.uniform1i(this.addr,s),n[0]=s);let r;this.type===i.SAMPLER_2D_SHADOW?(J1.compareFunction=za,r=J1):r=fl,e.setTexture2D(t||r,s)}function Wu(i,t,e){let n=this.cache,s=e.allocateTextureUnit();n[0]!==s&&(i.uniform1i(this.addr,s),n[0]=s),e.setTexture3D(t||ml,s)}function Xu(i,t,e){let n=this.cache,s=e.allocateTextureUnit();n[0]!==s&&(i.uniform1i(this.addr,s),n[0]=s),e.setTextureCube(t||gl,s)}function qu(i,t,e){let n=this.cache,s=e.allocateTextureUnit();n[0]!==s&&(i.uniform1i(this.addr,s),n[0]=s),e.setTexture2DArray(t||pl,s)}function Yu(i){switch(i){case 5126:return Cu;case 35664:return Ru;case 35665:return Iu;case 35666:return Pu;case 35674:return Du;case 35675:return Lu;case 35676:return Uu;case 5124:case 35670:return Nu;case 35667:case 35671:return Fu;case 35668:case 35672:return Ou;case 35669:case 35673:return Bu;case 5125:return zu;case 36294:return ku;case 36295:return Vu;case 36296:return Hu;case 35678:case 36198:case 36298:case 36306:case 35682:return Gu;case 35679:case 36299:case 36307:return Wu;case 35680:case 36300:case 36308:case 36293:return Xu;case 36289:case 36303:case 36311:case 36292:return qu}}function Zu(i,t){i.uniform1fv(this.addr,t)}function Ju(i,t){let e=$i(t,this.size,2);i.uniform2fv(this.addr,e)}function $u(i,t){let e=$i(t,this.size,3);i.uniform3fv(this.addr,e)}function Ku(i,t){let e=$i(t,this.size,4);i.uniform4fv(this.addr,e)}function ju(i,t){let e=$i(t,this.size,4);i.uniformMatrix2fv(this.addr,!1,e)}function Qu(i,t){let e=$i(t,this.size,9);i.uniformMatrix3fv(this.addr,!1,e)}function td(i,t){let e=$i(t,this.size,16);i.uniformMatrix4fv(this.addr,!1,e)}function ed(i,t){i.uniform1iv(this.addr,t)}function nd(i,t){i.uniform2iv(this.addr,t)}function id(i,t){i.uniform3iv(this.addr,t)}function sd(i,t){i.uniform4iv(this.addr,t)}function rd(i,t){i.uniform1uiv(this.addr,t)}function ad(i,t){i.uniform2uiv(this.addr,t)}function od(i,t){i.uniform3uiv(this.addr,t)}function ld(i,t){i.uniform4uiv(this.addr,t)}function cd(i,t,e){let n=this.cache,s=t.length,r=I0(e,s);de(n,r)||(i.uniform1iv(this.addr,r),fe(n,r));for(let a=0;a!==s;++a)e.setTexture2D(t[a]||fl,r[a])}function hd(i,t,e){let n=this.cache,s=t.length,r=I0(e,s);de(n,r)||(i.uniform1iv(this.addr,r),fe(n,r));for(let a=0;a!==s;++a)e.setTexture3D(t[a]||ml,r[a])}function ud(i,t,e){let n=this.cache,s=t.length,r=I0(e,s);de(n,r)||(i.uniform1iv(this.addr,r),fe(n,r));for(let a=0;a!==s;++a)e.setTextureCube(t[a]||gl,r[a])}function dd(i,t,e){let n=this.cache,s=t.length,r=I0(e,s);de(n,r)||(i.uniform1iv(this.addr,r),fe(n,r));for(let a=0;a!==s;++a)e.setTexture2DArray(t[a]||pl,r[a])}function fd(i){switch(i){case 5126:return Zu;case 35664:return Ju;case 35665:return $u;case 35666:return Ku;case 35674:return ju;case 35675:return Qu;case 35676:return td;case 5124:case 35670:return ed;case 35667:case 35671:return nd;case 35668:case 35672:return id;case 35669:case 35673:return sd;case 5125:return rd;case 36294:return ad;case 36295:return od;case 36296:return ld;case 35678:case 36198:case 36298:case 36306:case 35682:return cd;case 35679:case 36299:case 36307:return hd;case 35680:case 36300:case 36308:case 36293:return ud;case 36289:case 36303:case 36311:case 36292:return dd}}var Qa=class{constructor(t,e,n){this.id=t,this.addr=n,this.cache=[],this.type=e.type,this.setValue=Yu(e.type)}},to=class{constructor(t,e,n){this.id=t,this.addr=n,this.cache=[],this.type=e.type,this.size=e.size,this.setValue=fd(e.type)}},eo=class{constructor(t){this.id=t,this.seq=[],this.map={}}setValue(t,e,n){let s=this.seq;for(let r=0,a=s.length;r!==a;++r){let o=s[r];o.setValue(t,e[o.id],n)}}},ja=/(\w+)(\])?(\[|\.)?/g;function el(i,t){i.seq.push(t),i.map[t.id]=t}function pd(i,t,e){let n=i.name,s=n.length;for(ja.lastIndex=0;;){let r=ja.exec(n),a=ja.lastIndex,o=r[1],c=r[2]==="]",l=r[3];if(c&&(o=o|0),l===void 0||l==="["&&a+2===s){el(e,l===void 0?new Qa(o,i,t):new to(o,i,t));break}else{let d=e.map[o];d===void 0&&(d=new eo(o),el(e,d)),e=d}}}var Ji=class{constructor(t,e){this.seq=[],this.map={};let n=t.getProgramParameter(e,t.ACTIVE_UNIFORMS);for(let s=0;s<n;++s){let r=t.getActiveUniform(e,s),a=t.getUniformLocation(e,r.name);pd(r,a,this)}}setValue(t,e,n,s){let r=this.map[e];r!==void 0&&r.setValue(t,n,s)}setOptional(t,e,n){let s=e[n];s!==void 0&&this.setValue(t,n,s)}static upload(t,e,n,s){for(let r=0,a=e.length;r!==a;++r){let o=e[r],c=n[o.id];c.needsUpdate!==!1&&o.setValue(t,c.value,s)}}static seqWithValue(t,e){let n=[];for(let s=0,r=t.length;s!==r;++s){let a=t[s];a.id in e&&n.push(a)}return n}};function nl(i,t,e){let n=i.createShader(t);return i.shaderSource(n,e),i.compileShader(n),n}var md=37297,gd=0;function _d(i,t){let e=i.split(`
`),n=[],s=Math.max(t-6,0),r=Math.min(t+6,e.length);for(let a=s;a<r;a++){let o=a+1;n.push(`${o===t?">":" "} ${o}: ${e[a]}`)}return n.join(`
`)}var il=new Lt;function xd(i){Ht._getMatrix(il,Ht.workingColorSpace,i);let t=`mat3( ${il.elements.map(e=>e.toFixed(4))} )`;switch(Ht.getTransfer(i)){case cs:return[t,"LinearTransferOETF"];case Yt:return[t,"sRGBTransferOETF"];default:return console.warn("THREE.WebGLProgram: Unsupported color space: ",i),[t,"LinearTransferOETF"]}}function sl(i,t,e){let n=i.getShaderParameter(t,i.COMPILE_STATUS),r=(i.getShaderInfoLog(t)||"").trim();if(n&&r==="")return"";let a=/ERROR: 0:(\d+)/.exec(r);if(a){let o=parseInt(a[1]);return e.toUpperCase()+`

`+r+`

`+_d(i.getShaderSource(t),o)}else return r}function yd(i,t){let e=xd(t);return[`vec4 ${i}( vec4 value ) {`,`	return ${e[1]}( vec4( value.rgb * ${e[0]}, value.a ) );`,"}"].join(`
`)}function vd(i,t){let e;switch(t){case v1:e="Linear";break;case M1:e="Reinhard";break;case S1:e="Cineon";break;case b1:e="ACESFilmic";break;case T1:e="AgX";break;case w1:e="Neutral";break;case E1:e="Custom";break;default:console.warn("THREE.WebGLProgram: Unsupported toneMapping:",t),e="Linear"}return"vec3 "+i+"( vec3 color ) { return "+e+"ToneMapping( color ); }"}var A0=new U;function Md(){Ht.getLuminanceCoefficients(A0);let i=A0.x.toFixed(4),t=A0.y.toFixed(4),e=A0.z.toFixed(4);return["float luminance( const in vec3 rgb ) {",`	const vec3 weights = vec3( ${i}, ${t}, ${e} );`,"	return dot( weights, rgb );","}"].join(`
`)}function Sd(i){return[i.extensionClipCullDistance?"#extension GL_ANGLE_clip_cull_distance : require":"",i.extensionMultiDraw?"#extension GL_ANGLE_multi_draw : require":""].filter(Os).join(`
`)}function bd(i){let t=[];for(let e in i){let n=i[e];n!==!1&&t.push("#define "+e+" "+n)}return t.join(`
`)}function Ed(i,t){let e={},n=i.getProgramParameter(t,i.ACTIVE_ATTRIBUTES);for(let s=0;s<n;s++){let r=i.getActiveAttrib(t,s),a=r.name,o=1;r.type===i.FLOAT_MAT2&&(o=2),r.type===i.FLOAT_MAT3&&(o=3),r.type===i.FLOAT_MAT4&&(o=4),e[a]={type:r.type,location:i.getAttribLocation(t,a),locationSize:o}}return e}function Os(i){return i!==""}function rl(i,t){let e=t.numSpotLightShadows+t.numSpotLightMaps-t.numSpotLightShadowsWithMaps;return i.replace(/NUM_DIR_LIGHTS/g,t.numDirLights).replace(/NUM_SPOT_LIGHTS/g,t.numSpotLights).replace(/NUM_SPOT_LIGHT_MAPS/g,t.numSpotLightMaps).replace(/NUM_SPOT_LIGHT_COORDS/g,e).replace(/NUM_RECT_AREA_LIGHTS/g,t.numRectAreaLights).replace(/NUM_POINT_LIGHTS/g,t.numPointLights).replace(/NUM_HEMI_LIGHTS/g,t.numHemiLights).replace(/NUM_DIR_LIGHT_SHADOWS/g,t.numDirLightShadows).replace(/NUM_SPOT_LIGHT_SHADOWS_WITH_MAPS/g,t.numSpotLightShadowsWithMaps).replace(/NUM_SPOT_LIGHT_SHADOWS/g,t.numSpotLightShadows).replace(/NUM_POINT_LIGHT_SHADOWS/g,t.numPointLightShadows)}function al(i,t){return i.replace(/NUM_CLIPPING_PLANES/g,t.numClippingPlanes).replace(/UNION_CLIPPING_PLANES/g,t.numClippingPlanes-t.numClipIntersection)}var Td=/^[ \t]*#include +<([\w\d./]+)>/gm;function no(i){return i.replace(Td,Ad)}var wd=new Map;function Ad(i,t){let e=Ft[t];if(e===void 0){let n=wd.get(t);if(n!==void 0)e=Ft[n],console.warn('THREE.WebGLRenderer: Shader chunk "%s" has been deprecated. Use "%s" instead.',t,n);else throw new Error("Can not resolve #include <"+t+">")}return no(e)}var Cd=/#pragma unroll_loop_start\s+for\s*\(\s*int\s+i\s*=\s*(\d+)\s*;\s*i\s*<\s*(\d+)\s*;\s*i\s*\+\+\s*\)\s*{([\s\S]+?)}\s+#pragma unroll_loop_end/g;function ol(i){return i.replace(Cd,Rd)}function Rd(i,t,e,n){let s="";for(let r=parseInt(t);r<parseInt(e);r++)s+=n.replace(/\[\s*i\s*\]/g,"[ "+r+" ]").replace(/UNROLLED_LOOP_INDEX/g,r);return s}function ll(i){let t=`precision ${i.precision} float;
	precision ${i.precision} int;
	precision ${i.precision} sampler2D;
	precision ${i.precision} samplerCube;
	precision ${i.precision} sampler3D;
	precision ${i.precision} sampler2DArray;
	precision ${i.precision} sampler2DShadow;
	precision ${i.precision} samplerCubeShadow;
	precision ${i.precision} sampler2DArrayShadow;
	precision ${i.precision} isampler2D;
	precision ${i.precision} isampler3D;
	precision ${i.precision} isamplerCube;
	precision ${i.precision} isampler2DArray;
	precision ${i.precision} usampler2D;
	precision ${i.precision} usampler3D;
	precision ${i.precision} usamplerCube;
	precision ${i.precision} usampler2DArray;
	`;return i.precision==="highp"?t+=`
#define HIGH_PRECISION`:i.precision==="mediump"?t+=`
#define MEDIUM_PRECISION`:i.precision==="lowp"&&(t+=`
#define LOW_PRECISION`),t}function Id(i){let t="SHADOWMAP_TYPE_BASIC";return i.shadowMapType===Ea?t="SHADOWMAP_TYPE_PCF":i.shadowMapType===Qo?t="SHADOWMAP_TYPE_PCF_SOFT":i.shadowMapType===cn&&(t="SHADOWMAP_TYPE_VSM"),t}function Pd(i){let t="ENVMAP_TYPE_CUBE";if(i.envMap)switch(i.envMapMode){case li:case ci:t="ENVMAP_TYPE_CUBE";break;case Ps:t="ENVMAP_TYPE_CUBE_UV";break}return t}function Dd(i){let t="ENVMAP_MODE_REFLECTION";if(i.envMap)switch(i.envMapMode){case ci:t="ENVMAP_MODE_REFRACTION";break}return t}function Ld(i){let t="ENVMAP_BLENDING_NONE";if(i.envMap)switch(i.combine){case Ca:t="ENVMAP_BLENDING_MULTIPLY";break;case x1:t="ENVMAP_BLENDING_MIX";break;case y1:t="ENVMAP_BLENDING_ADD";break}return t}function Ud(i){let t=i.envMapCubeUVHeight;if(t===null)return null;let e=Math.log2(t)-2,n=1/t;return{texelWidth:1/(3*Math.max(Math.pow(2,e),112)),texelHeight:n,maxMip:e}}function Nd(i,t,e,n){let s=i.getContext(),r=e.defines,a=e.vertexShader,o=e.fragmentShader,c=Id(e),l=Pd(e),h=Dd(e),d=Ld(e),f=Ud(e),p=Sd(e),_=bd(r),y=s.createProgram(),m,u,w=e.glslVersion?"#version "+e.glslVersion+`
`:"";e.isRawShaderMaterial?(m=["#define SHADER_TYPE "+e.shaderType,"#define SHADER_NAME "+e.shaderName,_].filter(Os).join(`
`),m.length>0&&(m+=`
`),u=["#define SHADER_TYPE "+e.shaderType,"#define SHADER_NAME "+e.shaderName,_].filter(Os).join(`
`),u.length>0&&(u+=`
`)):(m=[ll(e),"#define SHADER_TYPE "+e.shaderType,"#define SHADER_NAME "+e.shaderName,_,e.extensionClipCullDistance?"#define USE_CLIP_DISTANCE":"",e.batching?"#define USE_BATCHING":"",e.batchingColor?"#define USE_BATCHING_COLOR":"",e.instancing?"#define USE_INSTANCING":"",e.instancingColor?"#define USE_INSTANCING_COLOR":"",e.instancingMorph?"#define USE_INSTANCING_MORPH":"",e.useFog&&e.fog?"#define USE_FOG":"",e.useFog&&e.fogExp2?"#define FOG_EXP2":"",e.map?"#define USE_MAP":"",e.envMap?"#define USE_ENVMAP":"",e.envMap?"#define "+h:"",e.lightMap?"#define USE_LIGHTMAP":"",e.aoMap?"#define USE_AOMAP":"",e.bumpMap?"#define USE_BUMPMAP":"",e.normalMap?"#define USE_NORMALMAP":"",e.normalMapObjectSpace?"#define USE_NORMALMAP_OBJECTSPACE":"",e.normalMapTangentSpace?"#define USE_NORMALMAP_TANGENTSPACE":"",e.displacementMap?"#define USE_DISPLACEMENTMAP":"",e.emissiveMap?"#define USE_EMISSIVEMAP":"",e.anisotropy?"#define USE_ANISOTROPY":"",e.anisotropyMap?"#define USE_ANISOTROPYMAP":"",e.clearcoatMap?"#define USE_CLEARCOATMAP":"",e.clearcoatRoughnessMap?"#define USE_CLEARCOAT_ROUGHNESSMAP":"",e.clearcoatNormalMap?"#define USE_CLEARCOAT_NORMALMAP":"",e.iridescenceMap?"#define USE_IRIDESCENCEMAP":"",e.iridescenceThicknessMap?"#define USE_IRIDESCENCE_THICKNESSMAP":"",e.specularMap?"#define USE_SPECULARMAP":"",e.specularColorMap?"#define USE_SPECULAR_COLORMAP":"",e.specularIntensityMap?"#define USE_SPECULAR_INTENSITYMAP":"",e.roughnessMap?"#define USE_ROUGHNESSMAP":"",e.metalnessMap?"#define USE_METALNESSMAP":"",e.alphaMap?"#define USE_ALPHAMAP":"",e.alphaHash?"#define USE_ALPHAHASH":"",e.transmission?"#define USE_TRANSMISSION":"",e.transmissionMap?"#define USE_TRANSMISSIONMAP":"",e.thicknessMap?"#define USE_THICKNESSMAP":"",e.sheenColorMap?"#define USE_SHEEN_COLORMAP":"",e.sheenRoughnessMap?"#define USE_SHEEN_ROUGHNESSMAP":"",e.mapUv?"#define MAP_UV "+e.mapUv:"",e.alphaMapUv?"#define ALPHAMAP_UV "+e.alphaMapUv:"",e.lightMapUv?"#define LIGHTMAP_UV "+e.lightMapUv:"",e.aoMapUv?"#define AOMAP_UV "+e.aoMapUv:"",e.emissiveMapUv?"#define EMISSIVEMAP_UV "+e.emissiveMapUv:"",e.bumpMapUv?"#define BUMPMAP_UV "+e.bumpMapUv:"",e.normalMapUv?"#define NORMALMAP_UV "+e.normalMapUv:"",e.displacementMapUv?"#define DISPLACEMENTMAP_UV "+e.displacementMapUv:"",e.metalnessMapUv?"#define METALNESSMAP_UV "+e.metalnessMapUv:"",e.roughnessMapUv?"#define ROUGHNESSMAP_UV "+e.roughnessMapUv:"",e.anisotropyMapUv?"#define ANISOTROPYMAP_UV "+e.anisotropyMapUv:"",e.clearcoatMapUv?"#define CLEARCOATMAP_UV "+e.clearcoatMapUv:"",e.clearcoatNormalMapUv?"#define CLEARCOAT_NORMALMAP_UV "+e.clearcoatNormalMapUv:"",e.clearcoatRoughnessMapUv?"#define CLEARCOAT_ROUGHNESSMAP_UV "+e.clearcoatRoughnessMapUv:"",e.iridescenceMapUv?"#define IRIDESCENCEMAP_UV "+e.iridescenceMapUv:"",e.iridescenceThicknessMapUv?"#define IRIDESCENCE_THICKNESSMAP_UV "+e.iridescenceThicknessMapUv:"",e.sheenColorMapUv?"#define SHEEN_COLORMAP_UV "+e.sheenColorMapUv:"",e.sheenRoughnessMapUv?"#define SHEEN_ROUGHNESSMAP_UV "+e.sheenRoughnessMapUv:"",e.specularMapUv?"#define SPECULARMAP_UV "+e.specularMapUv:"",e.specularColorMapUv?"#define SPECULAR_COLORMAP_UV "+e.specularColorMapUv:"",e.specularIntensityMapUv?"#define SPECULAR_INTENSITYMAP_UV "+e.specularIntensityMapUv:"",e.transmissionMapUv?"#define TRANSMISSIONMAP_UV "+e.transmissionMapUv:"",e.thicknessMapUv?"#define THICKNESSMAP_UV "+e.thicknessMapUv:"",e.vertexTangents&&e.flatShading===!1?"#define USE_TANGENT":"",e.vertexColors?"#define USE_COLOR":"",e.vertexAlphas?"#define USE_COLOR_ALPHA":"",e.vertexUv1s?"#define USE_UV1":"",e.vertexUv2s?"#define USE_UV2":"",e.vertexUv3s?"#define USE_UV3":"",e.pointsUvs?"#define USE_POINTS_UV":"",e.flatShading?"#define FLAT_SHADED":"",e.skinning?"#define USE_SKINNING":"",e.morphTargets?"#define USE_MORPHTARGETS":"",e.morphNormals&&e.flatShading===!1?"#define USE_MORPHNORMALS":"",e.morphColors?"#define USE_MORPHCOLORS":"",e.morphTargetsCount>0?"#define MORPHTARGETS_TEXTURE_STRIDE "+e.morphTextureStride:"",e.morphTargetsCount>0?"#define MORPHTARGETS_COUNT "+e.morphTargetsCount:"",e.doubleSided?"#define DOUBLE_SIDED":"",e.flipSided?"#define FLIP_SIDED":"",e.shadowMapEnabled?"#define USE_SHADOWMAP":"",e.shadowMapEnabled?"#define "+c:"",e.sizeAttenuation?"#define USE_SIZEATTENUATION":"",e.numLightProbes>0?"#define USE_LIGHT_PROBES":"",e.logarithmicDepthBuffer?"#define USE_LOGARITHMIC_DEPTH_BUFFER":"",e.reversedDepthBuffer?"#define USE_REVERSED_DEPTH_BUFFER":"","uniform mat4 modelMatrix;","uniform mat4 modelViewMatrix;","uniform mat4 projectionMatrix;","uniform mat4 viewMatrix;","uniform mat3 normalMatrix;","uniform vec3 cameraPosition;","uniform bool isOrthographic;","#ifdef USE_INSTANCING","	attribute mat4 instanceMatrix;","#endif","#ifdef USE_INSTANCING_COLOR","	attribute vec3 instanceColor;","#endif","#ifdef USE_INSTANCING_MORPH","	uniform sampler2D morphTexture;","#endif","attribute vec3 position;","attribute vec3 normal;","attribute vec2 uv;","#ifdef USE_UV1","	attribute vec2 uv1;","#endif","#ifdef USE_UV2","	attribute vec2 uv2;","#endif","#ifdef USE_UV3","	attribute vec2 uv3;","#endif","#ifdef USE_TANGENT","	attribute vec4 tangent;","#endif","#if defined( USE_COLOR_ALPHA )","	attribute vec4 color;","#elif defined( USE_COLOR )","	attribute vec3 color;","#endif","#ifdef USE_SKINNING","	attribute vec4 skinIndex;","	attribute vec4 skinWeight;","#endif",`
`].filter(Os).join(`
`),u=[ll(e),"#define SHADER_TYPE "+e.shaderType,"#define SHADER_NAME "+e.shaderName,_,e.useFog&&e.fog?"#define USE_FOG":"",e.useFog&&e.fogExp2?"#define FOG_EXP2":"",e.alphaToCoverage?"#define ALPHA_TO_COVERAGE":"",e.map?"#define USE_MAP":"",e.matcap?"#define USE_MATCAP":"",e.envMap?"#define USE_ENVMAP":"",e.envMap?"#define "+l:"",e.envMap?"#define "+h:"",e.envMap?"#define "+d:"",f?"#define CUBEUV_TEXEL_WIDTH "+f.texelWidth:"",f?"#define CUBEUV_TEXEL_HEIGHT "+f.texelHeight:"",f?"#define CUBEUV_MAX_MIP "+f.maxMip+".0":"",e.lightMap?"#define USE_LIGHTMAP":"",e.aoMap?"#define USE_AOMAP":"",e.bumpMap?"#define USE_BUMPMAP":"",e.normalMap?"#define USE_NORMALMAP":"",e.normalMapObjectSpace?"#define USE_NORMALMAP_OBJECTSPACE":"",e.normalMapTangentSpace?"#define USE_NORMALMAP_TANGENTSPACE":"",e.emissiveMap?"#define USE_EMISSIVEMAP":"",e.anisotropy?"#define USE_ANISOTROPY":"",e.anisotropyMap?"#define USE_ANISOTROPYMAP":"",e.clearcoat?"#define USE_CLEARCOAT":"",e.clearcoatMap?"#define USE_CLEARCOATMAP":"",e.clearcoatRoughnessMap?"#define USE_CLEARCOAT_ROUGHNESSMAP":"",e.clearcoatNormalMap?"#define USE_CLEARCOAT_NORMALMAP":"",e.dispersion?"#define USE_DISPERSION":"",e.iridescence?"#define USE_IRIDESCENCE":"",e.iridescenceMap?"#define USE_IRIDESCENCEMAP":"",e.iridescenceThicknessMap?"#define USE_IRIDESCENCE_THICKNESSMAP":"",e.specularMap?"#define USE_SPECULARMAP":"",e.specularColorMap?"#define USE_SPECULAR_COLORMAP":"",e.specularIntensityMap?"#define USE_SPECULAR_INTENSITYMAP":"",e.roughnessMap?"#define USE_ROUGHNESSMAP":"",e.metalnessMap?"#define USE_METALNESSMAP":"",e.alphaMap?"#define USE_ALPHAMAP":"",e.alphaTest?"#define USE_ALPHATEST":"",e.alphaHash?"#define USE_ALPHAHASH":"",e.sheen?"#define USE_SHEEN":"",e.sheenColorMap?"#define USE_SHEEN_COLORMAP":"",e.sheenRoughnessMap?"#define USE_SHEEN_ROUGHNESSMAP":"",e.transmission?"#define USE_TRANSMISSION":"",e.transmissionMap?"#define USE_TRANSMISSIONMAP":"",e.thicknessMap?"#define USE_THICKNESSMAP":"",e.vertexTangents&&e.flatShading===!1?"#define USE_TANGENT":"",e.vertexColors||e.instancingColor||e.batchingColor?"#define USE_COLOR":"",e.vertexAlphas?"#define USE_COLOR_ALPHA":"",e.vertexUv1s?"#define USE_UV1":"",e.vertexUv2s?"#define USE_UV2":"",e.vertexUv3s?"#define USE_UV3":"",e.pointsUvs?"#define USE_POINTS_UV":"",e.gradientMap?"#define USE_GRADIENTMAP":"",e.flatShading?"#define FLAT_SHADED":"",e.doubleSided?"#define DOUBLE_SIDED":"",e.flipSided?"#define FLIP_SIDED":"",e.shadowMapEnabled?"#define USE_SHADOWMAP":"",e.shadowMapEnabled?"#define "+c:"",e.premultipliedAlpha?"#define PREMULTIPLIED_ALPHA":"",e.numLightProbes>0?"#define USE_LIGHT_PROBES":"",e.decodeVideoTexture?"#define DECODE_VIDEO_TEXTURE":"",e.decodeVideoTextureEmissive?"#define DECODE_VIDEO_TEXTURE_EMISSIVE":"",e.logarithmicDepthBuffer?"#define USE_LOGARITHMIC_DEPTH_BUFFER":"",e.reversedDepthBuffer?"#define USE_REVERSED_DEPTH_BUFFER":"","uniform mat4 viewMatrix;","uniform vec3 cameraPosition;","uniform bool isOrthographic;",e.toneMapping!==En?"#define TONE_MAPPING":"",e.toneMapping!==En?Ft.tonemapping_pars_fragment:"",e.toneMapping!==En?vd("toneMapping",e.toneMapping):"",e.dithering?"#define DITHERING":"",e.opaque?"#define OPAQUE":"",Ft.colorspace_pars_fragment,yd("linearToOutputTexel",e.outputColorSpace),Md(),e.useDepthPacking?"#define DEPTH_PACKING "+e.depthPacking:"",`
`].filter(Os).join(`
`)),a=no(a),a=rl(a,e),a=al(a,e),o=no(o),o=rl(o,e),o=al(o,e),a=ol(a),o=ol(o),e.isRawShaderMaterial!==!0&&(w=`#version 300 es
`,m=[p,"#define attribute in","#define varying out","#define texture2D texture"].join(`
`)+`
`+m,u=["#define varying in",e.glslVersion===ka?"":"layout(location = 0) out highp vec4 pc_fragColor;",e.glslVersion===ka?"":"#define gl_FragColor pc_fragColor","#define gl_FragDepthEXT gl_FragDepth","#define texture2D texture","#define textureCube texture","#define texture2DProj textureProj","#define texture2DLodEXT textureLod","#define texture2DProjLodEXT textureProjLod","#define textureCubeLodEXT textureLod","#define texture2DGradEXT textureGrad","#define texture2DProjGradEXT textureProjGrad","#define textureCubeGradEXT textureGrad"].join(`
`)+`
`+u);let T=w+m+a,b=w+u+o,R=nl(s,s.VERTEX_SHADER,T),A=nl(s,s.FRAGMENT_SHADER,b);s.attachShader(y,R),s.attachShader(y,A),e.index0AttributeName!==void 0?s.bindAttribLocation(y,0,e.index0AttributeName):e.morphTargets===!0&&s.bindAttribLocation(y,0,"position"),s.linkProgram(y);function P(I){if(i.debug.checkShaderErrors){let z=s.getProgramInfoLog(y)||"",H=s.getShaderInfoLog(R)||"",X=s.getShaderInfoLog(A)||"",Z=z.trim(),W=H.trim(),et=X.trim(),k=!0,rt=!0;if(s.getProgramParameter(y,s.LINK_STATUS)===!1)if(k=!1,typeof i.debug.onShaderError=="function")i.debug.onShaderError(s,y,R,A);else{let ct=sl(s,R,"vertex"),St=sl(s,A,"fragment");console.error("THREE.WebGLProgram: Shader Error "+s.getError()+" - VALIDATE_STATUS "+s.getProgramParameter(y,s.VALIDATE_STATUS)+`

Material Name: `+I.name+`
Material Type: `+I.type+`

Program Info Log: `+Z+`
`+ct+`
`+St)}else Z!==""?console.warn("THREE.WebGLProgram: Program Info Log:",Z):(W===""||et==="")&&(rt=!1);rt&&(I.diagnostics={runnable:k,programLog:Z,vertexShader:{log:W,prefix:m},fragmentShader:{log:et,prefix:u}})}s.deleteShader(R),s.deleteShader(A),F=new Ji(s,y),M=Ed(s,y)}let F;this.getUniforms=function(){return F===void 0&&P(this),F};let M;this.getAttributes=function(){return M===void 0&&P(this),M};let v=e.rendererExtensionParallelShaderCompile===!1;return this.isReady=function(){return v===!1&&(v=s.getProgramParameter(y,md)),v},this.destroy=function(){n.releaseStatesOfProgram(this),s.deleteProgram(y),this.program=void 0},this.type=e.shaderType,this.name=e.shaderName,this.id=gd++,this.cacheKey=t,this.usedTimes=1,this.program=y,this.vertexShader=R,this.fragmentShader=A,this}var Fd=0,io=class{constructor(){this.shaderCache=new Map,this.materialCache=new Map}update(t){let e=t.vertexShader,n=t.fragmentShader,s=this._getShaderStage(e),r=this._getShaderStage(n),a=this._getShaderCacheForMaterial(t);return a.has(s)===!1&&(a.add(s),s.usedTimes++),a.has(r)===!1&&(a.add(r),r.usedTimes++),this}remove(t){let e=this.materialCache.get(t);for(let n of e)n.usedTimes--,n.usedTimes===0&&this.shaderCache.delete(n.code);return this.materialCache.delete(t),this}getVertexShaderID(t){return this._getShaderStage(t.vertexShader).id}getFragmentShaderID(t){return this._getShaderStage(t.fragmentShader).id}dispose(){this.shaderCache.clear(),this.materialCache.clear()}_getShaderCacheForMaterial(t){let e=this.materialCache,n=e.get(t);return n===void 0&&(n=new Set,e.set(t,n)),n}_getShaderStage(t){let e=this.shaderCache,n=e.get(t);return n===void 0&&(n=new so(t),e.set(t,n)),n}},so=class{constructor(t){this.id=Fd++,this.code=t,this.usedTimes=0}};function Od(i,t,e,n,s,r,a){let o=new fs,c=new io,l=new Set,h=[],d=s.logarithmicDepthBuffer,f=s.vertexTextures,p=s.precision,_={MeshDepthMaterial:"depth",MeshDistanceMaterial:"distanceRGBA",MeshNormalMaterial:"normal",MeshBasicMaterial:"basic",MeshLambertMaterial:"lambert",MeshPhongMaterial:"phong",MeshToonMaterial:"toon",MeshStandardMaterial:"physical",MeshPhysicalMaterial:"physical",MeshMatcapMaterial:"matcap",LineBasicMaterial:"basic",LineDashedMaterial:"dashed",PointsMaterial:"points",ShadowMaterial:"shadow",SpriteMaterial:"sprite"};function y(M){return l.add(M),M===0?"uv":`uv${M}`}function m(M,v,I,z,H){let X=z.fog,Z=H.geometry,W=M.isMeshStandardMaterial?z.environment:null,et=(M.isMeshStandardMaterial?e:t).get(M.envMap||W),k=et&&et.mapping===Ps?et.image.height:null,rt=_[M.type];M.precision!==null&&(p=s.getMaxPrecision(M.precision),p!==M.precision&&console.warn("THREE.WebGLProgram.getParameters:",M.precision,"not supported, using",p,"instead."));let ct=Z.morphAttributes.position||Z.morphAttributes.normal||Z.morphAttributes.color,St=ct!==void 0?ct.length:0,zt=0;Z.morphAttributes.position!==void 0&&(zt=1),Z.morphAttributes.normal!==void 0&&(zt=2),Z.morphAttributes.color!==void 0&&(zt=3);let Kt,ee,Wt,q;if(rt){let Xt=dn[rt];Kt=Xt.vertexShader,ee=Xt.fragmentShader}else Kt=M.vertexShader,ee=M.fragmentShader,c.update(M),Wt=c.getVertexShaderID(M),q=c.getFragmentShaderID(M);let $=i.getRenderTarget(),dt=i.state.buffers.depth.getReversed(),Rt=H.isInstancedMesh===!0,Mt=H.isBatchedMesh===!0,Vt=!!M.map,xe=!!M.matcap,E=!!et,ne=!!M.aoMap,Dt=!!M.lightMap,At=!!M.bumpMap,mt=!!M.normalMap,ie=!!M.displacementMap,gt=!!M.emissiveMap,Nt=!!M.metalnessMap,me=!!M.roughnessMap,he=M.anisotropy>0,S=M.clearcoat>0,g=M.dispersion>0,N=M.iridescence>0,G=M.sheen>0,J=M.transmission>0,V=he&&!!M.anisotropyMap,vt=S&&!!M.clearcoatMap,nt=S&&!!M.clearcoatNormalMap,_t=S&&!!M.clearcoatRoughnessMap,xt=N&&!!M.iridescenceMap,Q=N&&!!M.iridescenceThicknessMap,lt=G&&!!M.sheenColorMap,wt=G&&!!M.sheenRoughnessMap,yt=!!M.specularMap,at=!!M.specularColorMap,Ut=!!M.specularIntensityMap,C=J&&!!M.transmissionMap,tt=J&&!!M.thicknessMap,it=!!M.gradientMap,ut=!!M.alphaMap,K=M.alphaTest>0,Y=!!M.alphaHash,pt=!!M.extensions,Pt=En;M.toneMapped&&($===null||$.isXRRenderTarget===!0)&&(Pt=i.toneMapping);let jt={shaderID:rt,shaderType:M.type,shaderName:M.name,vertexShader:Kt,fragmentShader:ee,defines:M.defines,customVertexShaderID:Wt,customFragmentShaderID:q,isRawShaderMaterial:M.isRawShaderMaterial===!0,glslVersion:M.glslVersion,precision:p,batching:Mt,batchingColor:Mt&&H._colorsTexture!==null,instancing:Rt,instancingColor:Rt&&H.instanceColor!==null,instancingMorph:Rt&&H.morphTexture!==null,supportsVertexTextures:f,outputColorSpace:$===null?i.outputColorSpace:$.isXRRenderTarget===!0?$.texture.colorSpace:ni,alphaToCoverage:!!M.alphaToCoverage,map:Vt,matcap:xe,envMap:E,envMapMode:E&&et.mapping,envMapCubeUVHeight:k,aoMap:ne,lightMap:Dt,bumpMap:At,normalMap:mt,displacementMap:f&&ie,emissiveMap:gt,normalMapObjectSpace:mt&&M.normalMapType===I1,normalMapTangentSpace:mt&&M.normalMapType===Ba,metalnessMap:Nt,roughnessMap:me,anisotropy:he,anisotropyMap:V,clearcoat:S,clearcoatMap:vt,clearcoatNormalMap:nt,clearcoatRoughnessMap:_t,dispersion:g,iridescence:N,iridescenceMap:xt,iridescenceThicknessMap:Q,sheen:G,sheenColorMap:lt,sheenRoughnessMap:wt,specularMap:yt,specularColorMap:at,specularIntensityMap:Ut,transmission:J,transmissionMap:C,thicknessMap:tt,gradientMap:it,opaque:M.transparent===!1&&M.blending===ti&&M.alphaToCoverage===!1,alphaMap:ut,alphaTest:K,alphaHash:Y,combine:M.combine,mapUv:Vt&&y(M.map.channel),aoMapUv:ne&&y(M.aoMap.channel),lightMapUv:Dt&&y(M.lightMap.channel),bumpMapUv:At&&y(M.bumpMap.channel),normalMapUv:mt&&y(M.normalMap.channel),displacementMapUv:ie&&y(M.displacementMap.channel),emissiveMapUv:gt&&y(M.emissiveMap.channel),metalnessMapUv:Nt&&y(M.metalnessMap.channel),roughnessMapUv:me&&y(M.roughnessMap.channel),anisotropyMapUv:V&&y(M.anisotropyMap.channel),clearcoatMapUv:vt&&y(M.clearcoatMap.channel),clearcoatNormalMapUv:nt&&y(M.clearcoatNormalMap.channel),clearcoatRoughnessMapUv:_t&&y(M.clearcoatRoughnessMap.channel),iridescenceMapUv:xt&&y(M.iridescenceMap.channel),iridescenceThicknessMapUv:Q&&y(M.iridescenceThicknessMap.channel),sheenColorMapUv:lt&&y(M.sheenColorMap.channel),sheenRoughnessMapUv:wt&&y(M.sheenRoughnessMap.channel),specularMapUv:yt&&y(M.specularMap.channel),specularColorMapUv:at&&y(M.specularColorMap.channel),specularIntensityMapUv:Ut&&y(M.specularIntensityMap.channel),transmissionMapUv:C&&y(M.transmissionMap.channel),thicknessMapUv:tt&&y(M.thicknessMap.channel),alphaMapUv:ut&&y(M.alphaMap.channel),vertexTangents:!!Z.attributes.tangent&&(mt||he),vertexColors:M.vertexColors,vertexAlphas:M.vertexColors===!0&&!!Z.attributes.color&&Z.attributes.color.itemSize===4,pointsUvs:H.isPoints===!0&&!!Z.attributes.uv&&(Vt||ut),fog:!!X,useFog:M.fog===!0,fogExp2:!!X&&X.isFogExp2,flatShading:M.flatShading===!0&&M.wireframe===!1,sizeAttenuation:M.sizeAttenuation===!0,logarithmicDepthBuffer:d,reversedDepthBuffer:dt,skinning:H.isSkinnedMesh===!0,morphTargets:Z.morphAttributes.position!==void 0,morphNormals:Z.morphAttributes.normal!==void 0,morphColors:Z.morphAttributes.color!==void 0,morphTargetsCount:St,morphTextureStride:zt,numDirLights:v.directional.length,numPointLights:v.point.length,numSpotLights:v.spot.length,numSpotLightMaps:v.spotLightMap.length,numRectAreaLights:v.rectArea.length,numHemiLights:v.hemi.length,numDirLightShadows:v.directionalShadowMap.length,numPointLightShadows:v.pointShadowMap.length,numSpotLightShadows:v.spotShadowMap.length,numSpotLightShadowsWithMaps:v.numSpotLightShadowsWithMaps,numLightProbes:v.numLightProbes,numClippingPlanes:a.numPlanes,numClipIntersection:a.numIntersection,dithering:M.dithering,shadowMapEnabled:i.shadowMap.enabled&&I.length>0,shadowMapType:i.shadowMap.type,toneMapping:Pt,decodeVideoTexture:Vt&&M.map.isVideoTexture===!0&&Ht.getTransfer(M.map.colorSpace)===Yt,decodeVideoTextureEmissive:gt&&M.emissiveMap.isVideoTexture===!0&&Ht.getTransfer(M.emissiveMap.colorSpace)===Yt,premultipliedAlpha:M.premultipliedAlpha,doubleSided:M.side===hn,flipSided:M.side===we,useDepthPacking:M.depthPacking>=0,depthPacking:M.depthPacking||0,index0AttributeName:M.index0AttributeName,extensionClipCullDistance:pt&&M.extensions.clipCullDistance===!0&&n.has("WEBGL_clip_cull_distance"),extensionMultiDraw:(pt&&M.extensions.multiDraw===!0||Mt)&&n.has("WEBGL_multi_draw"),rendererExtensionParallelShaderCompile:n.has("KHR_parallel_shader_compile"),customProgramCacheKey:M.customProgramCacheKey()};return jt.vertexUv1s=l.has(1),jt.vertexUv2s=l.has(2),jt.vertexUv3s=l.has(3),l.clear(),jt}function u(M){let v=[];if(M.shaderID?v.push(M.shaderID):(v.push(M.customVertexShaderID),v.push(M.customFragmentShaderID)),M.defines!==void 0)for(let I in M.defines)v.push(I),v.push(M.defines[I]);return M.isRawShaderMaterial===!1&&(w(v,M),T(v,M),v.push(i.outputColorSpace)),v.push(M.customProgramCacheKey),v.join()}function w(M,v){M.push(v.precision),M.push(v.outputColorSpace),M.push(v.envMapMode),M.push(v.envMapCubeUVHeight),M.push(v.mapUv),M.push(v.alphaMapUv),M.push(v.lightMapUv),M.push(v.aoMapUv),M.push(v.bumpMapUv),M.push(v.normalMapUv),M.push(v.displacementMapUv),M.push(v.emissiveMapUv),M.push(v.metalnessMapUv),M.push(v.roughnessMapUv),M.push(v.anisotropyMapUv),M.push(v.clearcoatMapUv),M.push(v.clearcoatNormalMapUv),M.push(v.clearcoatRoughnessMapUv),M.push(v.iridescenceMapUv),M.push(v.iridescenceThicknessMapUv),M.push(v.sheenColorMapUv),M.push(v.sheenRoughnessMapUv),M.push(v.specularMapUv),M.push(v.specularColorMapUv),M.push(v.specularIntensityMapUv),M.push(v.transmissionMapUv),M.push(v.thicknessMapUv),M.push(v.combine),M.push(v.fogExp2),M.push(v.sizeAttenuation),M.push(v.morphTargetsCount),M.push(v.morphAttributeCount),M.push(v.numDirLights),M.push(v.numPointLights),M.push(v.numSpotLights),M.push(v.numSpotLightMaps),M.push(v.numHemiLights),M.push(v.numRectAreaLights),M.push(v.numDirLightShadows),M.push(v.numPointLightShadows),M.push(v.numSpotLightShadows),M.push(v.numSpotLightShadowsWithMaps),M.push(v.numLightProbes),M.push(v.shadowMapType),M.push(v.toneMapping),M.push(v.numClippingPlanes),M.push(v.numClipIntersection),M.push(v.depthPacking)}function T(M,v){o.disableAll(),v.supportsVertexTextures&&o.enable(0),v.instancing&&o.enable(1),v.instancingColor&&o.enable(2),v.instancingMorph&&o.enable(3),v.matcap&&o.enable(4),v.envMap&&o.enable(5),v.normalMapObjectSpace&&o.enable(6),v.normalMapTangentSpace&&o.enable(7),v.clearcoat&&o.enable(8),v.iridescence&&o.enable(9),v.alphaTest&&o.enable(10),v.vertexColors&&o.enable(11),v.vertexAlphas&&o.enable(12),v.vertexUv1s&&o.enable(13),v.vertexUv2s&&o.enable(14),v.vertexUv3s&&o.enable(15),v.vertexTangents&&o.enable(16),v.anisotropy&&o.enable(17),v.alphaHash&&o.enable(18),v.batching&&o.enable(19),v.dispersion&&o.enable(20),v.batchingColor&&o.enable(21),v.gradientMap&&o.enable(22),M.push(o.mask),o.disableAll(),v.fog&&o.enable(0),v.useFog&&o.enable(1),v.flatShading&&o.enable(2),v.logarithmicDepthBuffer&&o.enable(3),v.reversedDepthBuffer&&o.enable(4),v.skinning&&o.enable(5),v.morphTargets&&o.enable(6),v.morphNormals&&o.enable(7),v.morphColors&&o.enable(8),v.premultipliedAlpha&&o.enable(9),v.shadowMapEnabled&&o.enable(10),v.doubleSided&&o.enable(11),v.flipSided&&o.enable(12),v.useDepthPacking&&o.enable(13),v.dithering&&o.enable(14),v.transmission&&o.enable(15),v.sheen&&o.enable(16),v.opaque&&o.enable(17),v.pointsUvs&&o.enable(18),v.decodeVideoTexture&&o.enable(19),v.decodeVideoTextureEmissive&&o.enable(20),v.alphaToCoverage&&o.enable(21),M.push(o.mask)}function b(M){let v=_[M.type],I;if(v){let z=dn[v];I=V1.clone(z.uniforms)}else I=M.uniforms;return I}function R(M,v){let I;for(let z=0,H=h.length;z<H;z++){let X=h[z];if(X.cacheKey===v){I=X,++I.usedTimes;break}}return I===void 0&&(I=new Nd(i,v,M,r),h.push(I)),I}function A(M){if(--M.usedTimes===0){let v=h.indexOf(M);h[v]=h[h.length-1],h.pop(),M.destroy()}}function P(M){c.remove(M)}function F(){c.dispose()}return{getParameters:m,getProgramCacheKey:u,getUniforms:b,acquireProgram:R,releaseProgram:A,releaseShaderCache:P,programs:h,dispose:F}}function Bd(){let i=new WeakMap;function t(a){return i.has(a)}function e(a){let o=i.get(a);return o===void 0&&(o={},i.set(a,o)),o}function n(a){i.delete(a)}function s(a,o,c){i.get(a)[o]=c}function r(){i=new WeakMap}return{has:t,get:e,remove:n,update:s,dispose:r}}function zd(i,t){return i.groupOrder!==t.groupOrder?i.groupOrder-t.groupOrder:i.renderOrder!==t.renderOrder?i.renderOrder-t.renderOrder:i.material.id!==t.material.id?i.material.id-t.material.id:i.z!==t.z?i.z-t.z:i.id-t.id}function cl(i,t){return i.groupOrder!==t.groupOrder?i.groupOrder-t.groupOrder:i.renderOrder!==t.renderOrder?i.renderOrder-t.renderOrder:i.z!==t.z?t.z-i.z:i.id-t.id}function hl(){let i=[],t=0,e=[],n=[],s=[];function r(){t=0,e.length=0,n.length=0,s.length=0}function a(d,f,p,_,y,m){let u=i[t];return u===void 0?(u={id:d.id,object:d,geometry:f,material:p,groupOrder:_,renderOrder:d.renderOrder,z:y,group:m},i[t]=u):(u.id=d.id,u.object=d,u.geometry=f,u.material=p,u.groupOrder=_,u.renderOrder=d.renderOrder,u.z=y,u.group=m),t++,u}function o(d,f,p,_,y,m){let u=a(d,f,p,_,y,m);p.transmission>0?n.push(u):p.transparent===!0?s.push(u):e.push(u)}function c(d,f,p,_,y,m){let u=a(d,f,p,_,y,m);p.transmission>0?n.unshift(u):p.transparent===!0?s.unshift(u):e.unshift(u)}function l(d,f){e.length>1&&e.sort(d||zd),n.length>1&&n.sort(f||cl),s.length>1&&s.sort(f||cl)}function h(){for(let d=t,f=i.length;d<f;d++){let p=i[d];if(p.id===null)break;p.id=null,p.object=null,p.geometry=null,p.material=null,p.group=null}}return{opaque:e,transmissive:n,transparent:s,init:r,push:o,unshift:c,finish:h,sort:l}}function kd(){let i=new WeakMap;function t(n,s){let r=i.get(n),a;return r===void 0?(a=new hl,i.set(n,[a])):s>=r.length?(a=new hl,r.push(a)):a=r[s],a}function e(){i=new WeakMap}return{get:t,dispose:e}}function Vd(){let i={};return{get:function(t){if(i[t.id]!==void 0)return i[t.id];let e;switch(t.type){case"DirectionalLight":e={direction:new U,color:new Ot};break;case"SpotLight":e={position:new U,direction:new U,color:new Ot,distance:0,coneCos:0,penumbraCos:0,decay:0};break;case"PointLight":e={position:new U,color:new Ot,distance:0,decay:0};break;case"HemisphereLight":e={direction:new U,skyColor:new Ot,groundColor:new Ot};break;case"RectAreaLight":e={color:new Ot,position:new U,halfWidth:new U,halfHeight:new U};break}return i[t.id]=e,e}}}function Hd(){let i={};return{get:function(t){if(i[t.id]!==void 0)return i[t.id];let e;switch(t.type){case"DirectionalLight":e={shadowIntensity:1,shadowBias:0,shadowNormalBias:0,shadowRadius:1,shadowMapSize:new It};break;case"SpotLight":e={shadowIntensity:1,shadowBias:0,shadowNormalBias:0,shadowRadius:1,shadowMapSize:new It};break;case"PointLight":e={shadowIntensity:1,shadowBias:0,shadowNormalBias:0,shadowRadius:1,shadowMapSize:new It,shadowCameraNear:1,shadowCameraFar:1e3};break}return i[t.id]=e,e}}}var Gd=0;function Wd(i,t){return(t.castShadow?2:0)-(i.castShadow?2:0)+(t.map?1:0)-(i.map?1:0)}function Xd(i){let t=new Vd,e=Hd(),n={version:0,hash:{directionalLength:-1,pointLength:-1,spotLength:-1,rectAreaLength:-1,hemiLength:-1,numDirectionalShadows:-1,numPointShadows:-1,numSpotShadows:-1,numSpotMaps:-1,numLightProbes:-1},ambient:[0,0,0],probe:[],directional:[],directionalShadow:[],directionalShadowMap:[],directionalShadowMatrix:[],spot:[],spotLightMap:[],spotShadow:[],spotShadowMap:[],spotLightMatrix:[],rectArea:[],rectAreaLTC1:null,rectAreaLTC2:null,point:[],pointShadow:[],pointShadowMap:[],pointShadowMatrix:[],hemi:[],numSpotLightShadowsWithMaps:0,numLightProbes:0};for(let l=0;l<9;l++)n.probe.push(new U);let s=new U,r=new se,a=new se;function o(l){let h=0,d=0,f=0;for(let M=0;M<9;M++)n.probe[M].set(0,0,0);let p=0,_=0,y=0,m=0,u=0,w=0,T=0,b=0,R=0,A=0,P=0;l.sort(Wd);for(let M=0,v=l.length;M<v;M++){let I=l[M],z=I.color,H=I.intensity,X=I.distance,Z=I.shadow&&I.shadow.map?I.shadow.map.texture:null;if(I.isAmbientLight)h+=z.r*H,d+=z.g*H,f+=z.b*H;else if(I.isLightProbe){for(let W=0;W<9;W++)n.probe[W].addScaledVector(I.sh.coefficients[W],H);P++}else if(I.isDirectionalLight){let W=t.get(I);if(W.color.copy(I.color).multiplyScalar(I.intensity),I.castShadow){let et=I.shadow,k=e.get(I);k.shadowIntensity=et.intensity,k.shadowBias=et.bias,k.shadowNormalBias=et.normalBias,k.shadowRadius=et.radius,k.shadowMapSize=et.mapSize,n.directionalShadow[p]=k,n.directionalShadowMap[p]=Z,n.directionalShadowMatrix[p]=I.shadow.matrix,w++}n.directional[p]=W,p++}else if(I.isSpotLight){let W=t.get(I);W.position.setFromMatrixPosition(I.matrixWorld),W.color.copy(z).multiplyScalar(H),W.distance=X,W.coneCos=Math.cos(I.angle),W.penumbraCos=Math.cos(I.angle*(1-I.penumbra)),W.decay=I.decay,n.spot[y]=W;let et=I.shadow;if(I.map&&(n.spotLightMap[R]=I.map,R++,et.updateMatrices(I),I.castShadow&&A++),n.spotLightMatrix[y]=et.matrix,I.castShadow){let k=e.get(I);k.shadowIntensity=et.intensity,k.shadowBias=et.bias,k.shadowNormalBias=et.normalBias,k.shadowRadius=et.radius,k.shadowMapSize=et.mapSize,n.spotShadow[y]=k,n.spotShadowMap[y]=Z,b++}y++}else if(I.isRectAreaLight){let W=t.get(I);W.color.copy(z).multiplyScalar(H),W.halfWidth.set(I.width*.5,0,0),W.halfHeight.set(0,I.height*.5,0),n.rectArea[m]=W,m++}else if(I.isPointLight){let W=t.get(I);if(W.color.copy(I.color).multiplyScalar(I.intensity),W.distance=I.distance,W.decay=I.decay,I.castShadow){let et=I.shadow,k=e.get(I);k.shadowIntensity=et.intensity,k.shadowBias=et.bias,k.shadowNormalBias=et.normalBias,k.shadowRadius=et.radius,k.shadowMapSize=et.mapSize,k.shadowCameraNear=et.camera.near,k.shadowCameraFar=et.camera.far,n.pointShadow[_]=k,n.pointShadowMap[_]=Z,n.pointShadowMatrix[_]=I.shadow.matrix,T++}n.point[_]=W,_++}else if(I.isHemisphereLight){let W=t.get(I);W.skyColor.copy(I.color).multiplyScalar(H),W.groundColor.copy(I.groundColor).multiplyScalar(H),n.hemi[u]=W,u++}}m>0&&(i.has("OES_texture_float_linear")===!0?(n.rectAreaLTC1=st.LTC_FLOAT_1,n.rectAreaLTC2=st.LTC_FLOAT_2):(n.rectAreaLTC1=st.LTC_HALF_1,n.rectAreaLTC2=st.LTC_HALF_2)),n.ambient[0]=h,n.ambient[1]=d,n.ambient[2]=f;let F=n.hash;(F.directionalLength!==p||F.pointLength!==_||F.spotLength!==y||F.rectAreaLength!==m||F.hemiLength!==u||F.numDirectionalShadows!==w||F.numPointShadows!==T||F.numSpotShadows!==b||F.numSpotMaps!==R||F.numLightProbes!==P)&&(n.directional.length=p,n.spot.length=y,n.rectArea.length=m,n.point.length=_,n.hemi.length=u,n.directionalShadow.length=w,n.directionalShadowMap.length=w,n.pointShadow.length=T,n.pointShadowMap.length=T,n.spotShadow.length=b,n.spotShadowMap.length=b,n.directionalShadowMatrix.length=w,n.pointShadowMatrix.length=T,n.spotLightMatrix.length=b+R-A,n.spotLightMap.length=R,n.numSpotLightShadowsWithMaps=A,n.numLightProbes=P,F.directionalLength=p,F.pointLength=_,F.spotLength=y,F.rectAreaLength=m,F.hemiLength=u,F.numDirectionalShadows=w,F.numPointShadows=T,F.numSpotShadows=b,F.numSpotMaps=R,F.numLightProbes=P,n.version=Gd++)}function c(l,h){let d=0,f=0,p=0,_=0,y=0,m=h.matrixWorldInverse;for(let u=0,w=l.length;u<w;u++){let T=l[u];if(T.isDirectionalLight){let b=n.directional[d];b.direction.setFromMatrixPosition(T.matrixWorld),s.setFromMatrixPosition(T.target.matrixWorld),b.direction.sub(s),b.direction.transformDirection(m),d++}else if(T.isSpotLight){let b=n.spot[p];b.position.setFromMatrixPosition(T.matrixWorld),b.position.applyMatrix4(m),b.direction.setFromMatrixPosition(T.matrixWorld),s.setFromMatrixPosition(T.target.matrixWorld),b.direction.sub(s),b.direction.transformDirection(m),p++}else if(T.isRectAreaLight){let b=n.rectArea[_];b.position.setFromMatrixPosition(T.matrixWorld),b.position.applyMatrix4(m),a.identity(),r.copy(T.matrixWorld),r.premultiply(m),a.extractRotation(r),b.halfWidth.set(T.width*.5,0,0),b.halfHeight.set(0,T.height*.5,0),b.halfWidth.applyMatrix4(a),b.halfHeight.applyMatrix4(a),_++}else if(T.isPointLight){let b=n.point[f];b.position.setFromMatrixPosition(T.matrixWorld),b.position.applyMatrix4(m),f++}else if(T.isHemisphereLight){let b=n.hemi[y];b.direction.setFromMatrixPosition(T.matrixWorld),b.direction.transformDirection(m),y++}}}return{setup:o,setupView:c,state:n}}function ul(i){let t=new Xd(i),e=[],n=[];function s(h){l.camera=h,e.length=0,n.length=0}function r(h){e.push(h)}function a(h){n.push(h)}function o(){t.setup(e)}function c(h){t.setupView(e,h)}let l={lightsArray:e,shadowsArray:n,camera:null,lights:t,transmissionRenderTarget:{}};return{init:s,state:l,setupLights:o,setupLightsView:c,pushLight:r,pushShadow:a}}function qd(i){let t=new WeakMap;function e(s,r=0){let a=t.get(s),o;return a===void 0?(o=new ul(i),t.set(s,[o])):r>=a.length?(o=new ul(i),a.push(o)):o=a[r],o}function n(){t=new WeakMap}return{get:e,dispose:n}}var Yd=`void main() {
	gl_Position = vec4( position, 1.0 );
}`,Zd=`uniform sampler2D shadow_pass;
uniform vec2 resolution;
uniform float radius;
#include <packing>
void main() {
	const float samples = float( VSM_SAMPLES );
	float mean = 0.0;
	float squared_mean = 0.0;
	float uvStride = samples <= 1.0 ? 0.0 : 2.0 / ( samples - 1.0 );
	float uvStart = samples <= 1.0 ? 0.0 : - 1.0;
	for ( float i = 0.0; i < samples; i ++ ) {
		float uvOffset = uvStart + i * uvStride;
		#ifdef HORIZONTAL_PASS
			vec2 distribution = unpackRGBATo2Half( texture2D( shadow_pass, ( gl_FragCoord.xy + vec2( uvOffset, 0.0 ) * radius ) / resolution ) );
			mean += distribution.x;
			squared_mean += distribution.y * distribution.y + distribution.x * distribution.x;
		#else
			float depth = unpackRGBAToDepth( texture2D( shadow_pass, ( gl_FragCoord.xy + vec2( 0.0, uvOffset ) * radius ) / resolution ) );
			mean += depth;
			squared_mean += depth * depth;
		#endif
	}
	mean = mean / samples;
	squared_mean = squared_mean / samples;
	float std_dev = sqrt( squared_mean - mean * mean );
	gl_FragColor = pack2HalfToRGBA( vec2( mean, std_dev ) );
}`;function Jd(i,t,e){let n=new zi,s=new It,r=new It,a=new oe,o=new br({depthPacking:R1}),c=new Er,l={},h=e.maxTextureSize,d={[Mn]:we,[we]:Mn,[hn]:hn},f=new nn({defines:{VSM_SAMPLES:8},uniforms:{shadow_pass:{value:null},resolution:{value:new It},radius:{value:4}},vertexShader:Yd,fragmentShader:Zd}),p=f.clone();p.defines.HORIZONTAL_PASS=1;let _=new Ze;_.setAttribute("position",new Oe(new Float32Array([-1,-1,.5,3,-1,.5,-1,3,.5]),3));let y=new Te(_,f),m=this;this.enabled=!1,this.autoUpdate=!0,this.needsUpdate=!1,this.type=Ea;let u=this.type;this.render=function(A,P,F){if(m.enabled===!1||m.autoUpdate===!1&&m.needsUpdate===!1||A.length===0)return;let M=i.getRenderTarget(),v=i.getActiveCubeFace(),I=i.getActiveMipmapLevel(),z=i.state;z.setBlending(bn),z.buffers.depth.getReversed()===!0?z.buffers.color.setClear(0,0,0,0):z.buffers.color.setClear(1,1,1,1),z.buffers.depth.setTest(!0),z.setScissorTest(!1);let H=u!==cn&&this.type===cn,X=u===cn&&this.type!==cn;for(let Z=0,W=A.length;Z<W;Z++){let et=A[Z],k=et.shadow;if(k===void 0){console.warn("THREE.WebGLShadowMap:",et,"has no shadow.");continue}if(k.autoUpdate===!1&&k.needsUpdate===!1)continue;s.copy(k.mapSize);let rt=k.getFrameExtents();if(s.multiply(rt),r.copy(k.mapSize),(s.x>h||s.y>h)&&(s.x>h&&(r.x=Math.floor(h/rt.x),s.x=r.x*rt.x,k.mapSize.x=r.x),s.y>h&&(r.y=Math.floor(h/rt.y),s.y=r.y*rt.y,k.mapSize.y=r.y)),k.map===null||H===!0||X===!0){let St=this.type!==cn?{minFilter:qe,magFilter:qe}:{};k.map!==null&&k.map.dispose(),k.map=new on(s.x,s.y,St),k.map.texture.name=et.name+".shadowMap",k.camera.updateProjectionMatrix()}i.setRenderTarget(k.map),i.clear();let ct=k.getViewportCount();for(let St=0;St<ct;St++){let zt=k.getViewport(St);a.set(r.x*zt.x,r.y*zt.y,r.x*zt.z,r.y*zt.w),z.viewport(a),k.updateMatrices(et,St),n=k.getFrustum(),b(P,F,k.camera,et,this.type)}k.isPointLightShadow!==!0&&this.type===cn&&w(k,F),k.needsUpdate=!1}u=this.type,m.needsUpdate=!1,i.setRenderTarget(M,v,I)};function w(A,P){let F=t.update(y);f.defines.VSM_SAMPLES!==A.blurSamples&&(f.defines.VSM_SAMPLES=A.blurSamples,p.defines.VSM_SAMPLES=A.blurSamples,f.needsUpdate=!0,p.needsUpdate=!0),A.mapPass===null&&(A.mapPass=new on(s.x,s.y)),f.uniforms.shadow_pass.value=A.map.texture,f.uniforms.resolution.value=A.mapSize,f.uniforms.radius.value=A.radius,i.setRenderTarget(A.mapPass),i.clear(),i.renderBufferDirect(P,null,F,f,y,null),p.uniforms.shadow_pass.value=A.mapPass.texture,p.uniforms.resolution.value=A.mapSize,p.uniforms.radius.value=A.radius,i.setRenderTarget(A.map),i.clear(),i.renderBufferDirect(P,null,F,p,y,null)}function T(A,P,F,M){let v=null,I=F.isPointLight===!0?A.customDistanceMaterial:A.customDepthMaterial;if(I!==void 0)v=I;else if(v=F.isPointLight===!0?c:o,i.localClippingEnabled&&P.clipShadows===!0&&Array.isArray(P.clippingPlanes)&&P.clippingPlanes.length!==0||P.displacementMap&&P.displacementScale!==0||P.alphaMap&&P.alphaTest>0||P.map&&P.alphaTest>0||P.alphaToCoverage===!0){let z=v.uuid,H=P.uuid,X=l[z];X===void 0&&(X={},l[z]=X);let Z=X[H];Z===void 0&&(Z=v.clone(),X[H]=Z,P.addEventListener("dispose",R)),v=Z}if(v.visible=P.visible,v.wireframe=P.wireframe,M===cn?v.side=P.shadowSide!==null?P.shadowSide:P.side:v.side=P.shadowSide!==null?P.shadowSide:d[P.side],v.alphaMap=P.alphaMap,v.alphaTest=P.alphaToCoverage===!0?.5:P.alphaTest,v.map=P.map,v.clipShadows=P.clipShadows,v.clippingPlanes=P.clippingPlanes,v.clipIntersection=P.clipIntersection,v.displacementMap=P.displacementMap,v.displacementScale=P.displacementScale,v.displacementBias=P.displacementBias,v.wireframeLinewidth=P.wireframeLinewidth,v.linewidth=P.linewidth,F.isPointLight===!0&&v.isMeshDistanceMaterial===!0){let z=i.properties.get(v);z.light=F}return v}function b(A,P,F,M,v){if(A.visible===!1)return;if(A.layers.test(P.layers)&&(A.isMesh||A.isLine||A.isPoints)&&(A.castShadow||A.receiveShadow&&v===cn)&&(!A.frustumCulled||n.intersectsObject(A))){A.modelViewMatrix.multiplyMatrices(F.matrixWorldInverse,A.matrixWorld);let H=t.update(A),X=A.material;if(Array.isArray(X)){let Z=H.groups;for(let W=0,et=Z.length;W<et;W++){let k=Z[W],rt=X[k.materialIndex];if(rt&&rt.visible){let ct=T(A,rt,M,v);A.onBeforeShadow(i,A,P,F,H,ct,k),i.renderBufferDirect(F,null,H,ct,A,k),A.onAfterShadow(i,A,P,F,H,ct,k)}}}else if(X.visible){let Z=T(A,X,M,v);A.onBeforeShadow(i,A,P,F,H,Z,null),i.renderBufferDirect(F,null,H,Z,A,null),A.onAfterShadow(i,A,P,F,H,Z,null)}}let z=A.children;for(let H=0,X=z.length;H<X;H++)b(z[H],P,F,M,v)}function R(A){A.target.removeEventListener("dispose",R);for(let F in l){let M=l[F],v=A.target.uuid;v in M&&(M[v].dispose(),delete M[v])}}}var $d={[Nr]:Fr,[Or]:kr,[Br]:Vr,[ei]:zr,[Fr]:Nr,[kr]:Or,[Vr]:Br,[zr]:ei};function Kd(i,t){function e(){let C=!1,tt=new oe,it=null,ut=new oe(0,0,0,0);return{setMask:function(K){it!==K&&!C&&(i.colorMask(K,K,K,K),it=K)},setLocked:function(K){C=K},setClear:function(K,Y,pt,Pt,jt){jt===!0&&(K*=Pt,Y*=Pt,pt*=Pt),tt.set(K,Y,pt,Pt),ut.equals(tt)===!1&&(i.clearColor(K,Y,pt,Pt),ut.copy(tt))},reset:function(){C=!1,it=null,ut.set(-1,0,0,0)}}}function n(){let C=!1,tt=!1,it=null,ut=null,K=null;return{setReversed:function(Y){if(tt!==Y){let pt=t.get("EXT_clip_control");Y?pt.clipControlEXT(pt.LOWER_LEFT_EXT,pt.ZERO_TO_ONE_EXT):pt.clipControlEXT(pt.LOWER_LEFT_EXT,pt.NEGATIVE_ONE_TO_ONE_EXT),tt=Y;let Pt=K;K=null,this.setClear(Pt)}},getReversed:function(){return tt},setTest:function(Y){Y?$(i.DEPTH_TEST):dt(i.DEPTH_TEST)},setMask:function(Y){it!==Y&&!C&&(i.depthMask(Y),it=Y)},setFunc:function(Y){if(tt&&(Y=$d[Y]),ut!==Y){switch(Y){case Nr:i.depthFunc(i.NEVER);break;case Fr:i.depthFunc(i.ALWAYS);break;case Or:i.depthFunc(i.LESS);break;case ei:i.depthFunc(i.LEQUAL);break;case Br:i.depthFunc(i.EQUAL);break;case zr:i.depthFunc(i.GEQUAL);break;case kr:i.depthFunc(i.GREATER);break;case Vr:i.depthFunc(i.NOTEQUAL);break;default:i.depthFunc(i.LEQUAL)}ut=Y}},setLocked:function(Y){C=Y},setClear:function(Y){K!==Y&&(tt&&(Y=1-Y),i.clearDepth(Y),K=Y)},reset:function(){C=!1,it=null,ut=null,K=null,tt=!1}}}function s(){let C=!1,tt=null,it=null,ut=null,K=null,Y=null,pt=null,Pt=null,jt=null;return{setTest:function(Xt){C||(Xt?$(i.STENCIL_TEST):dt(i.STENCIL_TEST))},setMask:function(Xt){tt!==Xt&&!C&&(i.stencilMask(Xt),tt=Xt)},setFunc:function(Xt,pn,rn){(it!==Xt||ut!==pn||K!==rn)&&(i.stencilFunc(Xt,pn,rn),it=Xt,ut=pn,K=rn)},setOp:function(Xt,pn,rn){(Y!==Xt||pt!==pn||Pt!==rn)&&(i.stencilOp(Xt,pn,rn),Y=Xt,pt=pn,Pt=rn)},setLocked:function(Xt){C=Xt},setClear:function(Xt){jt!==Xt&&(i.clearStencil(Xt),jt=Xt)},reset:function(){C=!1,tt=null,it=null,ut=null,K=null,Y=null,pt=null,Pt=null,jt=null}}}let r=new e,a=new n,o=new s,c=new WeakMap,l=new WeakMap,h={},d={},f=new WeakMap,p=[],_=null,y=!1,m=null,u=null,w=null,T=null,b=null,R=null,A=null,P=new Ot(0,0,0),F=0,M=!1,v=null,I=null,z=null,H=null,X=null,Z=i.getParameter(i.MAX_COMBINED_TEXTURE_IMAGE_UNITS),W=!1,et=0,k=i.getParameter(i.VERSION);k.indexOf("WebGL")!==-1?(et=parseFloat(/^WebGL (\d)/.exec(k)[1]),W=et>=1):k.indexOf("OpenGL ES")!==-1&&(et=parseFloat(/^OpenGL ES (\d)/.exec(k)[1]),W=et>=2);let rt=null,ct={},St=i.getParameter(i.SCISSOR_BOX),zt=i.getParameter(i.VIEWPORT),Kt=new oe().fromArray(St),ee=new oe().fromArray(zt);function Wt(C,tt,it,ut){let K=new Uint8Array(4),Y=i.createTexture();i.bindTexture(C,Y),i.texParameteri(C,i.TEXTURE_MIN_FILTER,i.NEAREST),i.texParameteri(C,i.TEXTURE_MAG_FILTER,i.NEAREST);for(let pt=0;pt<it;pt++)C===i.TEXTURE_3D||C===i.TEXTURE_2D_ARRAY?i.texImage3D(tt,0,i.RGBA,1,1,ut,0,i.RGBA,i.UNSIGNED_BYTE,K):i.texImage2D(tt+pt,0,i.RGBA,1,1,0,i.RGBA,i.UNSIGNED_BYTE,K);return Y}let q={};q[i.TEXTURE_2D]=Wt(i.TEXTURE_2D,i.TEXTURE_2D,1),q[i.TEXTURE_CUBE_MAP]=Wt(i.TEXTURE_CUBE_MAP,i.TEXTURE_CUBE_MAP_POSITIVE_X,6),q[i.TEXTURE_2D_ARRAY]=Wt(i.TEXTURE_2D_ARRAY,i.TEXTURE_2D_ARRAY,1,1),q[i.TEXTURE_3D]=Wt(i.TEXTURE_3D,i.TEXTURE_3D,1,1),r.setClear(0,0,0,1),a.setClear(1),o.setClear(0),$(i.DEPTH_TEST),a.setFunc(ei),At(!1),mt(ba),$(i.CULL_FACE),ne(bn);function $(C){h[C]!==!0&&(i.enable(C),h[C]=!0)}function dt(C){h[C]!==!1&&(i.disable(C),h[C]=!1)}function Rt(C,tt){return d[C]!==tt?(i.bindFramebuffer(C,tt),d[C]=tt,C===i.DRAW_FRAMEBUFFER&&(d[i.FRAMEBUFFER]=tt),C===i.FRAMEBUFFER&&(d[i.DRAW_FRAMEBUFFER]=tt),!0):!1}function Mt(C,tt){let it=p,ut=!1;if(C){it=f.get(tt),it===void 0&&(it=[],f.set(tt,it));let K=C.textures;if(it.length!==K.length||it[0]!==i.COLOR_ATTACHMENT0){for(let Y=0,pt=K.length;Y<pt;Y++)it[Y]=i.COLOR_ATTACHMENT0+Y;it.length=K.length,ut=!0}}else it[0]!==i.BACK&&(it[0]=i.BACK,ut=!0);ut&&i.drawBuffers(it)}function Vt(C){return _!==C?(i.useProgram(C),_=C,!0):!1}let xe={[On]:i.FUNC_ADD,[e1]:i.FUNC_SUBTRACT,[n1]:i.FUNC_REVERSE_SUBTRACT};xe[i1]=i.MIN,xe[s1]=i.MAX;let E={[r1]:i.ZERO,[a1]:i.ONE,[o1]:i.SRC_COLOR,[cr]:i.SRC_ALPHA,[f1]:i.SRC_ALPHA_SATURATE,[u1]:i.DST_COLOR,[c1]:i.DST_ALPHA,[l1]:i.ONE_MINUS_SRC_COLOR,[hr]:i.ONE_MINUS_SRC_ALPHA,[d1]:i.ONE_MINUS_DST_COLOR,[h1]:i.ONE_MINUS_DST_ALPHA,[p1]:i.CONSTANT_COLOR,[m1]:i.ONE_MINUS_CONSTANT_COLOR,[g1]:i.CONSTANT_ALPHA,[_1]:i.ONE_MINUS_CONSTANT_ALPHA};function ne(C,tt,it,ut,K,Y,pt,Pt,jt,Xt){if(C===bn){y===!0&&(dt(i.BLEND),y=!1);return}if(y===!1&&($(i.BLEND),y=!0),C!==t1){if(C!==m||Xt!==M){if((u!==On||b!==On)&&(i.blendEquation(i.FUNC_ADD),u=On,b=On),Xt)switch(C){case ti:i.blendFuncSeparate(i.ONE,i.ONE_MINUS_SRC_ALPHA,i.ONE,i.ONE_MINUS_SRC_ALPHA);break;case Ta:i.blendFunc(i.ONE,i.ONE);break;case wa:i.blendFuncSeparate(i.ZERO,i.ONE_MINUS_SRC_COLOR,i.ZERO,i.ONE);break;case Aa:i.blendFuncSeparate(i.DST_COLOR,i.ONE_MINUS_SRC_ALPHA,i.ZERO,i.ONE);break;default:console.error("THREE.WebGLState: Invalid blending: ",C);break}else switch(C){case ti:i.blendFuncSeparate(i.SRC_ALPHA,i.ONE_MINUS_SRC_ALPHA,i.ONE,i.ONE_MINUS_SRC_ALPHA);break;case Ta:i.blendFuncSeparate(i.SRC_ALPHA,i.ONE,i.ONE,i.ONE);break;case wa:console.error("THREE.WebGLState: SubtractiveBlending requires material.premultipliedAlpha = true");break;case Aa:console.error("THREE.WebGLState: MultiplyBlending requires material.premultipliedAlpha = true");break;default:console.error("THREE.WebGLState: Invalid blending: ",C);break}w=null,T=null,R=null,A=null,P.set(0,0,0),F=0,m=C,M=Xt}return}K=K||tt,Y=Y||it,pt=pt||ut,(tt!==u||K!==b)&&(i.blendEquationSeparate(xe[tt],xe[K]),u=tt,b=K),(it!==w||ut!==T||Y!==R||pt!==A)&&(i.blendFuncSeparate(E[it],E[ut],E[Y],E[pt]),w=it,T=ut,R=Y,A=pt),(Pt.equals(P)===!1||jt!==F)&&(i.blendColor(Pt.r,Pt.g,Pt.b,jt),P.copy(Pt),F=jt),m=C,M=!1}function Dt(C,tt){C.side===hn?dt(i.CULL_FACE):$(i.CULL_FACE);let it=C.side===we;tt&&(it=!it),At(it),C.blending===ti&&C.transparent===!1?ne(bn):ne(C.blending,C.blendEquation,C.blendSrc,C.blendDst,C.blendEquationAlpha,C.blendSrcAlpha,C.blendDstAlpha,C.blendColor,C.blendAlpha,C.premultipliedAlpha),a.setFunc(C.depthFunc),a.setTest(C.depthTest),a.setMask(C.depthWrite),r.setMask(C.colorWrite);let ut=C.stencilWrite;o.setTest(ut),ut&&(o.setMask(C.stencilWriteMask),o.setFunc(C.stencilFunc,C.stencilRef,C.stencilFuncMask),o.setOp(C.stencilFail,C.stencilZFail,C.stencilZPass)),gt(C.polygonOffset,C.polygonOffsetFactor,C.polygonOffsetUnits),C.alphaToCoverage===!0?$(i.SAMPLE_ALPHA_TO_COVERAGE):dt(i.SAMPLE_ALPHA_TO_COVERAGE)}function At(C){v!==C&&(C?i.frontFace(i.CW):i.frontFace(i.CCW),v=C)}function mt(C){C!==Ko?($(i.CULL_FACE),C!==I&&(C===ba?i.cullFace(i.BACK):C===jo?i.cullFace(i.FRONT):i.cullFace(i.FRONT_AND_BACK))):dt(i.CULL_FACE),I=C}function ie(C){C!==z&&(W&&i.lineWidth(C),z=C)}function gt(C,tt,it){C?($(i.POLYGON_OFFSET_FILL),(H!==tt||X!==it)&&(i.polygonOffset(tt,it),H=tt,X=it)):dt(i.POLYGON_OFFSET_FILL)}function Nt(C){C?$(i.SCISSOR_TEST):dt(i.SCISSOR_TEST)}function me(C){C===void 0&&(C=i.TEXTURE0+Z-1),rt!==C&&(i.activeTexture(C),rt=C)}function he(C,tt,it){it===void 0&&(rt===null?it=i.TEXTURE0+Z-1:it=rt);let ut=ct[it];ut===void 0&&(ut={type:void 0,texture:void 0},ct[it]=ut),(ut.type!==C||ut.texture!==tt)&&(rt!==it&&(i.activeTexture(it),rt=it),i.bindTexture(C,tt||q[C]),ut.type=C,ut.texture=tt)}function S(){let C=ct[rt];C!==void 0&&C.type!==void 0&&(i.bindTexture(C.type,null),C.type=void 0,C.texture=void 0)}function g(){try{i.compressedTexImage2D(...arguments)}catch(C){console.error("THREE.WebGLState:",C)}}function N(){try{i.compressedTexImage3D(...arguments)}catch(C){console.error("THREE.WebGLState:",C)}}function G(){try{i.texSubImage2D(...arguments)}catch(C){console.error("THREE.WebGLState:",C)}}function J(){try{i.texSubImage3D(...arguments)}catch(C){console.error("THREE.WebGLState:",C)}}function V(){try{i.compressedTexSubImage2D(...arguments)}catch(C){console.error("THREE.WebGLState:",C)}}function vt(){try{i.compressedTexSubImage3D(...arguments)}catch(C){console.error("THREE.WebGLState:",C)}}function nt(){try{i.texStorage2D(...arguments)}catch(C){console.error("THREE.WebGLState:",C)}}function _t(){try{i.texStorage3D(...arguments)}catch(C){console.error("THREE.WebGLState:",C)}}function xt(){try{i.texImage2D(...arguments)}catch(C){console.error("THREE.WebGLState:",C)}}function Q(){try{i.texImage3D(...arguments)}catch(C){console.error("THREE.WebGLState:",C)}}function lt(C){Kt.equals(C)===!1&&(i.scissor(C.x,C.y,C.z,C.w),Kt.copy(C))}function wt(C){ee.equals(C)===!1&&(i.viewport(C.x,C.y,C.z,C.w),ee.copy(C))}function yt(C,tt){let it=l.get(tt);it===void 0&&(it=new WeakMap,l.set(tt,it));let ut=it.get(C);ut===void 0&&(ut=i.getUniformBlockIndex(tt,C.name),it.set(C,ut))}function at(C,tt){let ut=l.get(tt).get(C);c.get(tt)!==ut&&(i.uniformBlockBinding(tt,ut,C.__bindingPointIndex),c.set(tt,ut))}function Ut(){i.disable(i.BLEND),i.disable(i.CULL_FACE),i.disable(i.DEPTH_TEST),i.disable(i.POLYGON_OFFSET_FILL),i.disable(i.SCISSOR_TEST),i.disable(i.STENCIL_TEST),i.disable(i.SAMPLE_ALPHA_TO_COVERAGE),i.blendEquation(i.FUNC_ADD),i.blendFunc(i.ONE,i.ZERO),i.blendFuncSeparate(i.ONE,i.ZERO,i.ONE,i.ZERO),i.blendColor(0,0,0,0),i.colorMask(!0,!0,!0,!0),i.clearColor(0,0,0,0),i.depthMask(!0),i.depthFunc(i.LESS),a.setReversed(!1),i.clearDepth(1),i.stencilMask(4294967295),i.stencilFunc(i.ALWAYS,0,4294967295),i.stencilOp(i.KEEP,i.KEEP,i.KEEP),i.clearStencil(0),i.cullFace(i.BACK),i.frontFace(i.CCW),i.polygonOffset(0,0),i.activeTexture(i.TEXTURE0),i.bindFramebuffer(i.FRAMEBUFFER,null),i.bindFramebuffer(i.DRAW_FRAMEBUFFER,null),i.bindFramebuffer(i.READ_FRAMEBUFFER,null),i.useProgram(null),i.lineWidth(1),i.scissor(0,0,i.canvas.width,i.canvas.height),i.viewport(0,0,i.canvas.width,i.canvas.height),h={},rt=null,ct={},d={},f=new WeakMap,p=[],_=null,y=!1,m=null,u=null,w=null,T=null,b=null,R=null,A=null,P=new Ot(0,0,0),F=0,M=!1,v=null,I=null,z=null,H=null,X=null,Kt.set(0,0,i.canvas.width,i.canvas.height),ee.set(0,0,i.canvas.width,i.canvas.height),r.reset(),a.reset(),o.reset()}return{buffers:{color:r,depth:a,stencil:o},enable:$,disable:dt,bindFramebuffer:Rt,drawBuffers:Mt,useProgram:Vt,setBlending:ne,setMaterial:Dt,setFlipSided:At,setCullFace:mt,setLineWidth:ie,setPolygonOffset:gt,setScissorTest:Nt,activeTexture:me,bindTexture:he,unbindTexture:S,compressedTexImage2D:g,compressedTexImage3D:N,texImage2D:xt,texImage3D:Q,updateUBOMapping:yt,uniformBlockBinding:at,texStorage2D:nt,texStorage3D:_t,texSubImage2D:G,texSubImage3D:J,compressedTexSubImage2D:V,compressedTexSubImage3D:vt,scissor:lt,viewport:wt,reset:Ut}}function jd(i,t,e,n,s,r,a){let o=t.has("WEBGL_multisampled_render_to_texture")?t.get("WEBGL_multisampled_render_to_texture"):null,c=typeof navigator>"u"?!1:/OculusBrowser/g.test(navigator.userAgent),l=new It,h=new WeakMap,d,f=new WeakMap,p=!1;try{p=typeof OffscreenCanvas<"u"&&new OffscreenCanvas(1,1).getContext("2d")!==null}catch{}function _(S,g){return p?new OffscreenCanvas(S,g):us("canvas")}function y(S,g,N){let G=1,J=he(S);if((J.width>N||J.height>N)&&(G=N/Math.max(J.width,J.height)),G<1)if(typeof HTMLImageElement<"u"&&S instanceof HTMLImageElement||typeof HTMLCanvasElement<"u"&&S instanceof HTMLCanvasElement||typeof ImageBitmap<"u"&&S instanceof ImageBitmap||typeof VideoFrame<"u"&&S instanceof VideoFrame){let V=Math.floor(G*J.width),vt=Math.floor(G*J.height);d===void 0&&(d=_(V,vt));let nt=g?_(V,vt):d;return nt.width=V,nt.height=vt,nt.getContext("2d").drawImage(S,0,0,V,vt),console.warn("THREE.WebGLRenderer: Texture has been resized from ("+J.width+"x"+J.height+") to ("+V+"x"+vt+")."),nt}else return"data"in S&&console.warn("THREE.WebGLRenderer: Image in DataTexture is too big ("+J.width+"x"+J.height+")."),S;return S}function m(S){return S.generateMipmaps}function u(S){i.generateMipmap(S)}function w(S){return S.isWebGLCubeRenderTarget?i.TEXTURE_CUBE_MAP:S.isWebGL3DRenderTarget?i.TEXTURE_3D:S.isWebGLArrayRenderTarget||S.isCompressedArrayTexture?i.TEXTURE_2D_ARRAY:i.TEXTURE_2D}function T(S,g,N,G,J=!1){if(S!==null){if(i[S]!==void 0)return i[S];console.warn("THREE.WebGLRenderer: Attempt to use non-existing WebGL internal format '"+S+"'")}let V=g;if(g===i.RED&&(N===i.FLOAT&&(V=i.R32F),N===i.HALF_FLOAT&&(V=i.R16F),N===i.UNSIGNED_BYTE&&(V=i.R8)),g===i.RED_INTEGER&&(N===i.UNSIGNED_BYTE&&(V=i.R8UI),N===i.UNSIGNED_SHORT&&(V=i.R16UI),N===i.UNSIGNED_INT&&(V=i.R32UI),N===i.BYTE&&(V=i.R8I),N===i.SHORT&&(V=i.R16I),N===i.INT&&(V=i.R32I)),g===i.RG&&(N===i.FLOAT&&(V=i.RG32F),N===i.HALF_FLOAT&&(V=i.RG16F),N===i.UNSIGNED_BYTE&&(V=i.RG8)),g===i.RG_INTEGER&&(N===i.UNSIGNED_BYTE&&(V=i.RG8UI),N===i.UNSIGNED_SHORT&&(V=i.RG16UI),N===i.UNSIGNED_INT&&(V=i.RG32UI),N===i.BYTE&&(V=i.RG8I),N===i.SHORT&&(V=i.RG16I),N===i.INT&&(V=i.RG32I)),g===i.RGB_INTEGER&&(N===i.UNSIGNED_BYTE&&(V=i.RGB8UI),N===i.UNSIGNED_SHORT&&(V=i.RGB16UI),N===i.UNSIGNED_INT&&(V=i.RGB32UI),N===i.BYTE&&(V=i.RGB8I),N===i.SHORT&&(V=i.RGB16I),N===i.INT&&(V=i.RGB32I)),g===i.RGBA_INTEGER&&(N===i.UNSIGNED_BYTE&&(V=i.RGBA8UI),N===i.UNSIGNED_SHORT&&(V=i.RGBA16UI),N===i.UNSIGNED_INT&&(V=i.RGBA32UI),N===i.BYTE&&(V=i.RGBA8I),N===i.SHORT&&(V=i.RGBA16I),N===i.INT&&(V=i.RGBA32I)),g===i.RGB&&(N===i.UNSIGNED_INT_5_9_9_9_REV&&(V=i.RGB9_E5),N===i.UNSIGNED_INT_10F_11F_11F_REV&&(V=i.R11F_G11F_B10F)),g===i.RGBA){let vt=J?cs:Ht.getTransfer(G);N===i.FLOAT&&(V=i.RGBA32F),N===i.HALF_FLOAT&&(V=i.RGBA16F),N===i.UNSIGNED_BYTE&&(V=vt===Yt?i.SRGB8_ALPHA8:i.RGBA8),N===i.UNSIGNED_SHORT_4_4_4_4&&(V=i.RGBA4),N===i.UNSIGNED_SHORT_5_5_5_1&&(V=i.RGB5_A1)}return(V===i.R16F||V===i.R32F||V===i.RG16F||V===i.RG32F||V===i.RGBA16F||V===i.RGBA32F)&&t.get("EXT_color_buffer_float"),V}function b(S,g){let N;return S?g===null||g===Wn||g===Gi?N=i.DEPTH24_STENCIL8:g===un?N=i.DEPTH32F_STENCIL8:g===Vi&&(N=i.DEPTH24_STENCIL8,console.warn("DepthTexture: 16 bit depth attachment is not supported with stencil. Using 24-bit attachment.")):g===null||g===Wn||g===Gi?N=i.DEPTH_COMPONENT24:g===un?N=i.DEPTH_COMPONENT32F:g===Vi&&(N=i.DEPTH_COMPONENT16),N}function R(S,g){return m(S)===!0||S.isFramebufferTexture&&S.minFilter!==qe&&S.minFilter!==tn?Math.log2(Math.max(g.width,g.height))+1:S.mipmaps!==void 0&&S.mipmaps.length>0?S.mipmaps.length:S.isCompressedTexture&&Array.isArray(S.image)?g.mipmaps.length:1}function A(S){let g=S.target;g.removeEventListener("dispose",A),F(g),g.isVideoTexture&&h.delete(g)}function P(S){let g=S.target;g.removeEventListener("dispose",P),v(g)}function F(S){let g=n.get(S);if(g.__webglInit===void 0)return;let N=S.source,G=f.get(N);if(G){let J=G[g.__cacheKey];J.usedTimes--,J.usedTimes===0&&M(S),Object.keys(G).length===0&&f.delete(N)}n.remove(S)}function M(S){let g=n.get(S);i.deleteTexture(g.__webglTexture);let N=S.source,G=f.get(N);delete G[g.__cacheKey],a.memory.textures--}function v(S){let g=n.get(S);if(S.depthTexture&&(S.depthTexture.dispose(),n.remove(S.depthTexture)),S.isWebGLCubeRenderTarget)for(let G=0;G<6;G++){if(Array.isArray(g.__webglFramebuffer[G]))for(let J=0;J<g.__webglFramebuffer[G].length;J++)i.deleteFramebuffer(g.__webglFramebuffer[G][J]);else i.deleteFramebuffer(g.__webglFramebuffer[G]);g.__webglDepthbuffer&&i.deleteRenderbuffer(g.__webglDepthbuffer[G])}else{if(Array.isArray(g.__webglFramebuffer))for(let G=0;G<g.__webglFramebuffer.length;G++)i.deleteFramebuffer(g.__webglFramebuffer[G]);else i.deleteFramebuffer(g.__webglFramebuffer);if(g.__webglDepthbuffer&&i.deleteRenderbuffer(g.__webglDepthbuffer),g.__webglMultisampledFramebuffer&&i.deleteFramebuffer(g.__webglMultisampledFramebuffer),g.__webglColorRenderbuffer)for(let G=0;G<g.__webglColorRenderbuffer.length;G++)g.__webglColorRenderbuffer[G]&&i.deleteRenderbuffer(g.__webglColorRenderbuffer[G]);g.__webglDepthRenderbuffer&&i.deleteRenderbuffer(g.__webglDepthRenderbuffer)}let N=S.textures;for(let G=0,J=N.length;G<J;G++){let V=n.get(N[G]);V.__webglTexture&&(i.deleteTexture(V.__webglTexture),a.memory.textures--),n.remove(N[G])}n.remove(S)}let I=0;function z(){I=0}function H(){let S=I;return S>=s.maxTextures&&console.warn("THREE.WebGLTextures: Trying to use "+S+" texture units while this GPU supports only "+s.maxTextures),I+=1,S}function X(S){let g=[];return g.push(S.wrapS),g.push(S.wrapT),g.push(S.wrapR||0),g.push(S.magFilter),g.push(S.minFilter),g.push(S.anisotropy),g.push(S.internalFormat),g.push(S.format),g.push(S.type),g.push(S.generateMipmaps),g.push(S.premultiplyAlpha),g.push(S.flipY),g.push(S.unpackAlignment),g.push(S.colorSpace),g.join()}function Z(S,g){let N=n.get(S);if(S.isVideoTexture&&Nt(S),S.isRenderTargetTexture===!1&&S.isExternalTexture!==!0&&S.version>0&&N.__version!==S.version){let G=S.image;if(G===null)console.warn("THREE.WebGLRenderer: Texture marked for update but no image data found.");else if(G.complete===!1)console.warn("THREE.WebGLRenderer: Texture marked for update but image is incomplete");else{q(N,S,g);return}}else S.isExternalTexture&&(N.__webglTexture=S.sourceTexture?S.sourceTexture:null);e.bindTexture(i.TEXTURE_2D,N.__webglTexture,i.TEXTURE0+g)}function W(S,g){let N=n.get(S);if(S.isRenderTargetTexture===!1&&S.version>0&&N.__version!==S.version){q(N,S,g);return}e.bindTexture(i.TEXTURE_2D_ARRAY,N.__webglTexture,i.TEXTURE0+g)}function et(S,g){let N=n.get(S);if(S.isRenderTargetTexture===!1&&S.version>0&&N.__version!==S.version){q(N,S,g);return}e.bindTexture(i.TEXTURE_3D,N.__webglTexture,i.TEXTURE0+g)}function k(S,g){let N=n.get(S);if(S.version>0&&N.__version!==S.version){$(N,S,g);return}e.bindTexture(i.TEXTURE_CUBE_MAP,N.__webglTexture,i.TEXTURE0+g)}let rt={[ur]:i.REPEAT,[Fn]:i.CLAMP_TO_EDGE,[dr]:i.MIRRORED_REPEAT},ct={[qe]:i.NEAREST,[A1]:i.NEAREST_MIPMAP_NEAREST,[Ds]:i.NEAREST_MIPMAP_LINEAR,[tn]:i.LINEAR,[Wr]:i.LINEAR_MIPMAP_NEAREST,[Gn]:i.LINEAR_MIPMAP_LINEAR},St={[P1]:i.NEVER,[O1]:i.ALWAYS,[D1]:i.LESS,[za]:i.LEQUAL,[L1]:i.EQUAL,[F1]:i.GEQUAL,[U1]:i.GREATER,[N1]:i.NOTEQUAL};function zt(S,g){if(g.type===un&&t.has("OES_texture_float_linear")===!1&&(g.magFilter===tn||g.magFilter===Wr||g.magFilter===Ds||g.magFilter===Gn||g.minFilter===tn||g.minFilter===Wr||g.minFilter===Ds||g.minFilter===Gn)&&console.warn("THREE.WebGLRenderer: Unable to use linear filtering with floating point textures. OES_texture_float_linear not supported on this device."),i.texParameteri(S,i.TEXTURE_WRAP_S,rt[g.wrapS]),i.texParameteri(S,i.TEXTURE_WRAP_T,rt[g.wrapT]),(S===i.TEXTURE_3D||S===i.TEXTURE_2D_ARRAY)&&i.texParameteri(S,i.TEXTURE_WRAP_R,rt[g.wrapR]),i.texParameteri(S,i.TEXTURE_MAG_FILTER,ct[g.magFilter]),i.texParameteri(S,i.TEXTURE_MIN_FILTER,ct[g.minFilter]),g.compareFunction&&(i.texParameteri(S,i.TEXTURE_COMPARE_MODE,i.COMPARE_REF_TO_TEXTURE),i.texParameteri(S,i.TEXTURE_COMPARE_FUNC,St[g.compareFunction])),t.has("EXT_texture_filter_anisotropic")===!0){if(g.magFilter===qe||g.minFilter!==Ds&&g.minFilter!==Gn||g.type===un&&t.has("OES_texture_float_linear")===!1)return;if(g.anisotropy>1||n.get(g).__currentAnisotropy){let N=t.get("EXT_texture_filter_anisotropic");i.texParameterf(S,N.TEXTURE_MAX_ANISOTROPY_EXT,Math.min(g.anisotropy,s.getMaxAnisotropy())),n.get(g).__currentAnisotropy=g.anisotropy}}}function Kt(S,g){let N=!1;S.__webglInit===void 0&&(S.__webglInit=!0,g.addEventListener("dispose",A));let G=g.source,J=f.get(G);J===void 0&&(J={},f.set(G,J));let V=X(g);if(V!==S.__cacheKey){J[V]===void 0&&(J[V]={texture:i.createTexture(),usedTimes:0},a.memory.textures++,N=!0),J[V].usedTimes++;let vt=J[S.__cacheKey];vt!==void 0&&(J[S.__cacheKey].usedTimes--,vt.usedTimes===0&&M(g)),S.__cacheKey=V,S.__webglTexture=J[V].texture}return N}function ee(S,g,N){return Math.floor(Math.floor(S/N)/g)}function Wt(S,g,N,G){let V=S.updateRanges;if(V.length===0)e.texSubImage2D(i.TEXTURE_2D,0,0,0,g.width,g.height,N,G,g.data);else{V.sort((Q,lt)=>Q.start-lt.start);let vt=0;for(let Q=1;Q<V.length;Q++){let lt=V[vt],wt=V[Q],yt=lt.start+lt.count,at=ee(wt.start,g.width,4),Ut=ee(lt.start,g.width,4);wt.start<=yt+1&&at===Ut&&ee(wt.start+wt.count-1,g.width,4)===at?lt.count=Math.max(lt.count,wt.start+wt.count-lt.start):(++vt,V[vt]=wt)}V.length=vt+1;let nt=i.getParameter(i.UNPACK_ROW_LENGTH),_t=i.getParameter(i.UNPACK_SKIP_PIXELS),xt=i.getParameter(i.UNPACK_SKIP_ROWS);i.pixelStorei(i.UNPACK_ROW_LENGTH,g.width);for(let Q=0,lt=V.length;Q<lt;Q++){let wt=V[Q],yt=Math.floor(wt.start/4),at=Math.ceil(wt.count/4),Ut=yt%g.width,C=Math.floor(yt/g.width),tt=at,it=1;i.pixelStorei(i.UNPACK_SKIP_PIXELS,Ut),i.pixelStorei(i.UNPACK_SKIP_ROWS,C),e.texSubImage2D(i.TEXTURE_2D,0,Ut,C,tt,it,N,G,g.data)}S.clearUpdateRanges(),i.pixelStorei(i.UNPACK_ROW_LENGTH,nt),i.pixelStorei(i.UNPACK_SKIP_PIXELS,_t),i.pixelStorei(i.UNPACK_SKIP_ROWS,xt)}}function q(S,g,N){let G=i.TEXTURE_2D;(g.isDataArrayTexture||g.isCompressedArrayTexture)&&(G=i.TEXTURE_2D_ARRAY),g.isData3DTexture&&(G=i.TEXTURE_3D);let J=Kt(S,g),V=g.source;e.bindTexture(G,S.__webglTexture,i.TEXTURE0+N);let vt=n.get(V);if(V.version!==vt.__version||J===!0){e.activeTexture(i.TEXTURE0+N);let nt=Ht.getPrimaries(Ht.workingColorSpace),_t=g.colorSpace===Tn?null:Ht.getPrimaries(g.colorSpace),xt=g.colorSpace===Tn||nt===_t?i.NONE:i.BROWSER_DEFAULT_WEBGL;i.pixelStorei(i.UNPACK_FLIP_Y_WEBGL,g.flipY),i.pixelStorei(i.UNPACK_PREMULTIPLY_ALPHA_WEBGL,g.premultiplyAlpha),i.pixelStorei(i.UNPACK_ALIGNMENT,g.unpackAlignment),i.pixelStorei(i.UNPACK_COLORSPACE_CONVERSION_WEBGL,xt);let Q=y(g.image,!1,s.maxTextureSize);Q=me(g,Q);let lt=r.convert(g.format,g.colorSpace),wt=r.convert(g.type),yt=T(g.internalFormat,lt,wt,g.colorSpace,g.isVideoTexture);zt(G,g);let at,Ut=g.mipmaps,C=g.isVideoTexture!==!0,tt=vt.__version===void 0||J===!0,it=V.dataReady,ut=R(g,Q);if(g.isDepthTexture)yt=b(g.format===Wi,g.type),tt&&(C?e.texStorage2D(i.TEXTURE_2D,1,yt,Q.width,Q.height):e.texImage2D(i.TEXTURE_2D,0,yt,Q.width,Q.height,0,lt,wt,null));else if(g.isDataTexture)if(Ut.length>0){C&&tt&&e.texStorage2D(i.TEXTURE_2D,ut,yt,Ut[0].width,Ut[0].height);for(let K=0,Y=Ut.length;K<Y;K++)at=Ut[K],C?it&&e.texSubImage2D(i.TEXTURE_2D,K,0,0,at.width,at.height,lt,wt,at.data):e.texImage2D(i.TEXTURE_2D,K,yt,at.width,at.height,0,lt,wt,at.data);g.generateMipmaps=!1}else C?(tt&&e.texStorage2D(i.TEXTURE_2D,ut,yt,Q.width,Q.height),it&&Wt(g,Q,lt,wt)):e.texImage2D(i.TEXTURE_2D,0,yt,Q.width,Q.height,0,lt,wt,Q.data);else if(g.isCompressedTexture)if(g.isCompressedArrayTexture){C&&tt&&e.texStorage3D(i.TEXTURE_2D_ARRAY,ut,yt,Ut[0].width,Ut[0].height,Q.depth);for(let K=0,Y=Ut.length;K<Y;K++)if(at=Ut[K],g.format!==Je)if(lt!==null)if(C){if(it)if(g.layerUpdates.size>0){let pt=qa(at.width,at.height,g.format,g.type);for(let Pt of g.layerUpdates){let jt=at.data.subarray(Pt*pt/at.data.BYTES_PER_ELEMENT,(Pt+1)*pt/at.data.BYTES_PER_ELEMENT);e.compressedTexSubImage3D(i.TEXTURE_2D_ARRAY,K,0,0,Pt,at.width,at.height,1,lt,jt)}g.clearLayerUpdates()}else e.compressedTexSubImage3D(i.TEXTURE_2D_ARRAY,K,0,0,0,at.width,at.height,Q.depth,lt,at.data)}else e.compressedTexImage3D(i.TEXTURE_2D_ARRAY,K,yt,at.width,at.height,Q.depth,0,at.data,0,0);else console.warn("THREE.WebGLRenderer: Attempt to load unsupported compressed texture format in .uploadTexture()");else C?it&&e.texSubImage3D(i.TEXTURE_2D_ARRAY,K,0,0,0,at.width,at.height,Q.depth,lt,wt,at.data):e.texImage3D(i.TEXTURE_2D_ARRAY,K,yt,at.width,at.height,Q.depth,0,lt,wt,at.data)}else{C&&tt&&e.texStorage2D(i.TEXTURE_2D,ut,yt,Ut[0].width,Ut[0].height);for(let K=0,Y=Ut.length;K<Y;K++)at=Ut[K],g.format!==Je?lt!==null?C?it&&e.compressedTexSubImage2D(i.TEXTURE_2D,K,0,0,at.width,at.height,lt,at.data):e.compressedTexImage2D(i.TEXTURE_2D,K,yt,at.width,at.height,0,at.data):console.warn("THREE.WebGLRenderer: Attempt to load unsupported compressed texture format in .uploadTexture()"):C?it&&e.texSubImage2D(i.TEXTURE_2D,K,0,0,at.width,at.height,lt,wt,at.data):e.texImage2D(i.TEXTURE_2D,K,yt,at.width,at.height,0,lt,wt,at.data)}else if(g.isDataArrayTexture)if(C){if(tt&&e.texStorage3D(i.TEXTURE_2D_ARRAY,ut,yt,Q.width,Q.height,Q.depth),it)if(g.layerUpdates.size>0){let K=qa(Q.width,Q.height,g.format,g.type);for(let Y of g.layerUpdates){let pt=Q.data.subarray(Y*K/Q.data.BYTES_PER_ELEMENT,(Y+1)*K/Q.data.BYTES_PER_ELEMENT);e.texSubImage3D(i.TEXTURE_2D_ARRAY,0,0,0,Y,Q.width,Q.height,1,lt,wt,pt)}g.clearLayerUpdates()}else e.texSubImage3D(i.TEXTURE_2D_ARRAY,0,0,0,0,Q.width,Q.height,Q.depth,lt,wt,Q.data)}else e.texImage3D(i.TEXTURE_2D_ARRAY,0,yt,Q.width,Q.height,Q.depth,0,lt,wt,Q.data);else if(g.isData3DTexture)C?(tt&&e.texStorage3D(i.TEXTURE_3D,ut,yt,Q.width,Q.height,Q.depth),it&&e.texSubImage3D(i.TEXTURE_3D,0,0,0,0,Q.width,Q.height,Q.depth,lt,wt,Q.data)):e.texImage3D(i.TEXTURE_3D,0,yt,Q.width,Q.height,Q.depth,0,lt,wt,Q.data);else if(g.isFramebufferTexture){if(tt)if(C)e.texStorage2D(i.TEXTURE_2D,ut,yt,Q.width,Q.height);else{let K=Q.width,Y=Q.height;for(let pt=0;pt<ut;pt++)e.texImage2D(i.TEXTURE_2D,pt,yt,K,Y,0,lt,wt,null),K>>=1,Y>>=1}}else if(Ut.length>0){if(C&&tt){let K=he(Ut[0]);e.texStorage2D(i.TEXTURE_2D,ut,yt,K.width,K.height)}for(let K=0,Y=Ut.length;K<Y;K++)at=Ut[K],C?it&&e.texSubImage2D(i.TEXTURE_2D,K,0,0,lt,wt,at):e.texImage2D(i.TEXTURE_2D,K,yt,lt,wt,at);g.generateMipmaps=!1}else if(C){if(tt){let K=he(Q);e.texStorage2D(i.TEXTURE_2D,ut,yt,K.width,K.height)}it&&e.texSubImage2D(i.TEXTURE_2D,0,0,0,lt,wt,Q)}else e.texImage2D(i.TEXTURE_2D,0,yt,lt,wt,Q);m(g)&&u(G),vt.__version=V.version,g.onUpdate&&g.onUpdate(g)}S.__version=g.version}function $(S,g,N){if(g.image.length!==6)return;let G=Kt(S,g),J=g.source;e.bindTexture(i.TEXTURE_CUBE_MAP,S.__webglTexture,i.TEXTURE0+N);let V=n.get(J);if(J.version!==V.__version||G===!0){e.activeTexture(i.TEXTURE0+N);let vt=Ht.getPrimaries(Ht.workingColorSpace),nt=g.colorSpace===Tn?null:Ht.getPrimaries(g.colorSpace),_t=g.colorSpace===Tn||vt===nt?i.NONE:i.BROWSER_DEFAULT_WEBGL;i.pixelStorei(i.UNPACK_FLIP_Y_WEBGL,g.flipY),i.pixelStorei(i.UNPACK_PREMULTIPLY_ALPHA_WEBGL,g.premultiplyAlpha),i.pixelStorei(i.UNPACK_ALIGNMENT,g.unpackAlignment),i.pixelStorei(i.UNPACK_COLORSPACE_CONVERSION_WEBGL,_t);let xt=g.isCompressedTexture||g.image[0].isCompressedTexture,Q=g.image[0]&&g.image[0].isDataTexture,lt=[];for(let Y=0;Y<6;Y++)!xt&&!Q?lt[Y]=y(g.image[Y],!0,s.maxCubemapSize):lt[Y]=Q?g.image[Y].image:g.image[Y],lt[Y]=me(g,lt[Y]);let wt=lt[0],yt=r.convert(g.format,g.colorSpace),at=r.convert(g.type),Ut=T(g.internalFormat,yt,at,g.colorSpace),C=g.isVideoTexture!==!0,tt=V.__version===void 0||G===!0,it=J.dataReady,ut=R(g,wt);zt(i.TEXTURE_CUBE_MAP,g);let K;if(xt){C&&tt&&e.texStorage2D(i.TEXTURE_CUBE_MAP,ut,Ut,wt.width,wt.height);for(let Y=0;Y<6;Y++){K=lt[Y].mipmaps;for(let pt=0;pt<K.length;pt++){let Pt=K[pt];g.format!==Je?yt!==null?C?it&&e.compressedTexSubImage2D(i.TEXTURE_CUBE_MAP_POSITIVE_X+Y,pt,0,0,Pt.width,Pt.height,yt,Pt.data):e.compressedTexImage2D(i.TEXTURE_CUBE_MAP_POSITIVE_X+Y,pt,Ut,Pt.width,Pt.height,0,Pt.data):console.warn("THREE.WebGLRenderer: Attempt to load unsupported compressed texture format in .setTextureCube()"):C?it&&e.texSubImage2D(i.TEXTURE_CUBE_MAP_POSITIVE_X+Y,pt,0,0,Pt.width,Pt.height,yt,at,Pt.data):e.texImage2D(i.TEXTURE_CUBE_MAP_POSITIVE_X+Y,pt,Ut,Pt.width,Pt.height,0,yt,at,Pt.data)}}}else{if(K=g.mipmaps,C&&tt){K.length>0&&ut++;let Y=he(lt[0]);e.texStorage2D(i.TEXTURE_CUBE_MAP,ut,Ut,Y.width,Y.height)}for(let Y=0;Y<6;Y++)if(Q){C?it&&e.texSubImage2D(i.TEXTURE_CUBE_MAP_POSITIVE_X+Y,0,0,0,lt[Y].width,lt[Y].height,yt,at,lt[Y].data):e.texImage2D(i.TEXTURE_CUBE_MAP_POSITIVE_X+Y,0,Ut,lt[Y].width,lt[Y].height,0,yt,at,lt[Y].data);for(let pt=0;pt<K.length;pt++){let jt=K[pt].image[Y].image;C?it&&e.texSubImage2D(i.TEXTURE_CUBE_MAP_POSITIVE_X+Y,pt+1,0,0,jt.width,jt.height,yt,at,jt.data):e.texImage2D(i.TEXTURE_CUBE_MAP_POSITIVE_X+Y,pt+1,Ut,jt.width,jt.height,0,yt,at,jt.data)}}else{C?it&&e.texSubImage2D(i.TEXTURE_CUBE_MAP_POSITIVE_X+Y,0,0,0,yt,at,lt[Y]):e.texImage2D(i.TEXTURE_CUBE_MAP_POSITIVE_X+Y,0,Ut,yt,at,lt[Y]);for(let pt=0;pt<K.length;pt++){let Pt=K[pt];C?it&&e.texSubImage2D(i.TEXTURE_CUBE_MAP_POSITIVE_X+Y,pt+1,0,0,yt,at,Pt.image[Y]):e.texImage2D(i.TEXTURE_CUBE_MAP_POSITIVE_X+Y,pt+1,Ut,yt,at,Pt.image[Y])}}}m(g)&&u(i.TEXTURE_CUBE_MAP),V.__version=J.version,g.onUpdate&&g.onUpdate(g)}S.__version=g.version}function dt(S,g,N,G,J,V){let vt=r.convert(N.format,N.colorSpace),nt=r.convert(N.type),_t=T(N.internalFormat,vt,nt,N.colorSpace),xt=n.get(g),Q=n.get(N);if(Q.__renderTarget=g,!xt.__hasExternalTextures){let lt=Math.max(1,g.width>>V),wt=Math.max(1,g.height>>V);J===i.TEXTURE_3D||J===i.TEXTURE_2D_ARRAY?e.texImage3D(J,V,_t,lt,wt,g.depth,0,vt,nt,null):e.texImage2D(J,V,_t,lt,wt,0,vt,nt,null)}e.bindFramebuffer(i.FRAMEBUFFER,S),gt(g)?o.framebufferTexture2DMultisampleEXT(i.FRAMEBUFFER,G,J,Q.__webglTexture,0,ie(g)):(J===i.TEXTURE_2D||J>=i.TEXTURE_CUBE_MAP_POSITIVE_X&&J<=i.TEXTURE_CUBE_MAP_NEGATIVE_Z)&&i.framebufferTexture2D(i.FRAMEBUFFER,G,J,Q.__webglTexture,V),e.bindFramebuffer(i.FRAMEBUFFER,null)}function Rt(S,g,N){if(i.bindRenderbuffer(i.RENDERBUFFER,S),g.depthBuffer){let G=g.depthTexture,J=G&&G.isDepthTexture?G.type:null,V=b(g.stencilBuffer,J),vt=g.stencilBuffer?i.DEPTH_STENCIL_ATTACHMENT:i.DEPTH_ATTACHMENT,nt=ie(g);gt(g)?o.renderbufferStorageMultisampleEXT(i.RENDERBUFFER,nt,V,g.width,g.height):N?i.renderbufferStorageMultisample(i.RENDERBUFFER,nt,V,g.width,g.height):i.renderbufferStorage(i.RENDERBUFFER,V,g.width,g.height),i.framebufferRenderbuffer(i.FRAMEBUFFER,vt,i.RENDERBUFFER,S)}else{let G=g.textures;for(let J=0;J<G.length;J++){let V=G[J],vt=r.convert(V.format,V.colorSpace),nt=r.convert(V.type),_t=T(V.internalFormat,vt,nt,V.colorSpace),xt=ie(g);N&&gt(g)===!1?i.renderbufferStorageMultisample(i.RENDERBUFFER,xt,_t,g.width,g.height):gt(g)?o.renderbufferStorageMultisampleEXT(i.RENDERBUFFER,xt,_t,g.width,g.height):i.renderbufferStorage(i.RENDERBUFFER,_t,g.width,g.height)}}i.bindRenderbuffer(i.RENDERBUFFER,null)}function Mt(S,g){if(g&&g.isWebGLCubeRenderTarget)throw new Error("Depth Texture with cube render targets is not supported");if(e.bindFramebuffer(i.FRAMEBUFFER,S),!(g.depthTexture&&g.depthTexture.isDepthTexture))throw new Error("renderTarget.depthTexture must be an instance of THREE.DepthTexture");let G=n.get(g.depthTexture);G.__renderTarget=g,(!G.__webglTexture||g.depthTexture.image.width!==g.width||g.depthTexture.image.height!==g.height)&&(g.depthTexture.image.width=g.width,g.depthTexture.image.height=g.height,g.depthTexture.needsUpdate=!0),Z(g.depthTexture,0);let J=G.__webglTexture,V=ie(g);if(g.depthTexture.format===Li)gt(g)?o.framebufferTexture2DMultisampleEXT(i.FRAMEBUFFER,i.DEPTH_ATTACHMENT,i.TEXTURE_2D,J,0,V):i.framebufferTexture2D(i.FRAMEBUFFER,i.DEPTH_ATTACHMENT,i.TEXTURE_2D,J,0);else if(g.depthTexture.format===Wi)gt(g)?o.framebufferTexture2DMultisampleEXT(i.FRAMEBUFFER,i.DEPTH_STENCIL_ATTACHMENT,i.TEXTURE_2D,J,0,V):i.framebufferTexture2D(i.FRAMEBUFFER,i.DEPTH_STENCIL_ATTACHMENT,i.TEXTURE_2D,J,0);else throw new Error("Unknown depthTexture format")}function Vt(S){let g=n.get(S),N=S.isWebGLCubeRenderTarget===!0;if(g.__boundDepthTexture!==S.depthTexture){let G=S.depthTexture;if(g.__depthDisposeCallback&&g.__depthDisposeCallback(),G){let J=()=>{delete g.__boundDepthTexture,delete g.__depthDisposeCallback,G.removeEventListener("dispose",J)};G.addEventListener("dispose",J),g.__depthDisposeCallback=J}g.__boundDepthTexture=G}if(S.depthTexture&&!g.__autoAllocateDepthBuffer){if(N)throw new Error("target.depthTexture not supported in Cube render targets");let G=S.texture.mipmaps;G&&G.length>0?Mt(g.__webglFramebuffer[0],S):Mt(g.__webglFramebuffer,S)}else if(N){g.__webglDepthbuffer=[];for(let G=0;G<6;G++)if(e.bindFramebuffer(i.FRAMEBUFFER,g.__webglFramebuffer[G]),g.__webglDepthbuffer[G]===void 0)g.__webglDepthbuffer[G]=i.createRenderbuffer(),Rt(g.__webglDepthbuffer[G],S,!1);else{let J=S.stencilBuffer?i.DEPTH_STENCIL_ATTACHMENT:i.DEPTH_ATTACHMENT,V=g.__webglDepthbuffer[G];i.bindRenderbuffer(i.RENDERBUFFER,V),i.framebufferRenderbuffer(i.FRAMEBUFFER,J,i.RENDERBUFFER,V)}}else{let G=S.texture.mipmaps;if(G&&G.length>0?e.bindFramebuffer(i.FRAMEBUFFER,g.__webglFramebuffer[0]):e.bindFramebuffer(i.FRAMEBUFFER,g.__webglFramebuffer),g.__webglDepthbuffer===void 0)g.__webglDepthbuffer=i.createRenderbuffer(),Rt(g.__webglDepthbuffer,S,!1);else{let J=S.stencilBuffer?i.DEPTH_STENCIL_ATTACHMENT:i.DEPTH_ATTACHMENT,V=g.__webglDepthbuffer;i.bindRenderbuffer(i.RENDERBUFFER,V),i.framebufferRenderbuffer(i.FRAMEBUFFER,J,i.RENDERBUFFER,V)}}e.bindFramebuffer(i.FRAMEBUFFER,null)}function xe(S,g,N){let G=n.get(S);g!==void 0&&dt(G.__webglFramebuffer,S,S.texture,i.COLOR_ATTACHMENT0,i.TEXTURE_2D,0),N!==void 0&&Vt(S)}function E(S){let g=S.texture,N=n.get(S),G=n.get(g);S.addEventListener("dispose",P);let J=S.textures,V=S.isWebGLCubeRenderTarget===!0,vt=J.length>1;if(vt||(G.__webglTexture===void 0&&(G.__webglTexture=i.createTexture()),G.__version=g.version,a.memory.textures++),V){N.__webglFramebuffer=[];for(let nt=0;nt<6;nt++)if(g.mipmaps&&g.mipmaps.length>0){N.__webglFramebuffer[nt]=[];for(let _t=0;_t<g.mipmaps.length;_t++)N.__webglFramebuffer[nt][_t]=i.createFramebuffer()}else N.__webglFramebuffer[nt]=i.createFramebuffer()}else{if(g.mipmaps&&g.mipmaps.length>0){N.__webglFramebuffer=[];for(let nt=0;nt<g.mipmaps.length;nt++)N.__webglFramebuffer[nt]=i.createFramebuffer()}else N.__webglFramebuffer=i.createFramebuffer();if(vt)for(let nt=0,_t=J.length;nt<_t;nt++){let xt=n.get(J[nt]);xt.__webglTexture===void 0&&(xt.__webglTexture=i.createTexture(),a.memory.textures++)}if(S.samples>0&&gt(S)===!1){N.__webglMultisampledFramebuffer=i.createFramebuffer(),N.__webglColorRenderbuffer=[],e.bindFramebuffer(i.FRAMEBUFFER,N.__webglMultisampledFramebuffer);for(let nt=0;nt<J.length;nt++){let _t=J[nt];N.__webglColorRenderbuffer[nt]=i.createRenderbuffer(),i.bindRenderbuffer(i.RENDERBUFFER,N.__webglColorRenderbuffer[nt]);let xt=r.convert(_t.format,_t.colorSpace),Q=r.convert(_t.type),lt=T(_t.internalFormat,xt,Q,_t.colorSpace,S.isXRRenderTarget===!0),wt=ie(S);i.renderbufferStorageMultisample(i.RENDERBUFFER,wt,lt,S.width,S.height),i.framebufferRenderbuffer(i.FRAMEBUFFER,i.COLOR_ATTACHMENT0+nt,i.RENDERBUFFER,N.__webglColorRenderbuffer[nt])}i.bindRenderbuffer(i.RENDERBUFFER,null),S.depthBuffer&&(N.__webglDepthRenderbuffer=i.createRenderbuffer(),Rt(N.__webglDepthRenderbuffer,S,!0)),e.bindFramebuffer(i.FRAMEBUFFER,null)}}if(V){e.bindTexture(i.TEXTURE_CUBE_MAP,G.__webglTexture),zt(i.TEXTURE_CUBE_MAP,g);for(let nt=0;nt<6;nt++)if(g.mipmaps&&g.mipmaps.length>0)for(let _t=0;_t<g.mipmaps.length;_t++)dt(N.__webglFramebuffer[nt][_t],S,g,i.COLOR_ATTACHMENT0,i.TEXTURE_CUBE_MAP_POSITIVE_X+nt,_t);else dt(N.__webglFramebuffer[nt],S,g,i.COLOR_ATTACHMENT0,i.TEXTURE_CUBE_MAP_POSITIVE_X+nt,0);m(g)&&u(i.TEXTURE_CUBE_MAP),e.unbindTexture()}else if(vt){for(let nt=0,_t=J.length;nt<_t;nt++){let xt=J[nt],Q=n.get(xt),lt=i.TEXTURE_2D;(S.isWebGL3DRenderTarget||S.isWebGLArrayRenderTarget)&&(lt=S.isWebGL3DRenderTarget?i.TEXTURE_3D:i.TEXTURE_2D_ARRAY),e.bindTexture(lt,Q.__webglTexture),zt(lt,xt),dt(N.__webglFramebuffer,S,xt,i.COLOR_ATTACHMENT0+nt,lt,0),m(xt)&&u(lt)}e.unbindTexture()}else{let nt=i.TEXTURE_2D;if((S.isWebGL3DRenderTarget||S.isWebGLArrayRenderTarget)&&(nt=S.isWebGL3DRenderTarget?i.TEXTURE_3D:i.TEXTURE_2D_ARRAY),e.bindTexture(nt,G.__webglTexture),zt(nt,g),g.mipmaps&&g.mipmaps.length>0)for(let _t=0;_t<g.mipmaps.length;_t++)dt(N.__webglFramebuffer[_t],S,g,i.COLOR_ATTACHMENT0,nt,_t);else dt(N.__webglFramebuffer,S,g,i.COLOR_ATTACHMENT0,nt,0);m(g)&&u(nt),e.unbindTexture()}S.depthBuffer&&Vt(S)}function ne(S){let g=S.textures;for(let N=0,G=g.length;N<G;N++){let J=g[N];if(m(J)){let V=w(S),vt=n.get(J).__webglTexture;e.bindTexture(V,vt),u(V),e.unbindTexture()}}}let Dt=[],At=[];function mt(S){if(S.samples>0){if(gt(S)===!1){let g=S.textures,N=S.width,G=S.height,J=i.COLOR_BUFFER_BIT,V=S.stencilBuffer?i.DEPTH_STENCIL_ATTACHMENT:i.DEPTH_ATTACHMENT,vt=n.get(S),nt=g.length>1;if(nt)for(let xt=0;xt<g.length;xt++)e.bindFramebuffer(i.FRAMEBUFFER,vt.__webglMultisampledFramebuffer),i.framebufferRenderbuffer(i.FRAMEBUFFER,i.COLOR_ATTACHMENT0+xt,i.RENDERBUFFER,null),e.bindFramebuffer(i.FRAMEBUFFER,vt.__webglFramebuffer),i.framebufferTexture2D(i.DRAW_FRAMEBUFFER,i.COLOR_ATTACHMENT0+xt,i.TEXTURE_2D,null,0);e.bindFramebuffer(i.READ_FRAMEBUFFER,vt.__webglMultisampledFramebuffer);let _t=S.texture.mipmaps;_t&&_t.length>0?e.bindFramebuffer(i.DRAW_FRAMEBUFFER,vt.__webglFramebuffer[0]):e.bindFramebuffer(i.DRAW_FRAMEBUFFER,vt.__webglFramebuffer);for(let xt=0;xt<g.length;xt++){if(S.resolveDepthBuffer&&(S.depthBuffer&&(J|=i.DEPTH_BUFFER_BIT),S.stencilBuffer&&S.resolveStencilBuffer&&(J|=i.STENCIL_BUFFER_BIT)),nt){i.framebufferRenderbuffer(i.READ_FRAMEBUFFER,i.COLOR_ATTACHMENT0,i.RENDERBUFFER,vt.__webglColorRenderbuffer[xt]);let Q=n.get(g[xt]).__webglTexture;i.framebufferTexture2D(i.DRAW_FRAMEBUFFER,i.COLOR_ATTACHMENT0,i.TEXTURE_2D,Q,0)}i.blitFramebuffer(0,0,N,G,0,0,N,G,J,i.NEAREST),c===!0&&(Dt.length=0,At.length=0,Dt.push(i.COLOR_ATTACHMENT0+xt),S.depthBuffer&&S.resolveDepthBuffer===!1&&(Dt.push(V),At.push(V),i.invalidateFramebuffer(i.DRAW_FRAMEBUFFER,At)),i.invalidateFramebuffer(i.READ_FRAMEBUFFER,Dt))}if(e.bindFramebuffer(i.READ_FRAMEBUFFER,null),e.bindFramebuffer(i.DRAW_FRAMEBUFFER,null),nt)for(let xt=0;xt<g.length;xt++){e.bindFramebuffer(i.FRAMEBUFFER,vt.__webglMultisampledFramebuffer),i.framebufferRenderbuffer(i.FRAMEBUFFER,i.COLOR_ATTACHMENT0+xt,i.RENDERBUFFER,vt.__webglColorRenderbuffer[xt]);let Q=n.get(g[xt]).__webglTexture;e.bindFramebuffer(i.FRAMEBUFFER,vt.__webglFramebuffer),i.framebufferTexture2D(i.DRAW_FRAMEBUFFER,i.COLOR_ATTACHMENT0+xt,i.TEXTURE_2D,Q,0)}e.bindFramebuffer(i.DRAW_FRAMEBUFFER,vt.__webglMultisampledFramebuffer)}else if(S.depthBuffer&&S.resolveDepthBuffer===!1&&c){let g=S.stencilBuffer?i.DEPTH_STENCIL_ATTACHMENT:i.DEPTH_ATTACHMENT;i.invalidateFramebuffer(i.DRAW_FRAMEBUFFER,[g])}}}function ie(S){return Math.min(s.maxSamples,S.samples)}function gt(S){let g=n.get(S);return S.samples>0&&t.has("WEBGL_multisampled_render_to_texture")===!0&&g.__useRenderToTexture!==!1}function Nt(S){let g=a.render.frame;h.get(S)!==g&&(h.set(S,g),S.update())}function me(S,g){let N=S.colorSpace,G=S.format,J=S.type;return S.isCompressedTexture===!0||S.isVideoTexture===!0||N!==ni&&N!==Tn&&(Ht.getTransfer(N)===Yt?(G!==Je||J!==sn)&&console.warn("THREE.WebGLTextures: sRGB encoded textures have to use RGBAFormat and UnsignedByteType."):console.error("THREE.WebGLTextures: Unsupported texture color space:",N)),g}function he(S){return typeof HTMLImageElement<"u"&&S instanceof HTMLImageElement?(l.width=S.naturalWidth||S.width,l.height=S.naturalHeight||S.height):typeof VideoFrame<"u"&&S instanceof VideoFrame?(l.width=S.displayWidth,l.height=S.displayHeight):(l.width=S.width,l.height=S.height),l}this.allocateTextureUnit=H,this.resetTextureUnits=z,this.setTexture2D=Z,this.setTexture2DArray=W,this.setTexture3D=et,this.setTextureCube=k,this.rebindTextures=xe,this.setupRenderTarget=E,this.updateRenderTargetMipmap=ne,this.updateMultisampleRenderTarget=mt,this.setupDepthRenderbuffer=Vt,this.setupFrameBufferTexture=dt,this.useMultisampledRTT=gt}function Qd(i,t){function e(n,s=Tn){let r,a=Ht.getTransfer(s);if(n===sn)return i.UNSIGNED_BYTE;if(n===qr)return i.UNSIGNED_SHORT_4_4_4_4;if(n===Yr)return i.UNSIGNED_SHORT_5_5_5_1;if(n===Da)return i.UNSIGNED_INT_5_9_9_9_REV;if(n===La)return i.UNSIGNED_INT_10F_11F_11F_REV;if(n===Ia)return i.BYTE;if(n===Pa)return i.SHORT;if(n===Vi)return i.UNSIGNED_SHORT;if(n===Xr)return i.INT;if(n===Wn)return i.UNSIGNED_INT;if(n===un)return i.FLOAT;if(n===Hi)return i.HALF_FLOAT;if(n===Ua)return i.ALPHA;if(n===Na)return i.RGB;if(n===Je)return i.RGBA;if(n===Li)return i.DEPTH_COMPONENT;if(n===Wi)return i.DEPTH_STENCIL;if(n===Fa)return i.RED;if(n===Zr)return i.RED_INTEGER;if(n===Oa)return i.RG;if(n===Jr)return i.RG_INTEGER;if(n===$r)return i.RGBA_INTEGER;if(n===Ls||n===Us||n===Ns||n===Fs)if(a===Yt)if(r=t.get("WEBGL_compressed_texture_s3tc_srgb"),r!==null){if(n===Ls)return r.COMPRESSED_SRGB_S3TC_DXT1_EXT;if(n===Us)return r.COMPRESSED_SRGB_ALPHA_S3TC_DXT1_EXT;if(n===Ns)return r.COMPRESSED_SRGB_ALPHA_S3TC_DXT3_EXT;if(n===Fs)return r.COMPRESSED_SRGB_ALPHA_S3TC_DXT5_EXT}else return null;else if(r=t.get("WEBGL_compressed_texture_s3tc"),r!==null){if(n===Ls)return r.COMPRESSED_RGB_S3TC_DXT1_EXT;if(n===Us)return r.COMPRESSED_RGBA_S3TC_DXT1_EXT;if(n===Ns)return r.COMPRESSED_RGBA_S3TC_DXT3_EXT;if(n===Fs)return r.COMPRESSED_RGBA_S3TC_DXT5_EXT}else return null;if(n===Kr||n===jr||n===Qr||n===t0)if(r=t.get("WEBGL_compressed_texture_pvrtc"),r!==null){if(n===Kr)return r.COMPRESSED_RGB_PVRTC_4BPPV1_IMG;if(n===jr)return r.COMPRESSED_RGB_PVRTC_2BPPV1_IMG;if(n===Qr)return r.COMPRESSED_RGBA_PVRTC_4BPPV1_IMG;if(n===t0)return r.COMPRESSED_RGBA_PVRTC_2BPPV1_IMG}else return null;if(n===e0||n===n0||n===i0)if(r=t.get("WEBGL_compressed_texture_etc"),r!==null){if(n===e0||n===n0)return a===Yt?r.COMPRESSED_SRGB8_ETC2:r.COMPRESSED_RGB8_ETC2;if(n===i0)return a===Yt?r.COMPRESSED_SRGB8_ALPHA8_ETC2_EAC:r.COMPRESSED_RGBA8_ETC2_EAC}else return null;if(n===s0||n===r0||n===a0||n===o0||n===l0||n===c0||n===h0||n===u0||n===d0||n===f0||n===p0||n===m0||n===g0||n===_0)if(r=t.get("WEBGL_compressed_texture_astc"),r!==null){if(n===s0)return a===Yt?r.COMPRESSED_SRGB8_ALPHA8_ASTC_4x4_KHR:r.COMPRESSED_RGBA_ASTC_4x4_KHR;if(n===r0)return a===Yt?r.COMPRESSED_SRGB8_ALPHA8_ASTC_5x4_KHR:r.COMPRESSED_RGBA_ASTC_5x4_KHR;if(n===a0)return a===Yt?r.COMPRESSED_SRGB8_ALPHA8_ASTC_5x5_KHR:r.COMPRESSED_RGBA_ASTC_5x5_KHR;if(n===o0)return a===Yt?r.COMPRESSED_SRGB8_ALPHA8_ASTC_6x5_KHR:r.COMPRESSED_RGBA_ASTC_6x5_KHR;if(n===l0)return a===Yt?r.COMPRESSED_SRGB8_ALPHA8_ASTC_6x6_KHR:r.COMPRESSED_RGBA_ASTC_6x6_KHR;if(n===c0)return a===Yt?r.COMPRESSED_SRGB8_ALPHA8_ASTC_8x5_KHR:r.COMPRESSED_RGBA_ASTC_8x5_KHR;if(n===h0)return a===Yt?r.COMPRESSED_SRGB8_ALPHA8_ASTC_8x6_KHR:r.COMPRESSED_RGBA_ASTC_8x6_KHR;if(n===u0)return a===Yt?r.COMPRESSED_SRGB8_ALPHA8_ASTC_8x8_KHR:r.COMPRESSED_RGBA_ASTC_8x8_KHR;if(n===d0)return a===Yt?r.COMPRESSED_SRGB8_ALPHA8_ASTC_10x5_KHR:r.COMPRESSED_RGBA_ASTC_10x5_KHR;if(n===f0)return a===Yt?r.COMPRESSED_SRGB8_ALPHA8_ASTC_10x6_KHR:r.COMPRESSED_RGBA_ASTC_10x6_KHR;if(n===p0)return a===Yt?r.COMPRESSED_SRGB8_ALPHA8_ASTC_10x8_KHR:r.COMPRESSED_RGBA_ASTC_10x8_KHR;if(n===m0)return a===Yt?r.COMPRESSED_SRGB8_ALPHA8_ASTC_10x10_KHR:r.COMPRESSED_RGBA_ASTC_10x10_KHR;if(n===g0)return a===Yt?r.COMPRESSED_SRGB8_ALPHA8_ASTC_12x10_KHR:r.COMPRESSED_RGBA_ASTC_12x10_KHR;if(n===_0)return a===Yt?r.COMPRESSED_SRGB8_ALPHA8_ASTC_12x12_KHR:r.COMPRESSED_RGBA_ASTC_12x12_KHR}else return null;if(n===x0||n===y0||n===v0)if(r=t.get("EXT_texture_compression_bptc"),r!==null){if(n===x0)return a===Yt?r.COMPRESSED_SRGB_ALPHA_BPTC_UNORM_EXT:r.COMPRESSED_RGBA_BPTC_UNORM_EXT;if(n===y0)return r.COMPRESSED_RGB_BPTC_SIGNED_FLOAT_EXT;if(n===v0)return r.COMPRESSED_RGB_BPTC_UNSIGNED_FLOAT_EXT}else return null;if(n===M0||n===S0||n===b0||n===E0)if(r=t.get("EXT_texture_compression_rgtc"),r!==null){if(n===M0)return r.COMPRESSED_RED_RGTC1_EXT;if(n===S0)return r.COMPRESSED_SIGNED_RED_RGTC1_EXT;if(n===b0)return r.COMPRESSED_RED_GREEN_RGTC2_EXT;if(n===E0)return r.COMPRESSED_SIGNED_RED_GREEN_RGTC2_EXT}else return null;return n===Gi?i.UNSIGNED_INT_24_8:i[n]!==void 0?i[n]:null}return{convert:e}}var tf=`
void main() {

	gl_Position = vec4( position, 1.0 );

}`,ef=`
uniform sampler2DArray depthColor;
uniform float depthWidth;
uniform float depthHeight;

void main() {

	vec2 coord = vec2( gl_FragCoord.x / depthWidth, gl_FragCoord.y / depthHeight );

	if ( coord.x >= 1.0 ) {

		gl_FragDepth = texture( depthColor, vec3( coord.x - 1.0, coord.y, 1 ) ).r;

	} else {

		gl_FragDepth = texture( depthColor, vec3( coord.x, coord.y, 0 ) ).r;

	}

}`,ro=class{constructor(){this.texture=null,this.mesh=null,this.depthNear=0,this.depthFar=0}init(t,e){if(this.texture===null){let n=new bs(t.texture);(t.depthNear!==e.depthNear||t.depthFar!==e.depthFar)&&(this.depthNear=t.depthNear,this.depthFar=t.depthFar),this.texture=n}}getMesh(t){if(this.texture!==null&&this.mesh===null){let e=t.cameras[0].viewport,n=new nn({vertexShader:tf,fragmentShader:ef,uniforms:{depthColor:{value:this.texture},depthWidth:{value:e.z},depthHeight:{value:e.w}}});this.mesh=new Te(new ri(20,20),n)}return this.mesh}reset(){this.texture=null,this.mesh=null}getDepthTexture(){return this.texture}},ao=class extends an{constructor(t,e){super();let n=this,s=null,r=1,a=null,o="local-floor",c=1,l=null,h=null,d=null,f=null,p=null,_=null,y=typeof XRWebGLBinding<"u",m=new ro,u={},w=e.getContextAttributes(),T=null,b=null,R=[],A=[],P=new It,F=null,M=new Re;M.viewport=new oe;let v=new Re;v.viewport=new oe;let I=[M,v],z=new Ur,H=null,X=null;this.cameraAutoUpdate=!0,this.enabled=!1,this.isPresenting=!1,this.getController=function(q){let $=R[q];return $===void 0&&($=new Bi,R[q]=$),$.getTargetRaySpace()},this.getControllerGrip=function(q){let $=R[q];return $===void 0&&($=new Bi,R[q]=$),$.getGripSpace()},this.getHand=function(q){let $=R[q];return $===void 0&&($=new Bi,R[q]=$),$.getHandSpace()};function Z(q){let $=A.indexOf(q.inputSource);if($===-1)return;let dt=R[$];dt!==void 0&&(dt.update(q.inputSource,q.frame,l||a),dt.dispatchEvent({type:q.type,data:q.inputSource}))}function W(){s.removeEventListener("select",Z),s.removeEventListener("selectstart",Z),s.removeEventListener("selectend",Z),s.removeEventListener("squeeze",Z),s.removeEventListener("squeezestart",Z),s.removeEventListener("squeezeend",Z),s.removeEventListener("end",W),s.removeEventListener("inputsourceschange",et);for(let q=0;q<R.length;q++){let $=A[q];$!==null&&(A[q]=null,R[q].disconnect($))}H=null,X=null,m.reset();for(let q in u)delete u[q];t.setRenderTarget(T),p=null,f=null,d=null,s=null,b=null,Wt.stop(),n.isPresenting=!1,t.setPixelRatio(F),t.setSize(P.width,P.height,!1),n.dispatchEvent({type:"sessionend"})}this.setFramebufferScaleFactor=function(q){r=q,n.isPresenting===!0&&console.warn("THREE.WebXRManager: Cannot change framebuffer scale while presenting.")},this.setReferenceSpaceType=function(q){o=q,n.isPresenting===!0&&console.warn("THREE.WebXRManager: Cannot change reference space type while presenting.")},this.getReferenceSpace=function(){return l||a},this.setReferenceSpace=function(q){l=q},this.getBaseLayer=function(){return f!==null?f:p},this.getBinding=function(){return d===null&&y&&(d=new XRWebGLBinding(s,e)),d},this.getFrame=function(){return _},this.getSession=function(){return s},this.setSession=async function(q){if(s=q,s!==null){if(T=t.getRenderTarget(),s.addEventListener("select",Z),s.addEventListener("selectstart",Z),s.addEventListener("selectend",Z),s.addEventListener("squeeze",Z),s.addEventListener("squeezestart",Z),s.addEventListener("squeezeend",Z),s.addEventListener("end",W),s.addEventListener("inputsourceschange",et),w.xrCompatible!==!0&&await e.makeXRCompatible(),F=t.getPixelRatio(),t.getSize(P),y&&"createProjectionLayer"in XRWebGLBinding.prototype){let dt=null,Rt=null,Mt=null;w.depth&&(Mt=w.stencil?e.DEPTH24_STENCIL8:e.DEPTH_COMPONENT24,dt=w.stencil?Wi:Li,Rt=w.stencil?Gi:Wn);let Vt={colorFormat:e.RGBA8,depthFormat:Mt,scaleFactor:r};d=this.getBinding(),f=d.createProjectionLayer(Vt),s.updateRenderState({layers:[f]}),t.setPixelRatio(1),t.setSize(f.textureWidth,f.textureHeight,!1),b=new on(f.textureWidth,f.textureHeight,{format:Je,type:sn,depthTexture:new Ss(f.textureWidth,f.textureHeight,Rt,void 0,void 0,void 0,void 0,void 0,void 0,dt),stencilBuffer:w.stencil,colorSpace:t.outputColorSpace,samples:w.antialias?4:0,resolveDepthBuffer:f.ignoreDepthValues===!1,resolveStencilBuffer:f.ignoreDepthValues===!1})}else{let dt={antialias:w.antialias,alpha:!0,depth:w.depth,stencil:w.stencil,framebufferScaleFactor:r};p=new XRWebGLLayer(s,e,dt),s.updateRenderState({baseLayer:p}),t.setPixelRatio(1),t.setSize(p.framebufferWidth,p.framebufferHeight,!1),b=new on(p.framebufferWidth,p.framebufferHeight,{format:Je,type:sn,colorSpace:t.outputColorSpace,stencilBuffer:w.stencil,resolveDepthBuffer:p.ignoreDepthValues===!1,resolveStencilBuffer:p.ignoreDepthValues===!1})}b.isXRRenderTarget=!0,this.setFoveation(c),l=null,a=await s.requestReferenceSpace(o),Wt.setContext(s),Wt.start(),n.isPresenting=!0,n.dispatchEvent({type:"sessionstart"})}},this.getEnvironmentBlendMode=function(){if(s!==null)return s.environmentBlendMode},this.getDepthTexture=function(){return m.getDepthTexture()};function et(q){for(let $=0;$<q.removed.length;$++){let dt=q.removed[$],Rt=A.indexOf(dt);Rt>=0&&(A[Rt]=null,R[Rt].disconnect(dt))}for(let $=0;$<q.added.length;$++){let dt=q.added[$],Rt=A.indexOf(dt);if(Rt===-1){for(let Vt=0;Vt<R.length;Vt++)if(Vt>=A.length){A.push(dt),Rt=Vt;break}else if(A[Vt]===null){A[Vt]=dt,Rt=Vt;break}if(Rt===-1)break}let Mt=R[Rt];Mt&&Mt.connect(dt)}}let k=new U,rt=new U;function ct(q,$,dt){k.setFromMatrixPosition($.matrixWorld),rt.setFromMatrixPosition(dt.matrixWorld);let Rt=k.distanceTo(rt),Mt=$.projectionMatrix.elements,Vt=dt.projectionMatrix.elements,xe=Mt[14]/(Mt[10]-1),E=Mt[14]/(Mt[10]+1),ne=(Mt[9]+1)/Mt[5],Dt=(Mt[9]-1)/Mt[5],At=(Mt[8]-1)/Mt[0],mt=(Vt[8]+1)/Vt[0],ie=xe*At,gt=xe*mt,Nt=Rt/(-At+mt),me=Nt*-At;if($.matrixWorld.decompose(q.position,q.quaternion,q.scale),q.translateX(me),q.translateZ(Nt),q.matrixWorld.compose(q.position,q.quaternion,q.scale),q.matrixWorldInverse.copy(q.matrixWorld).invert(),Mt[10]===-1)q.projectionMatrix.copy($.projectionMatrix),q.projectionMatrixInverse.copy($.projectionMatrixInverse);else{let he=xe+Nt,S=E+Nt,g=ie-me,N=gt+(Rt-me),G=ne*E/S*he,J=Dt*E/S*he;q.projectionMatrix.makePerspective(g,N,G,J,he,S),q.projectionMatrixInverse.copy(q.projectionMatrix).invert()}}function St(q,$){$===null?q.matrixWorld.copy(q.matrix):q.matrixWorld.multiplyMatrices($.matrixWorld,q.matrix),q.matrixWorldInverse.copy(q.matrixWorld).invert()}this.updateCamera=function(q){if(s===null)return;let $=q.near,dt=q.far;m.texture!==null&&(m.depthNear>0&&($=m.depthNear),m.depthFar>0&&(dt=m.depthFar)),z.near=v.near=M.near=$,z.far=v.far=M.far=dt,(H!==z.near||X!==z.far)&&(s.updateRenderState({depthNear:z.near,depthFar:z.far}),H=z.near,X=z.far),z.layers.mask=q.layers.mask|6,M.layers.mask=z.layers.mask&3,v.layers.mask=z.layers.mask&5;let Rt=q.parent,Mt=z.cameras;St(z,Rt);for(let Vt=0;Vt<Mt.length;Vt++)St(Mt[Vt],Rt);Mt.length===2?ct(z,M,v):z.projectionMatrix.copy(M.projectionMatrix),zt(q,z,Rt)};function zt(q,$,dt){dt===null?q.matrix.copy($.matrixWorld):(q.matrix.copy(dt.matrixWorld),q.matrix.invert(),q.matrix.multiply($.matrixWorld)),q.matrix.decompose(q.position,q.quaternion,q.scale),q.updateMatrixWorld(!0),q.projectionMatrix.copy($.projectionMatrix),q.projectionMatrixInverse.copy($.projectionMatrixInverse),q.isPerspectiveCamera&&(q.fov=Ui*2*Math.atan(1/q.projectionMatrix.elements[5]),q.zoom=1)}this.getCamera=function(){return z},this.getFoveation=function(){if(!(f===null&&p===null))return c},this.setFoveation=function(q){c=q,f!==null&&(f.fixedFoveation=q),p!==null&&p.fixedFoveation!==void 0&&(p.fixedFoveation=q)},this.hasDepthSensing=function(){return m.texture!==null},this.getDepthSensingMesh=function(){return m.getMesh(z)},this.getCameraTexture=function(q){return u[q]};let Kt=null;function ee(q,$){if(h=$.getViewerPose(l||a),_=$,h!==null){let dt=h.views;p!==null&&(t.setRenderTargetFramebuffer(b,p.framebuffer),t.setRenderTarget(b));let Rt=!1;dt.length!==z.cameras.length&&(z.cameras.length=0,Rt=!0);for(let E=0;E<dt.length;E++){let ne=dt[E],Dt=null;if(p!==null)Dt=p.getViewport(ne);else{let mt=d.getViewSubImage(f,ne);Dt=mt.viewport,E===0&&(t.setRenderTargetTextures(b,mt.colorTexture,mt.depthStencilTexture),t.setRenderTarget(b))}let At=I[E];At===void 0&&(At=new Re,At.layers.enable(E),At.viewport=new oe,I[E]=At),At.matrix.fromArray(ne.transform.matrix),At.matrix.decompose(At.position,At.quaternion,At.scale),At.projectionMatrix.fromArray(ne.projectionMatrix),At.projectionMatrixInverse.copy(At.projectionMatrix).invert(),At.viewport.set(Dt.x,Dt.y,Dt.width,Dt.height),E===0&&(z.matrix.copy(At.matrix),z.matrix.decompose(z.position,z.quaternion,z.scale)),Rt===!0&&z.cameras.push(At)}let Mt=s.enabledFeatures;if(Mt&&Mt.includes("depth-sensing")&&s.depthUsage=="gpu-optimized"&&y){d=n.getBinding();let E=d.getDepthInformation(dt[0]);E&&E.isValid&&E.texture&&m.init(E,s.renderState)}if(Mt&&Mt.includes("camera-access")&&y){t.state.unbindTexture(),d=n.getBinding();for(let E=0;E<dt.length;E++){let ne=dt[E].camera;if(ne){let Dt=u[ne];Dt||(Dt=new bs,u[ne]=Dt);let At=d.getCameraImage(ne);Dt.sourceTexture=At}}}}for(let dt=0;dt<R.length;dt++){let Rt=A[dt],Mt=R[dt];Rt!==null&&Mt!==void 0&&Mt.update(Rt,$,l||a)}Kt&&Kt(q,$),$.detectedPlanes&&n.dispatchEvent({type:"planesdetected",data:$}),_=null}let Wt=new dl;Wt.setAnimationLoop(ee),this.setAnimationLoop=function(q){Kt=q},this.dispose=function(){}}},di=new en,nf=new se;function sf(i,t){function e(m,u){m.matrixAutoUpdate===!0&&m.updateMatrix(),u.value.copy(m.matrix)}function n(m,u){u.color.getRGB(m.fogColor.value,Ga(i)),u.isFog?(m.fogNear.value=u.near,m.fogFar.value=u.far):u.isFogExp2&&(m.fogDensity.value=u.density)}function s(m,u,w,T,b){u.isMeshBasicMaterial||u.isMeshLambertMaterial?r(m,u):u.isMeshToonMaterial?(r(m,u),d(m,u)):u.isMeshPhongMaterial?(r(m,u),h(m,u)):u.isMeshStandardMaterial?(r(m,u),f(m,u),u.isMeshPhysicalMaterial&&p(m,u,b)):u.isMeshMatcapMaterial?(r(m,u),_(m,u)):u.isMeshDepthMaterial?r(m,u):u.isMeshDistanceMaterial?(r(m,u),y(m,u)):u.isMeshNormalMaterial?r(m,u):u.isLineBasicMaterial?(a(m,u),u.isLineDashedMaterial&&o(m,u)):u.isPointsMaterial?c(m,u,w,T):u.isSpriteMaterial?l(m,u):u.isShadowMaterial?(m.color.value.copy(u.color),m.opacity.value=u.opacity):u.isShaderMaterial&&(u.uniformsNeedUpdate=!1)}function r(m,u){m.opacity.value=u.opacity,u.color&&m.diffuse.value.copy(u.color),u.emissive&&m.emissive.value.copy(u.emissive).multiplyScalar(u.emissiveIntensity),u.map&&(m.map.value=u.map,e(u.map,m.mapTransform)),u.alphaMap&&(m.alphaMap.value=u.alphaMap,e(u.alphaMap,m.alphaMapTransform)),u.bumpMap&&(m.bumpMap.value=u.bumpMap,e(u.bumpMap,m.bumpMapTransform),m.bumpScale.value=u.bumpScale,u.side===we&&(m.bumpScale.value*=-1)),u.normalMap&&(m.normalMap.value=u.normalMap,e(u.normalMap,m.normalMapTransform),m.normalScale.value.copy(u.normalScale),u.side===we&&m.normalScale.value.negate()),u.displacementMap&&(m.displacementMap.value=u.displacementMap,e(u.displacementMap,m.displacementMapTransform),m.displacementScale.value=u.displacementScale,m.displacementBias.value=u.displacementBias),u.emissiveMap&&(m.emissiveMap.value=u.emissiveMap,e(u.emissiveMap,m.emissiveMapTransform)),u.specularMap&&(m.specularMap.value=u.specularMap,e(u.specularMap,m.specularMapTransform)),u.alphaTest>0&&(m.alphaTest.value=u.alphaTest);let w=t.get(u),T=w.envMap,b=w.envMapRotation;T&&(m.envMap.value=T,di.copy(b),di.x*=-1,di.y*=-1,di.z*=-1,T.isCubeTexture&&T.isRenderTargetTexture===!1&&(di.y*=-1,di.z*=-1),m.envMapRotation.value.setFromMatrix4(nf.makeRotationFromEuler(di)),m.flipEnvMap.value=T.isCubeTexture&&T.isRenderTargetTexture===!1?-1:1,m.reflectivity.value=u.reflectivity,m.ior.value=u.ior,m.refractionRatio.value=u.refractionRatio),u.lightMap&&(m.lightMap.value=u.lightMap,m.lightMapIntensity.value=u.lightMapIntensity,e(u.lightMap,m.lightMapTransform)),u.aoMap&&(m.aoMap.value=u.aoMap,m.aoMapIntensity.value=u.aoMapIntensity,e(u.aoMap,m.aoMapTransform))}function a(m,u){m.diffuse.value.copy(u.color),m.opacity.value=u.opacity,u.map&&(m.map.value=u.map,e(u.map,m.mapTransform))}function o(m,u){m.dashSize.value=u.dashSize,m.totalSize.value=u.dashSize+u.gapSize,m.scale.value=u.scale}function c(m,u,w,T){m.diffuse.value.copy(u.color),m.opacity.value=u.opacity,m.size.value=u.size*w,m.scale.value=T*.5,u.map&&(m.map.value=u.map,e(u.map,m.uvTransform)),u.alphaMap&&(m.alphaMap.value=u.alphaMap,e(u.alphaMap,m.alphaMapTransform)),u.alphaTest>0&&(m.alphaTest.value=u.alphaTest)}function l(m,u){m.diffuse.value.copy(u.color),m.opacity.value=u.opacity,m.rotation.value=u.rotation,u.map&&(m.map.value=u.map,e(u.map,m.mapTransform)),u.alphaMap&&(m.alphaMap.value=u.alphaMap,e(u.alphaMap,m.alphaMapTransform)),u.alphaTest>0&&(m.alphaTest.value=u.alphaTest)}function h(m,u){m.specular.value.copy(u.specular),m.shininess.value=Math.max(u.shininess,1e-4)}function d(m,u){u.gradientMap&&(m.gradientMap.value=u.gradientMap)}function f(m,u){m.metalness.value=u.metalness,u.metalnessMap&&(m.metalnessMap.value=u.metalnessMap,e(u.metalnessMap,m.metalnessMapTransform)),m.roughness.value=u.roughness,u.roughnessMap&&(m.roughnessMap.value=u.roughnessMap,e(u.roughnessMap,m.roughnessMapTransform)),u.envMap&&(m.envMapIntensity.value=u.envMapIntensity)}function p(m,u,w){m.ior.value=u.ior,u.sheen>0&&(m.sheenColor.value.copy(u.sheenColor).multiplyScalar(u.sheen),m.sheenRoughness.value=u.sheenRoughness,u.sheenColorMap&&(m.sheenColorMap.value=u.sheenColorMap,e(u.sheenColorMap,m.sheenColorMapTransform)),u.sheenRoughnessMap&&(m.sheenRoughnessMap.value=u.sheenRoughnessMap,e(u.sheenRoughnessMap,m.sheenRoughnessMapTransform))),u.clearcoat>0&&(m.clearcoat.value=u.clearcoat,m.clearcoatRoughness.value=u.clearcoatRoughness,u.clearcoatMap&&(m.clearcoatMap.value=u.clearcoatMap,e(u.clearcoatMap,m.clearcoatMapTransform)),u.clearcoatRoughnessMap&&(m.clearcoatRoughnessMap.value=u.clearcoatRoughnessMap,e(u.clearcoatRoughnessMap,m.clearcoatRoughnessMapTransform)),u.clearcoatNormalMap&&(m.clearcoatNormalMap.value=u.clearcoatNormalMap,e(u.clearcoatNormalMap,m.clearcoatNormalMapTransform),m.clearcoatNormalScale.value.copy(u.clearcoatNormalScale),u.side===we&&m.clearcoatNormalScale.value.negate())),u.dispersion>0&&(m.dispersion.value=u.dispersion),u.iridescence>0&&(m.iridescence.value=u.iridescence,m.iridescenceIOR.value=u.iridescenceIOR,m.iridescenceThicknessMinimum.value=u.iridescenceThicknessRange[0],m.iridescenceThicknessMaximum.value=u.iridescenceThicknessRange[1],u.iridescenceMap&&(m.iridescenceMap.value=u.iridescenceMap,e(u.iridescenceMap,m.iridescenceMapTransform)),u.iridescenceThicknessMap&&(m.iridescenceThicknessMap.value=u.iridescenceThicknessMap,e(u.iridescenceThicknessMap,m.iridescenceThicknessMapTransform))),u.transmission>0&&(m.transmission.value=u.transmission,m.transmissionSamplerMap.value=w.texture,m.transmissionSamplerSize.value.set(w.width,w.height),u.transmissionMap&&(m.transmissionMap.value=u.transmissionMap,e(u.transmissionMap,m.transmissionMapTransform)),m.thickness.value=u.thickness,u.thicknessMap&&(m.thicknessMap.value=u.thicknessMap,e(u.thicknessMap,m.thicknessMapTransform)),m.attenuationDistance.value=u.attenuationDistance,m.attenuationColor.value.copy(u.attenuationColor)),u.anisotropy>0&&(m.anisotropyVector.value.set(u.anisotropy*Math.cos(u.anisotropyRotation),u.anisotropy*Math.sin(u.anisotropyRotation)),u.anisotropyMap&&(m.anisotropyMap.value=u.anisotropyMap,e(u.anisotropyMap,m.anisotropyMapTransform))),m.specularIntensity.value=u.specularIntensity,m.specularColor.value.copy(u.specularColor),u.specularColorMap&&(m.specularColorMap.value=u.specularColorMap,e(u.specularColorMap,m.specularColorMapTransform)),u.specularIntensityMap&&(m.specularIntensityMap.value=u.specularIntensityMap,e(u.specularIntensityMap,m.specularIntensityMapTransform))}function _(m,u){u.matcap&&(m.matcap.value=u.matcap)}function y(m,u){let w=t.get(u).light;m.referencePosition.value.setFromMatrixPosition(w.matrixWorld),m.nearDistance.value=w.shadow.camera.near,m.farDistance.value=w.shadow.camera.far}return{refreshFogUniforms:n,refreshMaterialUniforms:s}}function rf(i,t,e,n){let s={},r={},a=[],o=i.getParameter(i.MAX_UNIFORM_BUFFER_BINDINGS);function c(w,T){let b=T.program;n.uniformBlockBinding(w,b)}function l(w,T){let b=s[w.id];b===void 0&&(_(w),b=h(w),s[w.id]=b,w.addEventListener("dispose",m));let R=T.program;n.updateUBOMapping(w,R);let A=t.render.frame;r[w.id]!==A&&(f(w),r[w.id]=A)}function h(w){let T=d();w.__bindingPointIndex=T;let b=i.createBuffer(),R=w.__size,A=w.usage;return i.bindBuffer(i.UNIFORM_BUFFER,b),i.bufferData(i.UNIFORM_BUFFER,R,A),i.bindBuffer(i.UNIFORM_BUFFER,null),i.bindBufferBase(i.UNIFORM_BUFFER,T,b),b}function d(){for(let w=0;w<o;w++)if(a.indexOf(w)===-1)return a.push(w),w;return console.error("THREE.WebGLRenderer: Maximum number of simultaneously usable uniforms groups reached."),0}function f(w){let T=s[w.id],b=w.uniforms,R=w.__cache;i.bindBuffer(i.UNIFORM_BUFFER,T);for(let A=0,P=b.length;A<P;A++){let F=Array.isArray(b[A])?b[A]:[b[A]];for(let M=0,v=F.length;M<v;M++){let I=F[M];if(p(I,A,M,R)===!0){let z=I.__offset,H=Array.isArray(I.value)?I.value:[I.value],X=0;for(let Z=0;Z<H.length;Z++){let W=H[Z],et=y(W);typeof W=="number"||typeof W=="boolean"?(I.__data[0]=W,i.bufferSubData(i.UNIFORM_BUFFER,z+X,I.__data)):W.isMatrix3?(I.__data[0]=W.elements[0],I.__data[1]=W.elements[1],I.__data[2]=W.elements[2],I.__data[3]=0,I.__data[4]=W.elements[3],I.__data[5]=W.elements[4],I.__data[6]=W.elements[5],I.__data[7]=0,I.__data[8]=W.elements[6],I.__data[9]=W.elements[7],I.__data[10]=W.elements[8],I.__data[11]=0):(W.toArray(I.__data,X),X+=et.storage/Float32Array.BYTES_PER_ELEMENT)}i.bufferSubData(i.UNIFORM_BUFFER,z,I.__data)}}}i.bindBuffer(i.UNIFORM_BUFFER,null)}function p(w,T,b,R){let A=w.value,P=T+"_"+b;if(R[P]===void 0)return typeof A=="number"||typeof A=="boolean"?R[P]=A:R[P]=A.clone(),!0;{let F=R[P];if(typeof A=="number"||typeof A=="boolean"){if(F!==A)return R[P]=A,!0}else if(F.equals(A)===!1)return F.copy(A),!0}return!1}function _(w){let T=w.uniforms,b=0,R=16;for(let P=0,F=T.length;P<F;P++){let M=Array.isArray(T[P])?T[P]:[T[P]];for(let v=0,I=M.length;v<I;v++){let z=M[v],H=Array.isArray(z.value)?z.value:[z.value];for(let X=0,Z=H.length;X<Z;X++){let W=H[X],et=y(W),k=b%R,rt=k%et.boundary,ct=k+rt;b+=rt,ct!==0&&R-ct<et.storage&&(b+=R-ct),z.__data=new Float32Array(et.storage/Float32Array.BYTES_PER_ELEMENT),z.__offset=b,b+=et.storage}}}let A=b%R;return A>0&&(b+=R-A),w.__size=b,w.__cache={},this}function y(w){let T={boundary:0,storage:0};return typeof w=="number"||typeof w=="boolean"?(T.boundary=4,T.storage=4):w.isVector2?(T.boundary=8,T.storage=8):w.isVector3||w.isColor?(T.boundary=16,T.storage=12):w.isVector4?(T.boundary=16,T.storage=16):w.isMatrix3?(T.boundary=48,T.storage=48):w.isMatrix4?(T.boundary=64,T.storage=64):w.isTexture?console.warn("THREE.WebGLRenderer: Texture samplers can not be part of an uniforms group."):console.warn("THREE.WebGLRenderer: Unsupported uniform value type.",w),T}function m(w){let T=w.target;T.removeEventListener("dispose",m);let b=a.indexOf(T.__bindingPointIndex);a.splice(b,1),i.deleteBuffer(s[T.id]),delete s[T.id],delete r[T.id]}function u(){for(let w in s)i.deleteBuffer(s[w]);a=[],s={},r={}}return{bind:c,update:l,dispose:u}}var R0=class{constructor(t={}){let{canvas:e=B1(),context:n=null,depth:s=!0,stencil:r=!1,alpha:a=!1,antialias:o=!1,premultipliedAlpha:c=!0,preserveDrawingBuffer:l=!1,powerPreference:h="default",failIfMajorPerformanceCaveat:d=!1,reversedDepthBuffer:f=!1}=t;this.isWebGLRenderer=!0;let p;if(n!==null){if(typeof WebGLRenderingContext<"u"&&n instanceof WebGLRenderingContext)throw new Error("THREE.WebGLRenderer: WebGL 1 is not supported since r163.");p=n.getContextAttributes().alpha}else p=a;let _=new Uint32Array(4),y=new Int32Array(4),m=null,u=null,w=[],T=[];this.domElement=e,this.debug={checkShaderErrors:!0,onShaderError:null},this.autoClear=!0,this.autoClearColor=!0,this.autoClearDepth=!0,this.autoClearStencil=!0,this.sortObjects=!0,this.clippingPlanes=[],this.localClippingEnabled=!1,this.toneMapping=En,this.toneMappingExposure=1,this.transmissionResolutionScale=1;let b=this,R=!1;this._outputColorSpace=Fe;let A=0,P=0,F=null,M=-1,v=null,I=new oe,z=new oe,H=null,X=new Ot(0),Z=0,W=e.width,et=e.height,k=1,rt=null,ct=null,St=new oe(0,0,W,et),zt=new oe(0,0,W,et),Kt=!1,ee=new zi,Wt=!1,q=!1,$=new se,dt=new U,Rt=new oe,Mt={background:null,fog:null,environment:null,overrideMaterial:null,isScene:!0},Vt=!1;function xe(){return F===null?k:1}let E=n;function ne(x,D){return e.getContext(x,D)}try{let x={alpha:!0,depth:s,stencil:r,antialias:o,premultipliedAlpha:c,preserveDrawingBuffer:l,powerPreference:h,failIfMajorPerformanceCaveat:d};if("setAttribute"in e&&e.setAttribute("data-engine",`three.js r${"180"}`),e.addEventListener("webglcontextlost",it,!1),e.addEventListener("webglcontextrestored",ut,!1),e.addEventListener("webglcontextcreationerror",K,!1),E===null){let D="webgl2";if(E=ne(D,x),E===null)throw ne(D)?new Error("Error creating WebGL context with your selected attributes."):new Error("Error creating WebGL context.")}}catch(x){throw console.error("THREE.WebGLRenderer: "+x.message),x}let Dt,At,mt,ie,gt,Nt,me,he,S,g,N,G,J,V,vt,nt,_t,xt,Q,lt,wt,yt,at,Ut;function C(){Dt=new Su(E),Dt.init(),yt=new Qd(E,Dt),At=new mu(E,Dt,t,yt),mt=new Kd(E,Dt),At.reversedDepthBuffer&&f&&mt.buffers.depth.setReversed(!0),ie=new Tu(E),gt=new Bd,Nt=new jd(E,Dt,mt,gt,At,yt,ie),me=new _u(b),he=new Mu(b),S=new Pc(E),at=new fu(E,S),g=new bu(E,S,ie,at),N=new Au(E,g,S,ie),Q=new wu(E,At,Nt),nt=new gu(gt),G=new Od(b,me,he,Dt,At,at,nt),J=new sf(b,gt),V=new kd,vt=new qd(Dt),xt=new du(b,me,he,mt,N,p,c),_t=new Jd(b,N,At),Ut=new rf(E,ie,At,mt),lt=new pu(E,Dt,ie),wt=new Eu(E,Dt,ie),ie.programs=G.programs,b.capabilities=At,b.extensions=Dt,b.properties=gt,b.renderLists=V,b.shadowMap=_t,b.state=mt,b.info=ie}C();let tt=new ao(b,E);this.xr=tt,this.getContext=function(){return E},this.getContextAttributes=function(){return E.getContextAttributes()},this.forceContextLoss=function(){let x=Dt.get("WEBGL_lose_context");x&&x.loseContext()},this.forceContextRestore=function(){let x=Dt.get("WEBGL_lose_context");x&&x.restoreContext()},this.getPixelRatio=function(){return k},this.setPixelRatio=function(x){x!==void 0&&(k=x,this.setSize(W,et,!1))},this.getSize=function(x){return x.set(W,et)},this.setSize=function(x,D,O=!0){if(tt.isPresenting){console.warn("THREE.WebGLRenderer: Can't change size while VR device is presenting.");return}W=x,et=D,e.width=Math.floor(x*k),e.height=Math.floor(D*k),O===!0&&(e.style.width=x+"px",e.style.height=D+"px"),this.setViewport(0,0,x,D)},this.getDrawingBufferSize=function(x){return x.set(W*k,et*k).floor()},this.setDrawingBufferSize=function(x,D,O){W=x,et=D,k=O,e.width=Math.floor(x*O),e.height=Math.floor(D*O),this.setViewport(0,0,x,D)},this.getCurrentViewport=function(x){return x.copy(I)},this.getViewport=function(x){return x.copy(St)},this.setViewport=function(x,D,O,B){x.isVector4?St.set(x.x,x.y,x.z,x.w):St.set(x,D,O,B),mt.viewport(I.copy(St).multiplyScalar(k).round())},this.getScissor=function(x){return x.copy(zt)},this.setScissor=function(x,D,O,B){x.isVector4?zt.set(x.x,x.y,x.z,x.w):zt.set(x,D,O,B),mt.scissor(z.copy(zt).multiplyScalar(k).round())},this.getScissorTest=function(){return Kt},this.setScissorTest=function(x){mt.setScissorTest(Kt=x)},this.setOpaqueSort=function(x){rt=x},this.setTransparentSort=function(x){ct=x},this.getClearColor=function(x){return x.copy(xt.getClearColor())},this.setClearColor=function(){xt.setClearColor(...arguments)},this.getClearAlpha=function(){return xt.getClearAlpha()},this.setClearAlpha=function(){xt.setClearAlpha(...arguments)},this.clear=function(x=!0,D=!0,O=!0){let B=0;if(x){let L=!1;if(F!==null){let j=F.texture.format;L=j===$r||j===Jr||j===Zr}if(L){let j=F.texture.type,ot=j===sn||j===Wn||j===Vi||j===Gi||j===qr||j===Yr,ft=xt.getClearColor(),ht=xt.getClearAlpha(),Tt=ft.r,Ct=ft.g,bt=ft.b;ot?(_[0]=Tt,_[1]=Ct,_[2]=bt,_[3]=ht,E.clearBufferuiv(E.COLOR,0,_)):(y[0]=Tt,y[1]=Ct,y[2]=bt,y[3]=ht,E.clearBufferiv(E.COLOR,0,y))}else B|=E.COLOR_BUFFER_BIT}D&&(B|=E.DEPTH_BUFFER_BIT),O&&(B|=E.STENCIL_BUFFER_BIT,this.state.buffers.stencil.setMask(4294967295)),E.clear(B)},this.clearColor=function(){this.clear(!0,!1,!1)},this.clearDepth=function(){this.clear(!1,!0,!1)},this.clearStencil=function(){this.clear(!1,!1,!0)},this.dispose=function(){e.removeEventListener("webglcontextlost",it,!1),e.removeEventListener("webglcontextrestored",ut,!1),e.removeEventListener("webglcontextcreationerror",K,!1),xt.dispose(),V.dispose(),vt.dispose(),gt.dispose(),me.dispose(),he.dispose(),N.dispose(),at.dispose(),Ut.dispose(),G.dispose(),tt.dispose(),tt.removeEventListener("sessionstart",rn),tt.removeEventListener("sessionend",Mo),Yn.stop()};function it(x){x.preventDefault(),console.log("THREE.WebGLRenderer: Context Lost."),R=!0}function ut(){console.log("THREE.WebGLRenderer: Context Restored."),R=!1;let x=ie.autoReset,D=_t.enabled,O=_t.autoUpdate,B=_t.needsUpdate,L=_t.type;C(),ie.autoReset=x,_t.enabled=D,_t.autoUpdate=O,_t.needsUpdate=B,_t.type=L}function K(x){console.error("THREE.WebGLRenderer: A WebGL context could not be created. Reason: ",x.statusMessage)}function Y(x){let D=x.target;D.removeEventListener("dispose",Y),pt(D)}function pt(x){Pt(x),gt.remove(x)}function Pt(x){let D=gt.get(x).programs;D!==void 0&&(D.forEach(function(O){G.releaseProgram(O)}),x.isShaderMaterial&&G.releaseShaderCache(x))}this.renderBufferDirect=function(x,D,O,B,L,j){D===null&&(D=Mt);let ot=L.isMesh&&L.matrixWorld.determinant()<0,ft=Pl(x,D,O,B,L);mt.setMaterial(B,ot);let ht=O.index,Tt=1;if(B.wireframe===!0){if(ht=g.getWireframeAttribute(O),ht===void 0)return;Tt=2}let Ct=O.drawRange,bt=O.attributes.position,kt=Ct.start*Tt,Zt=(Ct.start+Ct.count)*Tt;j!==null&&(kt=Math.max(kt,j.start*Tt),Zt=Math.min(Zt,(j.start+j.count)*Tt)),ht!==null?(kt=Math.max(kt,0),Zt=Math.min(Zt,ht.count)):bt!=null&&(kt=Math.max(kt,0),Zt=Math.min(Zt,bt.count));let le=Zt-kt;if(le<0||le===1/0)return;at.setup(L,B,ft,O,ht);let Qt,$t=lt;if(ht!==null&&(Qt=S.get(ht),$t=wt,$t.setIndex(Qt)),L.isMesh)B.wireframe===!0?(mt.setLineWidth(B.wireframeLinewidth*xe()),$t.setMode(E.LINES)):$t.setMode(E.TRIANGLES);else if(L.isLine){let Et=B.linewidth;Et===void 0&&(Et=1),mt.setLineWidth(Et*xe()),L.isLineSegments?$t.setMode(E.LINES):L.isLineLoop?$t.setMode(E.LINE_LOOP):$t.setMode(E.LINE_STRIP)}else L.isPoints?$t.setMode(E.POINTS):L.isSprite&&$t.setMode(E.TRIANGLES);if(L.isBatchedMesh)if(L._multiDrawInstances!==null)Ni("THREE.WebGLRenderer: renderMultiDrawInstances has been deprecated and will be removed in r184. Append to renderMultiDraw arguments and use indirection."),$t.renderMultiDrawInstances(L._multiDrawStarts,L._multiDrawCounts,L._multiDrawCount,L._multiDrawInstances);else if(Dt.get("WEBGL_multi_draw"))$t.renderMultiDraw(L._multiDrawStarts,L._multiDrawCounts,L._multiDrawCount);else{let Et=L._multiDrawStarts,re=L._multiDrawCounts,Gt=L._multiDrawCount,De=ht?S.get(ht).bytesPerElement:1,xi=gt.get(B).currentProgram.getUniforms();for(let Le=0;Le<Gt;Le++)xi.setValue(E,"_gl_DrawID",Le),$t.render(Et[Le]/De,re[Le])}else if(L.isInstancedMesh)$t.renderInstances(kt,le,L.count);else if(O.isInstancedBufferGeometry){let Et=O._maxInstanceCount!==void 0?O._maxInstanceCount:1/0,re=Math.min(O.instanceCount,Et);$t.renderInstances(kt,le,re)}else $t.render(kt,le)};function jt(x,D,O){x.transparent===!0&&x.side===hn&&x.forceSinglePass===!1?(x.side=we,x.needsUpdate=!0,Vs(x,D,O),x.side=Mn,x.needsUpdate=!0,Vs(x,D,O),x.side=hn):Vs(x,D,O)}this.compile=function(x,D,O=null){O===null&&(O=x),u=vt.get(O),u.init(D),T.push(u),O.traverseVisible(function(L){L.isLight&&L.layers.test(D.layers)&&(u.pushLight(L),L.castShadow&&u.pushShadow(L))}),x!==O&&x.traverseVisible(function(L){L.isLight&&L.layers.test(D.layers)&&(u.pushLight(L),L.castShadow&&u.pushShadow(L))}),u.setupLights();let B=new Set;return x.traverse(function(L){if(!(L.isMesh||L.isPoints||L.isLine||L.isSprite))return;let j=L.material;if(j)if(Array.isArray(j))for(let ot=0;ot<j.length;ot++){let ft=j[ot];jt(ft,O,L),B.add(ft)}else jt(j,O,L),B.add(j)}),u=T.pop(),B},this.compileAsync=function(x,D,O=null){let B=this.compile(x,D,O);return new Promise(L=>{function j(){if(B.forEach(function(ot){gt.get(ot).currentProgram.isReady()&&B.delete(ot)}),B.size===0){L(x);return}setTimeout(j,10)}Dt.get("KHR_parallel_shader_compile")!==null?j():setTimeout(j,10)})};let Xt=null;function pn(x){Xt&&Xt(x)}function rn(){Yn.stop()}function Mo(){Yn.start()}let Yn=new dl;Yn.setAnimationLoop(pn),typeof self<"u"&&Yn.setContext(self),this.setAnimationLoop=function(x){Xt=x,tt.setAnimationLoop(x),x===null?Yn.stop():Yn.start()},tt.addEventListener("sessionstart",rn),tt.addEventListener("sessionend",Mo),this.render=function(x,D){if(D!==void 0&&D.isCamera!==!0){console.error("THREE.WebGLRenderer.render: camera is not an instance of THREE.Camera.");return}if(R===!0)return;if(x.matrixWorldAutoUpdate===!0&&x.updateMatrixWorld(),D.parent===null&&D.matrixWorldAutoUpdate===!0&&D.updateMatrixWorld(),tt.enabled===!0&&tt.isPresenting===!0&&(tt.cameraAutoUpdate===!0&&tt.updateCamera(D),D=tt.getCamera()),x.isScene===!0&&x.onBeforeRender(b,x,D,F),u=vt.get(x,T.length),u.init(D),T.push(u),$.multiplyMatrices(D.projectionMatrix,D.matrixWorldInverse),ee.setFromProjectionMatrix($,Qe,D.reversedDepth),q=this.localClippingEnabled,Wt=nt.init(this.clippingPlanes,q),m=V.get(x,w.length),m.init(),w.push(m),tt.enabled===!0&&tt.isPresenting===!0){let j=b.xr.getDepthSensingMesh();j!==null&&W0(j,D,-1/0,b.sortObjects)}W0(x,D,0,b.sortObjects),m.finish(),b.sortObjects===!0&&m.sort(rt,ct),Vt=tt.enabled===!1||tt.isPresenting===!1||tt.hasDepthSensing()===!1,Vt&&xt.addToRenderList(m,x),this.info.render.frame++,Wt===!0&&nt.beginShadows();let O=u.state.shadowsArray;_t.render(O,x,D),Wt===!0&&nt.endShadows(),this.info.autoReset===!0&&this.info.reset();let B=m.opaque,L=m.transmissive;if(u.setupLights(),D.isArrayCamera){let j=D.cameras;if(L.length>0)for(let ot=0,ft=j.length;ot<ft;ot++){let ht=j[ot];bo(B,L,x,ht)}Vt&&xt.render(x);for(let ot=0,ft=j.length;ot<ft;ot++){let ht=j[ot];So(m,x,ht,ht.viewport)}}else L.length>0&&bo(B,L,x,D),Vt&&xt.render(x),So(m,x,D);F!==null&&P===0&&(Nt.updateMultisampleRenderTarget(F),Nt.updateRenderTargetMipmap(F)),x.isScene===!0&&x.onAfterRender(b,x,D),at.resetDefaultState(),M=-1,v=null,T.pop(),T.length>0?(u=T[T.length-1],Wt===!0&&nt.setGlobalState(b.clippingPlanes,u.state.camera)):u=null,w.pop(),w.length>0?m=w[w.length-1]:m=null};function W0(x,D,O,B){if(x.visible===!1)return;if(x.layers.test(D.layers)){if(x.isGroup)O=x.renderOrder;else if(x.isLOD)x.autoUpdate===!0&&x.update(D);else if(x.isLight)u.pushLight(x),x.castShadow&&u.pushShadow(x);else if(x.isSprite){if(!x.frustumCulled||ee.intersectsSprite(x)){B&&Rt.setFromMatrixPosition(x.matrixWorld).applyMatrix4($);let ot=N.update(x),ft=x.material;ft.visible&&m.push(x,ot,ft,O,Rt.z,null)}}else if((x.isMesh||x.isLine||x.isPoints)&&(!x.frustumCulled||ee.intersectsObject(x))){let ot=N.update(x),ft=x.material;if(B&&(x.boundingSphere!==void 0?(x.boundingSphere===null&&x.computeBoundingSphere(),Rt.copy(x.boundingSphere.center)):(ot.boundingSphere===null&&ot.computeBoundingSphere(),Rt.copy(ot.boundingSphere.center)),Rt.applyMatrix4(x.matrixWorld).applyMatrix4($)),Array.isArray(ft)){let ht=ot.groups;for(let Tt=0,Ct=ht.length;Tt<Ct;Tt++){let bt=ht[Tt],kt=ft[bt.materialIndex];kt&&kt.visible&&m.push(x,ot,kt,O,Rt.z,bt)}}else ft.visible&&m.push(x,ot,ft,O,Rt.z,null)}}let j=x.children;for(let ot=0,ft=j.length;ot<ft;ot++)W0(j[ot],D,O,B)}function So(x,D,O,B){let L=x.opaque,j=x.transmissive,ot=x.transparent;u.setupLightsView(O),Wt===!0&&nt.setGlobalState(b.clippingPlanes,O),B&&mt.viewport(I.copy(B)),L.length>0&&ks(L,D,O),j.length>0&&ks(j,D,O),ot.length>0&&ks(ot,D,O),mt.buffers.depth.setTest(!0),mt.buffers.depth.setMask(!0),mt.buffers.color.setMask(!0),mt.setPolygonOffset(!1)}function bo(x,D,O,B){if((O.isScene===!0?O.overrideMaterial:null)!==null)return;u.state.transmissionRenderTarget[B.id]===void 0&&(u.state.transmissionRenderTarget[B.id]=new on(1,1,{generateMipmaps:!0,type:Dt.has("EXT_color_buffer_half_float")||Dt.has("EXT_color_buffer_float")?Hi:sn,minFilter:Gn,samples:4,stencilBuffer:r,resolveDepthBuffer:!1,resolveStencilBuffer:!1,colorSpace:Ht.workingColorSpace}));let j=u.state.transmissionRenderTarget[B.id],ot=B.viewport||I;j.setSize(ot.z*b.transmissionResolutionScale,ot.w*b.transmissionResolutionScale);let ft=b.getRenderTarget(),ht=b.getActiveCubeFace(),Tt=b.getActiveMipmapLevel();b.setRenderTarget(j),b.getClearColor(X),Z=b.getClearAlpha(),Z<1&&b.setClearColor(16777215,.5),b.clear(),Vt&&xt.render(O);let Ct=b.toneMapping;b.toneMapping=En;let bt=B.viewport;if(B.viewport!==void 0&&(B.viewport=void 0),u.setupLightsView(B),Wt===!0&&nt.setGlobalState(b.clippingPlanes,B),ks(x,O,B),Nt.updateMultisampleRenderTarget(j),Nt.updateRenderTargetMipmap(j),Dt.has("WEBGL_multisampled_render_to_texture")===!1){let kt=!1;for(let Zt=0,le=D.length;Zt<le;Zt++){let Qt=D[Zt],$t=Qt.object,Et=Qt.geometry,re=Qt.material,Gt=Qt.group;if(re.side===hn&&$t.layers.test(B.layers)){let De=re.side;re.side=we,re.needsUpdate=!0,Eo($t,O,B,Et,re,Gt),re.side=De,re.needsUpdate=!0,kt=!0}}kt===!0&&(Nt.updateMultisampleRenderTarget(j),Nt.updateRenderTargetMipmap(j))}b.setRenderTarget(ft,ht,Tt),b.setClearColor(X,Z),bt!==void 0&&(B.viewport=bt),b.toneMapping=Ct}function ks(x,D,O){let B=D.isScene===!0?D.overrideMaterial:null;for(let L=0,j=x.length;L<j;L++){let ot=x[L],ft=ot.object,ht=ot.geometry,Tt=ot.group,Ct=ot.material;Ct.allowOverride===!0&&B!==null&&(Ct=B),ft.layers.test(O.layers)&&Eo(ft,D,O,ht,Ct,Tt)}}function Eo(x,D,O,B,L,j){x.onBeforeRender(b,D,O,B,L,j),x.modelViewMatrix.multiplyMatrices(O.matrixWorldInverse,x.matrixWorld),x.normalMatrix.getNormalMatrix(x.modelViewMatrix),L.onBeforeRender(b,D,O,B,x,j),L.transparent===!0&&L.side===hn&&L.forceSinglePass===!1?(L.side=we,L.needsUpdate=!0,b.renderBufferDirect(O,D,B,L,x,j),L.side=Mn,L.needsUpdate=!0,b.renderBufferDirect(O,D,B,L,x,j),L.side=hn):b.renderBufferDirect(O,D,B,L,x,j),x.onAfterRender(b,D,O,B,L,j)}function Vs(x,D,O){D.isScene!==!0&&(D=Mt);let B=gt.get(x),L=u.state.lights,j=u.state.shadowsArray,ot=L.state.version,ft=G.getParameters(x,L.state,j,D,O),ht=G.getProgramCacheKey(ft),Tt=B.programs;B.environment=x.isMeshStandardMaterial?D.environment:null,B.fog=D.fog,B.envMap=(x.isMeshStandardMaterial?he:me).get(x.envMap||B.environment),B.envMapRotation=B.environment!==null&&x.envMap===null?D.environmentRotation:x.envMapRotation,Tt===void 0&&(x.addEventListener("dispose",Y),Tt=new Map,B.programs=Tt);let Ct=Tt.get(ht);if(Ct!==void 0){if(B.currentProgram===Ct&&B.lightsStateVersion===ot)return wo(x,ft),Ct}else ft.uniforms=G.getUniforms(x),x.onBeforeCompile(ft,b),Ct=G.acquireProgram(ft,ht),Tt.set(ht,Ct),B.uniforms=ft.uniforms;let bt=B.uniforms;return(!x.isShaderMaterial&&!x.isRawShaderMaterial||x.clipping===!0)&&(bt.clippingPlanes=nt.uniform),wo(x,ft),B.needsLights=Ll(x),B.lightsStateVersion=ot,B.needsLights&&(bt.ambientLightColor.value=L.state.ambient,bt.lightProbe.value=L.state.probe,bt.directionalLights.value=L.state.directional,bt.directionalLightShadows.value=L.state.directionalShadow,bt.spotLights.value=L.state.spot,bt.spotLightShadows.value=L.state.spotShadow,bt.rectAreaLights.value=L.state.rectArea,bt.ltc_1.value=L.state.rectAreaLTC1,bt.ltc_2.value=L.state.rectAreaLTC2,bt.pointLights.value=L.state.point,bt.pointLightShadows.value=L.state.pointShadow,bt.hemisphereLights.value=L.state.hemi,bt.directionalShadowMap.value=L.state.directionalShadowMap,bt.directionalShadowMatrix.value=L.state.directionalShadowMatrix,bt.spotShadowMap.value=L.state.spotShadowMap,bt.spotLightMatrix.value=L.state.spotLightMatrix,bt.spotLightMap.value=L.state.spotLightMap,bt.pointShadowMap.value=L.state.pointShadowMap,bt.pointShadowMatrix.value=L.state.pointShadowMatrix),B.currentProgram=Ct,B.uniformsList=null,Ct}function To(x){if(x.uniformsList===null){let D=x.currentProgram.getUniforms();x.uniformsList=Ji.seqWithValue(D.seq,x.uniforms)}return x.uniformsList}function wo(x,D){let O=gt.get(x);O.outputColorSpace=D.outputColorSpace,O.batching=D.batching,O.batchingColor=D.batchingColor,O.instancing=D.instancing,O.instancingColor=D.instancingColor,O.instancingMorph=D.instancingMorph,O.skinning=D.skinning,O.morphTargets=D.morphTargets,O.morphNormals=D.morphNormals,O.morphColors=D.morphColors,O.morphTargetsCount=D.morphTargetsCount,O.numClippingPlanes=D.numClippingPlanes,O.numIntersection=D.numClipIntersection,O.vertexAlphas=D.vertexAlphas,O.vertexTangents=D.vertexTangents,O.toneMapping=D.toneMapping}function Pl(x,D,O,B,L){D.isScene!==!0&&(D=Mt),Nt.resetTextureUnits();let j=D.fog,ot=B.isMeshStandardMaterial?D.environment:null,ft=F===null?b.outputColorSpace:F.isXRRenderTarget===!0?F.texture.colorSpace:ni,ht=(B.isMeshStandardMaterial?he:me).get(B.envMap||ot),Tt=B.vertexColors===!0&&!!O.attributes.color&&O.attributes.color.itemSize===4,Ct=!!O.attributes.tangent&&(!!B.normalMap||B.anisotropy>0),bt=!!O.morphAttributes.position,kt=!!O.morphAttributes.normal,Zt=!!O.morphAttributes.color,le=En;B.toneMapped&&(F===null||F.isXRRenderTarget===!0)&&(le=b.toneMapping);let Qt=O.morphAttributes.position||O.morphAttributes.normal||O.morphAttributes.color,$t=Qt!==void 0?Qt.length:0,Et=gt.get(B),re=u.state.lights;if(Wt===!0&&(q===!0||x!==v)){let be=x===v&&B.id===M;nt.setState(B,x,be)}let Gt=!1;B.version===Et.__version?(Et.needsLights&&Et.lightsStateVersion!==re.state.version||Et.outputColorSpace!==ft||L.isBatchedMesh&&Et.batching===!1||!L.isBatchedMesh&&Et.batching===!0||L.isBatchedMesh&&Et.batchingColor===!0&&L.colorTexture===null||L.isBatchedMesh&&Et.batchingColor===!1&&L.colorTexture!==null||L.isInstancedMesh&&Et.instancing===!1||!L.isInstancedMesh&&Et.instancing===!0||L.isSkinnedMesh&&Et.skinning===!1||!L.isSkinnedMesh&&Et.skinning===!0||L.isInstancedMesh&&Et.instancingColor===!0&&L.instanceColor===null||L.isInstancedMesh&&Et.instancingColor===!1&&L.instanceColor!==null||L.isInstancedMesh&&Et.instancingMorph===!0&&L.morphTexture===null||L.isInstancedMesh&&Et.instancingMorph===!1&&L.morphTexture!==null||Et.envMap!==ht||B.fog===!0&&Et.fog!==j||Et.numClippingPlanes!==void 0&&(Et.numClippingPlanes!==nt.numPlanes||Et.numIntersection!==nt.numIntersection)||Et.vertexAlphas!==Tt||Et.vertexTangents!==Ct||Et.morphTargets!==bt||Et.morphNormals!==kt||Et.morphColors!==Zt||Et.toneMapping!==le||Et.morphTargetsCount!==$t)&&(Gt=!0):(Gt=!0,Et.__version=B.version);let De=Et.currentProgram;Gt===!0&&(De=Vs(B,D,L));let xi=!1,Le=!1,ts=!1,ae=De.getUniforms(),Ve=Et.uniforms;if(mt.useProgram(De.program)&&(xi=!0,Le=!0,ts=!0),B.id!==M&&(M=B.id,Le=!0),xi||v!==x){mt.buffers.depth.getReversed()&&x.reversedDepth!==!0&&(x._reversedDepth=!0,x.updateProjectionMatrix()),ae.setValue(E,"projectionMatrix",x.projectionMatrix),ae.setValue(E,"viewMatrix",x.matrixWorldInverse);let Ce=ae.map.cameraPosition;Ce!==void 0&&Ce.setValue(E,dt.setFromMatrixPosition(x.matrixWorld)),At.logarithmicDepthBuffer&&ae.setValue(E,"logDepthBufFC",2/(Math.log(x.far+1)/Math.LN2)),(B.isMeshPhongMaterial||B.isMeshToonMaterial||B.isMeshLambertMaterial||B.isMeshBasicMaterial||B.isMeshStandardMaterial||B.isShaderMaterial)&&ae.setValue(E,"isOrthographic",x.isOrthographicCamera===!0),v!==x&&(v=x,Le=!0,ts=!0)}if(L.isSkinnedMesh){ae.setOptional(E,L,"bindMatrix"),ae.setOptional(E,L,"bindMatrixInverse");let be=L.skeleton;be&&(be.boneTexture===null&&be.computeBoneTexture(),ae.setValue(E,"boneTexture",be.boneTexture,Nt))}L.isBatchedMesh&&(ae.setOptional(E,L,"batchingTexture"),ae.setValue(E,"batchingTexture",L._matricesTexture,Nt),ae.setOptional(E,L,"batchingIdTexture"),ae.setValue(E,"batchingIdTexture",L._indirectTexture,Nt),ae.setOptional(E,L,"batchingColorTexture"),L._colorsTexture!==null&&ae.setValue(E,"batchingColorTexture",L._colorsTexture,Nt));let He=O.morphAttributes;if((He.position!==void 0||He.normal!==void 0||He.color!==void 0)&&Q.update(L,O,De),(Le||Et.receiveShadow!==L.receiveShadow)&&(Et.receiveShadow=L.receiveShadow,ae.setValue(E,"receiveShadow",L.receiveShadow)),B.isMeshGouraudMaterial&&B.envMap!==null&&(Ve.envMap.value=ht,Ve.flipEnvMap.value=ht.isCubeTexture&&ht.isRenderTargetTexture===!1?-1:1),B.isMeshStandardMaterial&&B.envMap===null&&D.environment!==null&&(Ve.envMapIntensity.value=D.environmentIntensity),Le&&(ae.setValue(E,"toneMappingExposure",b.toneMappingExposure),Et.needsLights&&Dl(Ve,ts),j&&B.fog===!0&&J.refreshFogUniforms(Ve,j),J.refreshMaterialUniforms(Ve,B,k,et,u.state.transmissionRenderTarget[x.id]),Ji.upload(E,To(Et),Ve,Nt)),B.isShaderMaterial&&B.uniformsNeedUpdate===!0&&(Ji.upload(E,To(Et),Ve,Nt),B.uniformsNeedUpdate=!1),B.isSpriteMaterial&&ae.setValue(E,"center",L.center),ae.setValue(E,"modelViewMatrix",L.modelViewMatrix),ae.setValue(E,"normalMatrix",L.normalMatrix),ae.setValue(E,"modelMatrix",L.matrixWorld),B.isShaderMaterial||B.isRawShaderMaterial){let be=B.uniformsGroups;for(let Ce=0,X0=be.length;Ce<X0;Ce++){let Zn=be[Ce];Ut.update(Zn,De),Ut.bind(Zn,De)}}return De}function Dl(x,D){x.ambientLightColor.needsUpdate=D,x.lightProbe.needsUpdate=D,x.directionalLights.needsUpdate=D,x.directionalLightShadows.needsUpdate=D,x.pointLights.needsUpdate=D,x.pointLightShadows.needsUpdate=D,x.spotLights.needsUpdate=D,x.spotLightShadows.needsUpdate=D,x.rectAreaLights.needsUpdate=D,x.hemisphereLights.needsUpdate=D}function Ll(x){return x.isMeshLambertMaterial||x.isMeshToonMaterial||x.isMeshPhongMaterial||x.isMeshStandardMaterial||x.isShadowMaterial||x.isShaderMaterial&&x.lights===!0}this.getActiveCubeFace=function(){return A},this.getActiveMipmapLevel=function(){return P},this.getRenderTarget=function(){return F},this.setRenderTargetTextures=function(x,D,O){let B=gt.get(x);B.__autoAllocateDepthBuffer=x.resolveDepthBuffer===!1,B.__autoAllocateDepthBuffer===!1&&(B.__useRenderToTexture=!1),gt.get(x.texture).__webglTexture=D,gt.get(x.depthTexture).__webglTexture=B.__autoAllocateDepthBuffer?void 0:O,B.__hasExternalTextures=!0},this.setRenderTargetFramebuffer=function(x,D){let O=gt.get(x);O.__webglFramebuffer=D,O.__useDefaultFramebuffer=D===void 0};let Ul=E.createFramebuffer();this.setRenderTarget=function(x,D=0,O=0){F=x,A=D,P=O;let B=!0,L=null,j=!1,ot=!1;if(x){let ht=gt.get(x);if(ht.__useDefaultFramebuffer!==void 0)mt.bindFramebuffer(E.FRAMEBUFFER,null),B=!1;else if(ht.__webglFramebuffer===void 0)Nt.setupRenderTarget(x);else if(ht.__hasExternalTextures)Nt.rebindTextures(x,gt.get(x.texture).__webglTexture,gt.get(x.depthTexture).__webglTexture);else if(x.depthBuffer){let bt=x.depthTexture;if(ht.__boundDepthTexture!==bt){if(bt!==null&&gt.has(bt)&&(x.width!==bt.image.width||x.height!==bt.image.height))throw new Error("WebGLRenderTarget: Attached DepthTexture is initialized to the incorrect size.");Nt.setupDepthRenderbuffer(x)}}let Tt=x.texture;(Tt.isData3DTexture||Tt.isDataArrayTexture||Tt.isCompressedArrayTexture)&&(ot=!0);let Ct=gt.get(x).__webglFramebuffer;x.isWebGLCubeRenderTarget?(Array.isArray(Ct[D])?L=Ct[D][O]:L=Ct[D],j=!0):x.samples>0&&Nt.useMultisampledRTT(x)===!1?L=gt.get(x).__webglMultisampledFramebuffer:Array.isArray(Ct)?L=Ct[O]:L=Ct,I.copy(x.viewport),z.copy(x.scissor),H=x.scissorTest}else I.copy(St).multiplyScalar(k).floor(),z.copy(zt).multiplyScalar(k).floor(),H=Kt;if(O!==0&&(L=Ul),mt.bindFramebuffer(E.FRAMEBUFFER,L)&&B&&mt.drawBuffers(x,L),mt.viewport(I),mt.scissor(z),mt.setScissorTest(H),j){let ht=gt.get(x.texture);E.framebufferTexture2D(E.FRAMEBUFFER,E.COLOR_ATTACHMENT0,E.TEXTURE_CUBE_MAP_POSITIVE_X+D,ht.__webglTexture,O)}else if(ot){let ht=D;for(let Tt=0;Tt<x.textures.length;Tt++){let Ct=gt.get(x.textures[Tt]);E.framebufferTextureLayer(E.FRAMEBUFFER,E.COLOR_ATTACHMENT0+Tt,Ct.__webglTexture,O,ht)}}else if(x!==null&&O!==0){let ht=gt.get(x.texture);E.framebufferTexture2D(E.FRAMEBUFFER,E.COLOR_ATTACHMENT0,E.TEXTURE_2D,ht.__webglTexture,O)}M=-1},this.readRenderTargetPixels=function(x,D,O,B,L,j,ot,ft=0){if(!(x&&x.isWebGLRenderTarget)){console.error("THREE.WebGLRenderer.readRenderTargetPixels: renderTarget is not THREE.WebGLRenderTarget.");return}let ht=gt.get(x).__webglFramebuffer;if(x.isWebGLCubeRenderTarget&&ot!==void 0&&(ht=ht[ot]),ht){mt.bindFramebuffer(E.FRAMEBUFFER,ht);try{let Tt=x.textures[ft],Ct=Tt.format,bt=Tt.type;if(!At.textureFormatReadable(Ct)){console.error("THREE.WebGLRenderer.readRenderTargetPixels: renderTarget is not in RGBA or implementation defined format.");return}if(!At.textureTypeReadable(bt)){console.error("THREE.WebGLRenderer.readRenderTargetPixels: renderTarget is not in UnsignedByteType or implementation defined type.");return}D>=0&&D<=x.width-B&&O>=0&&O<=x.height-L&&(x.textures.length>1&&E.readBuffer(E.COLOR_ATTACHMENT0+ft),E.readPixels(D,O,B,L,yt.convert(Ct),yt.convert(bt),j))}finally{let Tt=F!==null?gt.get(F).__webglFramebuffer:null;mt.bindFramebuffer(E.FRAMEBUFFER,Tt)}}},this.readRenderTargetPixelsAsync=async function(x,D,O,B,L,j,ot,ft=0){if(!(x&&x.isWebGLRenderTarget))throw new Error("THREE.WebGLRenderer.readRenderTargetPixels: renderTarget is not THREE.WebGLRenderTarget.");let ht=gt.get(x).__webglFramebuffer;if(x.isWebGLCubeRenderTarget&&ot!==void 0&&(ht=ht[ot]),ht)if(D>=0&&D<=x.width-B&&O>=0&&O<=x.height-L){mt.bindFramebuffer(E.FRAMEBUFFER,ht);let Tt=x.textures[ft],Ct=Tt.format,bt=Tt.type;if(!At.textureFormatReadable(Ct))throw new Error("THREE.WebGLRenderer.readRenderTargetPixelsAsync: renderTarget is not in RGBA or implementation defined format.");if(!At.textureTypeReadable(bt))throw new Error("THREE.WebGLRenderer.readRenderTargetPixelsAsync: renderTarget is not in UnsignedByteType or implementation defined type.");let kt=E.createBuffer();E.bindBuffer(E.PIXEL_PACK_BUFFER,kt),E.bufferData(E.PIXEL_PACK_BUFFER,j.byteLength,E.STREAM_READ),x.textures.length>1&&E.readBuffer(E.COLOR_ATTACHMENT0+ft),E.readPixels(D,O,B,L,yt.convert(Ct),yt.convert(bt),0);let Zt=F!==null?gt.get(F).__webglFramebuffer:null;mt.bindFramebuffer(E.FRAMEBUFFER,Zt);let le=E.fenceSync(E.SYNC_GPU_COMMANDS_COMPLETE,0);return E.flush(),await z1(E,le,4),E.bindBuffer(E.PIXEL_PACK_BUFFER,kt),E.getBufferSubData(E.PIXEL_PACK_BUFFER,0,j),E.deleteBuffer(kt),E.deleteSync(le),j}else throw new Error("THREE.WebGLRenderer.readRenderTargetPixelsAsync: requested read bounds are out of range.")},this.copyFramebufferToTexture=function(x,D=null,O=0){let B=Math.pow(2,-O),L=Math.floor(x.image.width*B),j=Math.floor(x.image.height*B),ot=D!==null?D.x:0,ft=D!==null?D.y:0;Nt.setTexture2D(x,0),E.copyTexSubImage2D(E.TEXTURE_2D,O,0,0,ot,ft,L,j),mt.unbindTexture()};let Nl=E.createFramebuffer(),Fl=E.createFramebuffer();this.copyTextureToTexture=function(x,D,O=null,B=null,L=0,j=null){j===null&&(L!==0?(Ni("WebGLRenderer: copyTextureToTexture function signature has changed to support src and dst mipmap levels."),j=L,L=0):j=0);let ot,ft,ht,Tt,Ct,bt,kt,Zt,le,Qt=x.isCompressedTexture?x.mipmaps[j]:x.image;if(O!==null)ot=O.max.x-O.min.x,ft=O.max.y-O.min.y,ht=O.isBox3?O.max.z-O.min.z:1,Tt=O.min.x,Ct=O.min.y,bt=O.isBox3?O.min.z:0;else{let He=Math.pow(2,-L);ot=Math.floor(Qt.width*He),ft=Math.floor(Qt.height*He),x.isDataArrayTexture?ht=Qt.depth:x.isData3DTexture?ht=Math.floor(Qt.depth*He):ht=1,Tt=0,Ct=0,bt=0}B!==null?(kt=B.x,Zt=B.y,le=B.z):(kt=0,Zt=0,le=0);let $t=yt.convert(D.format),Et=yt.convert(D.type),re;D.isData3DTexture?(Nt.setTexture3D(D,0),re=E.TEXTURE_3D):D.isDataArrayTexture||D.isCompressedArrayTexture?(Nt.setTexture2DArray(D,0),re=E.TEXTURE_2D_ARRAY):(Nt.setTexture2D(D,0),re=E.TEXTURE_2D),E.pixelStorei(E.UNPACK_FLIP_Y_WEBGL,D.flipY),E.pixelStorei(E.UNPACK_PREMULTIPLY_ALPHA_WEBGL,D.premultiplyAlpha),E.pixelStorei(E.UNPACK_ALIGNMENT,D.unpackAlignment);let Gt=E.getParameter(E.UNPACK_ROW_LENGTH),De=E.getParameter(E.UNPACK_IMAGE_HEIGHT),xi=E.getParameter(E.UNPACK_SKIP_PIXELS),Le=E.getParameter(E.UNPACK_SKIP_ROWS),ts=E.getParameter(E.UNPACK_SKIP_IMAGES);E.pixelStorei(E.UNPACK_ROW_LENGTH,Qt.width),E.pixelStorei(E.UNPACK_IMAGE_HEIGHT,Qt.height),E.pixelStorei(E.UNPACK_SKIP_PIXELS,Tt),E.pixelStorei(E.UNPACK_SKIP_ROWS,Ct),E.pixelStorei(E.UNPACK_SKIP_IMAGES,bt);let ae=x.isDataArrayTexture||x.isData3DTexture,Ve=D.isDataArrayTexture||D.isData3DTexture;if(x.isDepthTexture){let He=gt.get(x),be=gt.get(D),Ce=gt.get(He.__renderTarget),X0=gt.get(be.__renderTarget);mt.bindFramebuffer(E.READ_FRAMEBUFFER,Ce.__webglFramebuffer),mt.bindFramebuffer(E.DRAW_FRAMEBUFFER,X0.__webglFramebuffer);for(let Zn=0;Zn<ht;Zn++)ae&&(E.framebufferTextureLayer(E.READ_FRAMEBUFFER,E.COLOR_ATTACHMENT0,gt.get(x).__webglTexture,L,bt+Zn),E.framebufferTextureLayer(E.DRAW_FRAMEBUFFER,E.COLOR_ATTACHMENT0,gt.get(D).__webglTexture,j,le+Zn)),E.blitFramebuffer(Tt,Ct,ot,ft,kt,Zt,ot,ft,E.DEPTH_BUFFER_BIT,E.NEAREST);mt.bindFramebuffer(E.READ_FRAMEBUFFER,null),mt.bindFramebuffer(E.DRAW_FRAMEBUFFER,null)}else if(L!==0||x.isRenderTargetTexture||gt.has(x)){let He=gt.get(x),be=gt.get(D);mt.bindFramebuffer(E.READ_FRAMEBUFFER,Nl),mt.bindFramebuffer(E.DRAW_FRAMEBUFFER,Fl);for(let Ce=0;Ce<ht;Ce++)ae?E.framebufferTextureLayer(E.READ_FRAMEBUFFER,E.COLOR_ATTACHMENT0,He.__webglTexture,L,bt+Ce):E.framebufferTexture2D(E.READ_FRAMEBUFFER,E.COLOR_ATTACHMENT0,E.TEXTURE_2D,He.__webglTexture,L),Ve?E.framebufferTextureLayer(E.DRAW_FRAMEBUFFER,E.COLOR_ATTACHMENT0,be.__webglTexture,j,le+Ce):E.framebufferTexture2D(E.DRAW_FRAMEBUFFER,E.COLOR_ATTACHMENT0,E.TEXTURE_2D,be.__webglTexture,j),L!==0?E.blitFramebuffer(Tt,Ct,ot,ft,kt,Zt,ot,ft,E.COLOR_BUFFER_BIT,E.NEAREST):Ve?E.copyTexSubImage3D(re,j,kt,Zt,le+Ce,Tt,Ct,ot,ft):E.copyTexSubImage2D(re,j,kt,Zt,Tt,Ct,ot,ft);mt.bindFramebuffer(E.READ_FRAMEBUFFER,null),mt.bindFramebuffer(E.DRAW_FRAMEBUFFER,null)}else Ve?x.isDataTexture||x.isData3DTexture?E.texSubImage3D(re,j,kt,Zt,le,ot,ft,ht,$t,Et,Qt.data):D.isCompressedArrayTexture?E.compressedTexSubImage3D(re,j,kt,Zt,le,ot,ft,ht,$t,Qt.data):E.texSubImage3D(re,j,kt,Zt,le,ot,ft,ht,$t,Et,Qt):x.isDataTexture?E.texSubImage2D(E.TEXTURE_2D,j,kt,Zt,ot,ft,$t,Et,Qt.data):x.isCompressedTexture?E.compressedTexSubImage2D(E.TEXTURE_2D,j,kt,Zt,Qt.width,Qt.height,$t,Qt.data):E.texSubImage2D(E.TEXTURE_2D,j,kt,Zt,ot,ft,$t,Et,Qt);E.pixelStorei(E.UNPACK_ROW_LENGTH,Gt),E.pixelStorei(E.UNPACK_IMAGE_HEIGHT,De),E.pixelStorei(E.UNPACK_SKIP_PIXELS,xi),E.pixelStorei(E.UNPACK_SKIP_ROWS,Le),E.pixelStorei(E.UNPACK_SKIP_IMAGES,ts),j===0&&D.generateMipmaps&&E.generateMipmap(re),mt.unbindTexture()},this.initRenderTarget=function(x){gt.get(x).__webglFramebuffer===void 0&&Nt.setupRenderTarget(x)},this.initTexture=function(x){x.isCubeTexture?Nt.setTextureCube(x,0):x.isData3DTexture?Nt.setTexture3D(x,0):x.isDataArrayTexture||x.isCompressedArrayTexture?Nt.setTexture2DArray(x,0):Nt.setTexture2D(x,0),mt.unbindTexture()},this.resetState=function(){A=0,P=0,F=null,mt.reset(),at.reset()},typeof __THREE_DEVTOOLS__<"u"&&__THREE_DEVTOOLS__.dispatchEvent(new CustomEvent("observe",{detail:this}))}get coordinateSystem(){return Qe}get outputColorSpace(){return this._outputColorSpace}set outputColorSpace(t){this._outputColorSpace=t;let e=this.getContext();e.drawingBufferColorSpace=Ht._getDrawingBufferColorSpace(t),e.unpackColorSpace=Ht._getUnpackColorSpace()}};var _l={type:"change"},co={type:"start"},yl={type:"end"},P0=new si,xl=new We,of=Math.cos(70*qi.DEG2RAD),pe=new U,Pe=2*Math.PI,Jt={NONE:-1,ROTATE:0,DOLLY:1,PAN:2,TOUCH_ROTATE:3,TOUCH_PAN:4,TOUCH_DOLLY_PAN:5,TOUCH_DOLLY_ROTATE:6},lo=1e-6,D0=class extends Is{constructor(t,e=null){super(t,e),this.state=Jt.NONE,this.target=new U,this.cursor=new U,this.minDistance=0,this.maxDistance=1/0,this.minZoom=0,this.maxZoom=1/0,this.minTargetRadius=0,this.maxTargetRadius=1/0,this.minPolarAngle=0,this.maxPolarAngle=Math.PI,this.minAzimuthAngle=-1/0,this.maxAzimuthAngle=1/0,this.enableDamping=!1,this.dampingFactor=.05,this.enableZoom=!0,this.zoomSpeed=1,this.enableRotate=!0,this.rotateSpeed=1,this.keyRotateSpeed=1,this.enablePan=!0,this.panSpeed=1,this.screenSpacePanning=!0,this.keyPanSpeed=7,this.zoomToCursor=!1,this.autoRotate=!1,this.autoRotateSpeed=2,this.keys={LEFT:"ArrowLeft",UP:"ArrowUp",RIGHT:"ArrowRight",BOTTOM:"ArrowDown"},this.mouseButtons={LEFT:Vn.ROTATE,MIDDLE:Vn.DOLLY,RIGHT:Vn.PAN},this.touches={ONE:Hn.ROTATE,TWO:Hn.DOLLY_PAN},this.target0=this.target.clone(),this.position0=this.object.position.clone(),this.zoom0=this.object.zoom,this._domElementKeyEvents=null,this._lastPosition=new U,this._lastQuaternion=new Ye,this._lastTargetPosition=new U,this._quat=new Ye().setFromUnitVectors(t.up,new U(0,1,0)),this._quatInverse=this._quat.clone().invert(),this._spherical=new ki,this._sphericalDelta=new ki,this._scale=1,this._panOffset=new U,this._rotateStart=new It,this._rotateEnd=new It,this._rotateDelta=new It,this._panStart=new It,this._panEnd=new It,this._panDelta=new It,this._dollyStart=new It,this._dollyEnd=new It,this._dollyDelta=new It,this._dollyDirection=new U,this._mouse=new It,this._performCursorZoom=!1,this._pointers=[],this._pointerPositions={},this._controlActive=!1,this._onPointerMove=cf.bind(this),this._onPointerDown=lf.bind(this),this._onPointerUp=hf.bind(this),this._onContextMenu=_f.bind(this),this._onMouseWheel=ff.bind(this),this._onKeyDown=pf.bind(this),this._onTouchStart=mf.bind(this),this._onTouchMove=gf.bind(this),this._onMouseDown=uf.bind(this),this._onMouseMove=df.bind(this),this._interceptControlDown=xf.bind(this),this._interceptControlUp=yf.bind(this),this.domElement!==null&&this.connect(this.domElement),this.update()}connect(t){super.connect(t),this.domElement.addEventListener("pointerdown",this._onPointerDown),this.domElement.addEventListener("pointercancel",this._onPointerUp),this.domElement.addEventListener("contextmenu",this._onContextMenu),this.domElement.addEventListener("wheel",this._onMouseWheel,{passive:!1}),this.domElement.getRootNode().addEventListener("keydown",this._interceptControlDown,{passive:!0,capture:!0}),this.domElement.style.touchAction="none"}disconnect(){this.domElement.removeEventListener("pointerdown",this._onPointerDown),this.domElement.removeEventListener("pointermove",this._onPointerMove),this.domElement.removeEventListener("pointerup",this._onPointerUp),this.domElement.removeEventListener("pointercancel",this._onPointerUp),this.domElement.removeEventListener("wheel",this._onMouseWheel),this.domElement.removeEventListener("contextmenu",this._onContextMenu),this.stopListenToKeyEvents(),this.domElement.getRootNode().removeEventListener("keydown",this._interceptControlDown,{capture:!0}),this.domElement.style.touchAction="auto"}dispose(){this.disconnect()}getPolarAngle(){return this._spherical.phi}getAzimuthalAngle(){return this._spherical.theta}getDistance(){return this.object.position.distanceTo(this.target)}listenToKeyEvents(t){t.addEventListener("keydown",this._onKeyDown),this._domElementKeyEvents=t}stopListenToKeyEvents(){this._domElementKeyEvents!==null&&(this._domElementKeyEvents.removeEventListener("keydown",this._onKeyDown),this._domElementKeyEvents=null)}saveState(){this.target0.copy(this.target),this.position0.copy(this.object.position),this.zoom0=this.object.zoom}reset(){this.target.copy(this.target0),this.object.position.copy(this.position0),this.object.zoom=this.zoom0,this.object.updateProjectionMatrix(),this.dispatchEvent(_l),this.update(),this.state=Jt.NONE}update(t=null){let e=this.object.position;pe.copy(e).sub(this.target),pe.applyQuaternion(this._quat),this._spherical.setFromVector3(pe),this.autoRotate&&this.state===Jt.NONE&&this._rotateLeft(this._getAutoRotationAngle(t)),this.enableDamping?(this._spherical.theta+=this._sphericalDelta.theta*this.dampingFactor,this._spherical.phi+=this._sphericalDelta.phi*this.dampingFactor):(this._spherical.theta+=this._sphericalDelta.theta,this._spherical.phi+=this._sphericalDelta.phi);let n=this.minAzimuthAngle,s=this.maxAzimuthAngle;isFinite(n)&&isFinite(s)&&(n<-Math.PI?n+=Pe:n>Math.PI&&(n-=Pe),s<-Math.PI?s+=Pe:s>Math.PI&&(s-=Pe),n<=s?this._spherical.theta=Math.max(n,Math.min(s,this._spherical.theta)):this._spherical.theta=this._spherical.theta>(n+s)/2?Math.max(n,this._spherical.theta):Math.min(s,this._spherical.theta)),this._spherical.phi=Math.max(this.minPolarAngle,Math.min(this.maxPolarAngle,this._spherical.phi)),this._spherical.makeSafe(),this.enableDamping===!0?this.target.addScaledVector(this._panOffset,this.dampingFactor):this.target.add(this._panOffset),this.target.sub(this.cursor),this.target.clampLength(this.minTargetRadius,this.maxTargetRadius),this.target.add(this.cursor);let r=!1;if(this.zoomToCursor&&this._performCursorZoom||this.object.isOrthographicCamera)this._spherical.radius=this._clampDistance(this._spherical.radius);else{let a=this._spherical.radius;this._spherical.radius=this._clampDistance(this._spherical.radius*this._scale),r=a!=this._spherical.radius}if(pe.setFromSpherical(this._spherical),pe.applyQuaternion(this._quatInverse),e.copy(this.target).add(pe),this.object.lookAt(this.target),this.enableDamping===!0?(this._sphericalDelta.theta*=1-this.dampingFactor,this._sphericalDelta.phi*=1-this.dampingFactor,this._panOffset.multiplyScalar(1-this.dampingFactor)):(this._sphericalDelta.set(0,0,0),this._panOffset.set(0,0,0)),this.zoomToCursor&&this._performCursorZoom){let a=null;if(this.object.isPerspectiveCamera){let o=pe.length();a=this._clampDistance(o*this._scale);let c=o-a;this.object.position.addScaledVector(this._dollyDirection,c),this.object.updateMatrixWorld(),r=!!c}else if(this.object.isOrthographicCamera){let o=new U(this._mouse.x,this._mouse.y,0);o.unproject(this.object);let c=this.object.zoom;this.object.zoom=Math.max(this.minZoom,Math.min(this.maxZoom,this.object.zoom/this._scale)),this.object.updateProjectionMatrix(),r=c!==this.object.zoom;let l=new U(this._mouse.x,this._mouse.y,0);l.unproject(this.object),this.object.position.sub(l).add(o),this.object.updateMatrixWorld(),a=pe.length()}else console.warn("WARNING: OrbitControls.js encountered an unknown camera type - zoom to cursor disabled."),this.zoomToCursor=!1;a!==null&&(this.screenSpacePanning?this.target.set(0,0,-1).transformDirection(this.object.matrix).multiplyScalar(a).add(this.object.position):(P0.origin.copy(this.object.position),P0.direction.set(0,0,-1).transformDirection(this.object.matrix),Math.abs(this.object.up.dot(P0.direction))<of?this.object.lookAt(this.target):(xl.setFromNormalAndCoplanarPoint(this.object.up,this.target),P0.intersectPlane(xl,this.target))))}else if(this.object.isOrthographicCamera){let a=this.object.zoom;this.object.zoom=Math.max(this.minZoom,Math.min(this.maxZoom,this.object.zoom/this._scale)),a!==this.object.zoom&&(this.object.updateProjectionMatrix(),r=!0)}return this._scale=1,this._performCursorZoom=!1,r||this._lastPosition.distanceToSquared(this.object.position)>lo||8*(1-this._lastQuaternion.dot(this.object.quaternion))>lo||this._lastTargetPosition.distanceToSquared(this.target)>lo?(this.dispatchEvent(_l),this._lastPosition.copy(this.object.position),this._lastQuaternion.copy(this.object.quaternion),this._lastTargetPosition.copy(this.target),!0):!1}_getAutoRotationAngle(t){return t!==null?Pe/60*this.autoRotateSpeed*t:Pe/60/60*this.autoRotateSpeed}_getZoomScale(t){let e=Math.abs(t*.01);return Math.pow(.95,this.zoomSpeed*e)}_rotateLeft(t){this._sphericalDelta.theta-=t}_rotateUp(t){this._sphericalDelta.phi-=t}_panLeft(t,e){pe.setFromMatrixColumn(e,0),pe.multiplyScalar(-t),this._panOffset.add(pe)}_panUp(t,e){this.screenSpacePanning===!0?pe.setFromMatrixColumn(e,1):(pe.setFromMatrixColumn(e,0),pe.crossVectors(this.object.up,pe)),pe.multiplyScalar(t),this._panOffset.add(pe)}_pan(t,e){let n=this.domElement;if(this.object.isPerspectiveCamera){let s=this.object.position;pe.copy(s).sub(this.target);let r=pe.length();r*=Math.tan(this.object.fov/2*Math.PI/180),this._panLeft(2*t*r/n.clientHeight,this.object.matrix),this._panUp(2*e*r/n.clientHeight,this.object.matrix)}else this.object.isOrthographicCamera?(this._panLeft(t*(this.object.right-this.object.left)/this.object.zoom/n.clientWidth,this.object.matrix),this._panUp(e*(this.object.top-this.object.bottom)/this.object.zoom/n.clientHeight,this.object.matrix)):(console.warn("WARNING: OrbitControls.js encountered an unknown camera type - pan disabled."),this.enablePan=!1)}_dollyOut(t){this.object.isPerspectiveCamera||this.object.isOrthographicCamera?this._scale/=t:(console.warn("WARNING: OrbitControls.js encountered an unknown camera type - dolly/zoom disabled."),this.enableZoom=!1)}_dollyIn(t){this.object.isPerspectiveCamera||this.object.isOrthographicCamera?this._scale*=t:(console.warn("WARNING: OrbitControls.js encountered an unknown camera type - dolly/zoom disabled."),this.enableZoom=!1)}_updateZoomParameters(t,e){if(!this.zoomToCursor)return;this._performCursorZoom=!0;let n=this.domElement.getBoundingClientRect(),s=t-n.left,r=e-n.top,a=n.width,o=n.height;this._mouse.x=s/a*2-1,this._mouse.y=-(r/o)*2+1,this._dollyDirection.set(this._mouse.x,this._mouse.y,1).unproject(this.object).sub(this.object.position).normalize()}_clampDistance(t){return Math.max(this.minDistance,Math.min(this.maxDistance,t))}_handleMouseDownRotate(t){this._rotateStart.set(t.clientX,t.clientY)}_handleMouseDownDolly(t){this._updateZoomParameters(t.clientX,t.clientX),this._dollyStart.set(t.clientX,t.clientY)}_handleMouseDownPan(t){this._panStart.set(t.clientX,t.clientY)}_handleMouseMoveRotate(t){this._rotateEnd.set(t.clientX,t.clientY),this._rotateDelta.subVectors(this._rotateEnd,this._rotateStart).multiplyScalar(this.rotateSpeed);let e=this.domElement;this._rotateLeft(Pe*this._rotateDelta.x/e.clientHeight),this._rotateUp(Pe*this._rotateDelta.y/e.clientHeight),this._rotateStart.copy(this._rotateEnd),this.update()}_handleMouseMoveDolly(t){this._dollyEnd.set(t.clientX,t.clientY),this._dollyDelta.subVectors(this._dollyEnd,this._dollyStart),this._dollyDelta.y>0?this._dollyOut(this._getZoomScale(this._dollyDelta.y)):this._dollyDelta.y<0&&this._dollyIn(this._getZoomScale(this._dollyDelta.y)),this._dollyStart.copy(this._dollyEnd),this.update()}_handleMouseMovePan(t){this._panEnd.set(t.clientX,t.clientY),this._panDelta.subVectors(this._panEnd,this._panStart).multiplyScalar(this.panSpeed),this._pan(this._panDelta.x,this._panDelta.y),this._panStart.copy(this._panEnd),this.update()}_handleMouseWheel(t){this._updateZoomParameters(t.clientX,t.clientY),t.deltaY<0?this._dollyIn(this._getZoomScale(t.deltaY)):t.deltaY>0&&this._dollyOut(this._getZoomScale(t.deltaY)),this.update()}_handleKeyDown(t){let e=!1;switch(t.code){case this.keys.UP:t.ctrlKey||t.metaKey||t.shiftKey?this.enableRotate&&this._rotateUp(Pe*this.keyRotateSpeed/this.domElement.clientHeight):this.enablePan&&this._pan(0,this.keyPanSpeed),e=!0;break;case this.keys.BOTTOM:t.ctrlKey||t.metaKey||t.shiftKey?this.enableRotate&&this._rotateUp(-Pe*this.keyRotateSpeed/this.domElement.clientHeight):this.enablePan&&this._pan(0,-this.keyPanSpeed),e=!0;break;case this.keys.LEFT:t.ctrlKey||t.metaKey||t.shiftKey?this.enableRotate&&this._rotateLeft(Pe*this.keyRotateSpeed/this.domElement.clientHeight):this.enablePan&&this._pan(this.keyPanSpeed,0),e=!0;break;case this.keys.RIGHT:t.ctrlKey||t.metaKey||t.shiftKey?this.enableRotate&&this._rotateLeft(-Pe*this.keyRotateSpeed/this.domElement.clientHeight):this.enablePan&&this._pan(-this.keyPanSpeed,0),e=!0;break}e&&(t.preventDefault(),this.update())}_handleTouchStartRotate(t){if(this._pointers.length===1)this._rotateStart.set(t.pageX,t.pageY);else{let e=this._getSecondPointerPosition(t),n=.5*(t.pageX+e.x),s=.5*(t.pageY+e.y);this._rotateStart.set(n,s)}}_handleTouchStartPan(t){if(this._pointers.length===1)this._panStart.set(t.pageX,t.pageY);else{let e=this._getSecondPointerPosition(t),n=.5*(t.pageX+e.x),s=.5*(t.pageY+e.y);this._panStart.set(n,s)}}_handleTouchStartDolly(t){let e=this._getSecondPointerPosition(t),n=t.pageX-e.x,s=t.pageY-e.y,r=Math.sqrt(n*n+s*s);this._dollyStart.set(0,r)}_handleTouchStartDollyPan(t){this.enableZoom&&this._handleTouchStartDolly(t),this.enablePan&&this._handleTouchStartPan(t)}_handleTouchStartDollyRotate(t){this.enableZoom&&this._handleTouchStartDolly(t),this.enableRotate&&this._handleTouchStartRotate(t)}_handleTouchMoveRotate(t){if(this._pointers.length==1)this._rotateEnd.set(t.pageX,t.pageY);else{let n=this._getSecondPointerPosition(t),s=.5*(t.pageX+n.x),r=.5*(t.pageY+n.y);this._rotateEnd.set(s,r)}this._rotateDelta.subVectors(this._rotateEnd,this._rotateStart).multiplyScalar(this.rotateSpeed);let e=this.domElement;this._rotateLeft(Pe*this._rotateDelta.x/e.clientHeight),this._rotateUp(Pe*this._rotateDelta.y/e.clientHeight),this._rotateStart.copy(this._rotateEnd)}_handleTouchMovePan(t){if(this._pointers.length===1)this._panEnd.set(t.pageX,t.pageY);else{let e=this._getSecondPointerPosition(t),n=.5*(t.pageX+e.x),s=.5*(t.pageY+e.y);this._panEnd.set(n,s)}this._panDelta.subVectors(this._panEnd,this._panStart).multiplyScalar(this.panSpeed),this._pan(this._panDelta.x,this._panDelta.y),this._panStart.copy(this._panEnd)}_handleTouchMoveDolly(t){let e=this._getSecondPointerPosition(t),n=t.pageX-e.x,s=t.pageY-e.y,r=Math.sqrt(n*n+s*s);this._dollyEnd.set(0,r),this._dollyDelta.set(0,Math.pow(this._dollyEnd.y/this._dollyStart.y,this.zoomSpeed)),this._dollyOut(this._dollyDelta.y),this._dollyStart.copy(this._dollyEnd);let a=(t.pageX+e.x)*.5,o=(t.pageY+e.y)*.5;this._updateZoomParameters(a,o)}_handleTouchMoveDollyPan(t){this.enableZoom&&this._handleTouchMoveDolly(t),this.enablePan&&this._handleTouchMovePan(t)}_handleTouchMoveDollyRotate(t){this.enableZoom&&this._handleTouchMoveDolly(t),this.enableRotate&&this._handleTouchMoveRotate(t)}_addPointer(t){this._pointers.push(t.pointerId)}_removePointer(t){delete this._pointerPositions[t.pointerId];for(let e=0;e<this._pointers.length;e++)if(this._pointers[e]==t.pointerId){this._pointers.splice(e,1);return}}_isTrackingPointer(t){for(let e=0;e<this._pointers.length;e++)if(this._pointers[e]==t.pointerId)return!0;return!1}_trackPointer(t){let e=this._pointerPositions[t.pointerId];e===void 0&&(e=new It,this._pointerPositions[t.pointerId]=e),e.set(t.pageX,t.pageY)}_getSecondPointerPosition(t){let e=t.pointerId===this._pointers[0]?this._pointers[1]:this._pointers[0];return this._pointerPositions[e]}_customWheelEvent(t){let e=t.deltaMode,n={clientX:t.clientX,clientY:t.clientY,deltaY:t.deltaY};switch(e){case 1:n.deltaY*=16;break;case 2:n.deltaY*=100;break}return t.ctrlKey&&!this._controlActive&&(n.deltaY*=10),n}};function lf(i){this.enabled!==!1&&(this._pointers.length===0&&(this.domElement.setPointerCapture(i.pointerId),this.domElement.addEventListener("pointermove",this._onPointerMove),this.domElement.addEventListener("pointerup",this._onPointerUp)),!this._isTrackingPointer(i)&&(this._addPointer(i),i.pointerType==="touch"?this._onTouchStart(i):this._onMouseDown(i)))}function cf(i){this.enabled!==!1&&(i.pointerType==="touch"?this._onTouchMove(i):this._onMouseMove(i))}function hf(i){switch(this._removePointer(i),this._pointers.length){case 0:this.domElement.releasePointerCapture(i.pointerId),this.domElement.removeEventListener("pointermove",this._onPointerMove),this.domElement.removeEventListener("pointerup",this._onPointerUp),this.dispatchEvent(yl),this.state=Jt.NONE;break;case 1:let t=this._pointers[0],e=this._pointerPositions[t];this._onTouchStart({pointerId:t,pageX:e.x,pageY:e.y});break}}function uf(i){let t;switch(i.button){case 0:t=this.mouseButtons.LEFT;break;case 1:t=this.mouseButtons.MIDDLE;break;case 2:t=this.mouseButtons.RIGHT;break;default:t=-1}switch(t){case Vn.DOLLY:if(this.enableZoom===!1)return;this._handleMouseDownDolly(i),this.state=Jt.DOLLY;break;case Vn.ROTATE:if(i.ctrlKey||i.metaKey||i.shiftKey){if(this.enablePan===!1)return;this._handleMouseDownPan(i),this.state=Jt.PAN}else{if(this.enableRotate===!1)return;this._handleMouseDownRotate(i),this.state=Jt.ROTATE}break;case Vn.PAN:if(i.ctrlKey||i.metaKey||i.shiftKey){if(this.enableRotate===!1)return;this._handleMouseDownRotate(i),this.state=Jt.ROTATE}else{if(this.enablePan===!1)return;this._handleMouseDownPan(i),this.state=Jt.PAN}break;default:this.state=Jt.NONE}this.state!==Jt.NONE&&this.dispatchEvent(co)}function df(i){switch(this.state){case Jt.ROTATE:if(this.enableRotate===!1)return;this._handleMouseMoveRotate(i);break;case Jt.DOLLY:if(this.enableZoom===!1)return;this._handleMouseMoveDolly(i);break;case Jt.PAN:if(this.enablePan===!1)return;this._handleMouseMovePan(i);break}}function ff(i){this.enabled===!1||this.enableZoom===!1||this.state!==Jt.NONE||(i.preventDefault(),this.dispatchEvent(co),this._handleMouseWheel(this._customWheelEvent(i)),this.dispatchEvent(yl))}function pf(i){this.enabled!==!1&&this._handleKeyDown(i)}function mf(i){switch(this._trackPointer(i),this._pointers.length){case 1:switch(this.touches.ONE){case Hn.ROTATE:if(this.enableRotate===!1)return;this._handleTouchStartRotate(i),this.state=Jt.TOUCH_ROTATE;break;case Hn.PAN:if(this.enablePan===!1)return;this._handleTouchStartPan(i),this.state=Jt.TOUCH_PAN;break;default:this.state=Jt.NONE}break;case 2:switch(this.touches.TWO){case Hn.DOLLY_PAN:if(this.enableZoom===!1&&this.enablePan===!1)return;this._handleTouchStartDollyPan(i),this.state=Jt.TOUCH_DOLLY_PAN;break;case Hn.DOLLY_ROTATE:if(this.enableZoom===!1&&this.enableRotate===!1)return;this._handleTouchStartDollyRotate(i),this.state=Jt.TOUCH_DOLLY_ROTATE;break;default:this.state=Jt.NONE}break;default:this.state=Jt.NONE}this.state!==Jt.NONE&&this.dispatchEvent(co)}function gf(i){switch(this._trackPointer(i),this.state){case Jt.TOUCH_ROTATE:if(this.enableRotate===!1)return;this._handleTouchMoveRotate(i),this.update();break;case Jt.TOUCH_PAN:if(this.enablePan===!1)return;this._handleTouchMovePan(i),this.update();break;case Jt.TOUCH_DOLLY_PAN:if(this.enableZoom===!1&&this.enablePan===!1)return;this._handleTouchMoveDollyPan(i),this.update();break;case Jt.TOUCH_DOLLY_ROTATE:if(this.enableZoom===!1&&this.enableRotate===!1)return;this._handleTouchMoveDollyRotate(i),this.update();break;default:this.state=Jt.NONE}}function _f(i){this.enabled!==!1&&i.preventDefault()}function xf(i){i.key==="Control"&&(this._controlActive=!0,this.domElement.getRootNode().addEventListener("keyup",this._interceptControlUp,{passive:!0,capture:!0}))}function yf(i){i.key==="Control"&&(this._controlActive=!1,this.domElement.getRootNode().removeEventListener("keyup",this._interceptControlUp,{passive:!0,capture:!0}))}var ho={interface:"M1",stats:["Speed","Agility","Armor","Lift"],slots:[{id:"core",name:"Chassis",mount:[0,0,0],explode:[0,0,0],parts:[{id:"kestrel",brand:"Arcus",name:"Kestrel",stats:[34,40,15,25],ability:"Slipstream",description:"A light frame with a tight turn radius. Boost recharges 20% faster."},{id:"bastion",brand:"Switchyard",name:"Bastion",stats:[20,16,42,38],ability:"Fortify",description:"Heavy plating trades agility for protection. Take 15% less damage while hovering."}]},{id:"cab",name:"Cockpit",mount:[-1.35,0,0],explode:[-1.15,0,0],parts:[{id:"vista",brand:"Arcus",name:"Vista",stats:[7,7,2,3],description:"A tapered canopy with a wide field of view and low drag."},{id:"vault",brand:"Switchyard",name:"Vault",stats:[2,2,12,2],description:"Reinforced cab with a split visor and extra chin armor."}]},{id:"rotor",name:"Rotor block",mount:[0,0,.86],explode:[0,0,1.05],parts:[{id:"swift",brand:"Arcus",name:"Swift",stats:[8,9,1,9],description:"Three swept blades prioritize quick changes of direction."},{id:"atlas",brand:"Switchyard",name:"Atlas",stats:[3,2,4,17],description:"A four-blade rotor with a heavy hub increases lift."}]},{id:"tail",name:"Tail",mount:[1.45,0,.04],explode:[1.3,0,0],parts:[{id:"halo",brand:"Arcus",name:"Halo",stats:[5,10,3,4],description:"A short boom with a ducted fan for agile turns."},{id:"fork",brand:"Switchyard",name:"Fork",stats:[8,3,6,6],description:"Twin stabilizers on a long boom favor straight-line speed."}]},{id:"wings",name:"Side wings",mount:[-.38,0,-.17],explode:[-.2,1.15,-.25],paired:!0,parts:[{id:"dart",brand:"Arcus",name:"Dart",stats:[8,6,2,4],description:"Slim swept wings keep the profile narrow at speed."},{id:"anvil",brand:"Switchyard",name:"Anvil",stats:[2,2,8,10],description:"Broad armored planes add lift and protection."}]},{id:"boost",name:"Boosters",mount:[.44,0,.38],explode:[0,.95,.55],paired:!0,parts:[{id:"surge",brand:"Arcus",name:"Surge",stats:[13,5,1,4],description:"Streamlined twin turbines deliver high forward thrust."},{id:"hammer",brand:"Switchyard",name:"Hammer",stats:[7,2,7,11],description:"Heavy-duty enclosed fans for lifting larger loads."}]},{id:"vent",name:"Exhausts",mount:[1.33,0,.38],explode:[.85,.95,.55],paired:!0,parts:[{id:"flare",brand:"Arcus",name:"Flare",stats:[8,3,1,4],description:"Light circular nozzles improve top speed."},{id:"vector",brand:"Switchyard",name:"Vector",stats:[3,8,4,3],description:"Boxed vectoring outlets improve low-speed control."}]},{id:"gear",name:"Landing gear",mount:[0,0,-.72],explode:[0,0,-.82],parts:[{id:"glide",brand:"Arcus",name:"Glide",stats:[4,6,1,5],description:"Low-mass skids keep the aircraft light on its feet."},{id:"rover",brand:"Switchyard",name:"Rover",stats:[2,1,9,3],description:"Four wheels and reinforced struts absorb hard landings."}]}]};var uo={colors:{shell:"d7dfdf",trim:"87959e",dark:"394653",joint:"1b252f",black:"0b121a",paint:"ff5915",glass:"164867",ice:"89eaff",hot:"ff962e"},models:{kestrel:{black:[[.2,-.8344,-.425,.2,-.838,-.4214,.2,-.838,-.2186,.2,-.8344,-.215,.2,-.8016,-.215,.2,-.798,-.2186,.2,-.798,-.4214,.2,-.8016,-.425,.28,-.838,-.4214,.28,-.8344,-.425,.28,-.8016,-.425,.28,-.798,-.4214,.28,-.798,-.2186,.28,-.8016,-.215,.28,-.8344,-.215,.28,-.838,-.2186,.35,-.8344,-.425,.35,-.838,-.4214,.35,-.838,-.2186,.35,-.8344,-.215,.35,-.8016,-.215,.35,-.798,-.2186,.35,-.798,-.4214,.35,-.8016,-.425,.43,-.838,-.4214,.43,-.8344,-.425,.43,-.8016,-.425,.43,-.798,-.4214,.43,-.798,-.2186,.43,-.8016,-.215,.43,-.8344,-.215,.43,-.838,-.2186,.5,-.8344,-.425,.5,-.838,-.4214,.5,-.838,-.2186,.5,-.8344,-.215,.5,-.8016,-.215,.5,-.798,-.2186,.5,-.798,-.4214,.5,-.8016,-.425,.58,-.838,-.4214,.58,-.8344,-.425,.58,-.8016,-.425,.58,-.798,-.4214,.58,-.798,-.2186,.58,-.8016,-.215,.58,-.8344,-.215,.58,-.838,-.2186,.65,-.8344,-.425,.65,-.838,-.4214,.65,-.838,-.2186,.65,-.8344,-.215,.65,-.8016,-.215,.65,-.798,-.2186,.65,-.798,-.4214,.65,-.8016,-.425,.73,-.838,-.4214,.73,-.8344,-.425,.73,-.8016,-.425,.73,-.798,-.4214,.73,-.798,-.2186,.73,-.8016,-.215,.73,-.8344,-.215,.73,-.838,-.2186,.2,.8016,-.425,.2,.798,-.4214,.2,.798,-.2186,.2,.8016,-.215,.2,.8344,-.215,.2,.838,-.2186,.2,.838,-.4214,.2,.8344,-.425,.28,.798,-.4214,.28,.8016,-.425,.28,.8344,-.425,.28,.838,-.4214,.28,.838,-.2186,.28,.8344,-.215,.28,.8016,-.215,.28,.798,-.2186,.35,.8016,-.425,.35,.798,-.4214,.35,.798,-.2186,.35,.8016,-.215,.35,.8344,-.215,.35,.838,-.2186,.35,.838,-.4214,.35,.8344,-.425,.43,.798,-.4214,.43,.8016,-.425,.43,.8344,-.425,.43,.838,-.4214,.43,.838,-.2186,.43,.8344,-.215,.43,.8016,-.215,.43,.798,-.2186,.5,.8016,-.425,.5,.798,-.4214,.5,.798,-.2186,.5,.8016,-.215,.5,.8344,-.215,.5,.838,-.2186,.5,.838,-.4214,.5,.8344,-.425,.58,.798,-.4214,.58,.8016,-.425,.58,.8344,-.425,.58,.838,-.4214,.58,.838,-.2186,.58,.8344,-.215,.58,.8016,-.215,.58,.798,-.2186,.65,.8016,-.425,.65,.798,-.4214,.65,.798,-.2186,.65,.8016,-.215,.65,.8344,-.215,.65,.838,-.2186,.65,.838,-.4214,.65,.8344,-.425,.73,.798,-.4214,.73,.8016,-.425,.73,.8344,-.425,.73,.838,-.4214,.73,.838,-.2186,.73,.8344,-.215,.73,.8016,-.215,.73,.798,-.2186],[0,1,2,2,3,4,4,5,6,6,7,0,0,2,4,4,6,0,8,9,10,10,11,12,12,13,14,14,15,8,8,10,12,12,14,8,0,7,10,0,10,9,7,6,11,7,11,10,6,5,12,6,12,11,5,4,13,5,13,12,4,3,14,4,14,13,3,2,15,3,15,14,2,1,8,2,8,15,1,0,9,1,9,8,16,17,18,18,19,20,20,21,22,22,23,16,16,18,20,20,22,16,24,25,26,26,27,28,28,29,30,30,31,24,24,26,28,28,30,24,16,23,26,16,26,25,23,22,27,23,27,26,22,21,28,22,28,27,21,20,29,21,29,28,20,19,30,20,30,29,19,18,31,19,31,30,18,17,24,18,24,31,17,16,25,17,25,24,32,33,34,34,35,36,36,37,38,38,39,32,32,34,36,36,38,32,40,41,42,42,43,44,44,45,46,46,47,40,40,42,44,44,46,40,32,39,42,32,42,41,39,38,43,39,43,42,38,37,44,38,44,43,37,36,45,37,45,44,36,35,46,36,46,45,35,34,47,35,47,46,34,33,40,34,40,47,33,32,41,33,41,40,48,49,50,50,51,52,52,53,54,54,55,48,48,50,52,52,54,48,56,57,58,58,59,60,60,61,62,62,63,56,56,58,60,60,62,56,48,55,58,48,58,57,55,54,59,55,59,58,54,53,60,54,60,59,53,52,61,53,61,60,52,51,62,52,62,61,51,50,63,51,63,62,50,49,56,50,56,63,49,48,57,49,57,56,64,65,66,66,67,68,68,69,70,70,71,64,64,66,68,68,70,64,72,73,74,74,75,76,76,77,78,78,79,72,72,74,76,76,78,72,64,71,74,64,74,73,71,70,75,71,75,74,70,69,76,70,76,75,69,68,77,69,77,76,68,67,78,68,78,77,67,66,79,67,79,78,66,65,72,66,72,79,65,64,73,65,73,72,80,81,82,82,83,84,84,85,86,86,87,80,80,82,84,84,86,80,88,89,90,90,91,92,92,93,94,94,95,88,88,90,92,92,94,88,80,87,90,80,90,89,87,86,91,87,91,90,86,85,92,86,92,91,85,84,93,85,93,92,84,83,94,84,94,93,83,82,95,83,95,94,82,81,88,82,88,95,81,80,89,81,89,88,96,97,98,98,99,100,100,101,102,102,103,96,96,98,100,100,102,96,104,105,106,106,107,108,108,109,110,110,111,104,104,106,108,108,110,104,96,103,106,96,106,105,103,102,107,103,107,106,102,101,108,102,108,107,101,100,109,101,109,108,100,99,110,100,110,109,99,98,111,99,111,110,98,97,104,98,104,111,97,96,105,97,105,104,112,113,114,114,115,116,116,117,118,118,119,112,112,114,116,116,118,112,120,121,122,122,123,124,124,125,126,126,127,120,120,122,124,124,126,120,112,119,122,112,122,121,119,118,123,119,123,122,118,117,124,118,124,123,117,116,125,117,125,124,116,115,126,116,126,125,115,114,127,115,127,126,114,113,120,114,120,127,113,112,121,113,121,120]],dark:[[-1.1,-.535,-.72,-1.1,-.61,-.645,-1.1,-.61,-.495,-1.1,-.535,-.42,-1.1,.535,-.42,-1.1,.61,-.495,-1.1,.61,-.645,-1.1,.535,-.72,1.1,-.61,-.645,1.1,-.535,-.72,1.1,.535,-.72,1.1,.61,-.645,1.1,.61,-.495,1.1,.535,-.42,1.1,-.535,-.42,1.1,-.61,-.495,-.69,-.5,.62,-.69,-.56,.68,-.69,-.56,.8,-.69,-.5,.86,-.69,.5,.86,-.69,.56,.8,-.69,.56,.68,-.69,.5,.62,.69,-.56,.68,.69,-.5,.62,.69,.5,.62,.69,.56,.68,.69,.56,.8,.69,.5,.86,.69,-.5,.86,.69,-.56,.8,-1.21,-.899,-.27,-.93,-.899,-.27,-.58,-.899,.18,-.58,-.899,.62,-.98,-.899,.62,-1.21,-.899,.37,-.93,-.847,-.27,-1.21,-.847,-.27,-1.21,-.847,.37,-.98,-.847,.62,-.58,-.847,.62,-.58,-.847,.18,-1.21,.847,-.27,-.93,.847,-.27,-.58,.847,.18,-.58,.847,.62,-.98,.847,.62,-1.21,.847,.37,-.93,.899,-.27,-1.21,.899,-.27,-1.21,.899,.37,-.98,.899,.62,-.58,.899,.62,-.58,.899,.18],[0,1,2,2,3,4,4,5,6,6,7,0,0,2,4,4,6,0,8,9,10,10,11,12,12,13,14,14,15,8,8,10,12,12,14,8,0,7,10,0,10,9,7,6,11,7,11,10,6,5,12,6,12,11,5,4,13,5,13,12,4,3,14,4,14,13,3,2,15,3,15,14,2,1,8,2,8,15,1,0,9,1,9,8,16,17,18,18,19,20,20,21,22,22,23,16,16,18,20,20,22,16,24,25,26,26,27,28,28,29,30,30,31,24,24,26,28,28,30,24,16,23,26,16,26,25,23,22,27,23,27,26,22,21,28,22,28,27,21,20,29,21,29,28,20,19,30,20,30,29,19,18,31,19,31,30,18,17,24,18,24,31,17,16,25,17,25,24,32,33,34,34,35,36,36,37,32,34,36,32,38,39,40,40,41,42,42,43,38,40,42,38,32,37,40,32,40,39,37,36,41,37,41,40,36,35,42,36,42,41,35,34,43,35,43,42,34,33,38,34,38,43,33,32,39,33,39,38,44,45,46,46,47,48,48,49,44,46,48,44,50,51,52,52,53,54,54,55,50,52,54,50,44,49,52,44,52,51,49,48,53,49,53,52,48,47,54,48,54,53,47,46,55,47,55,54,46,45,50,46,50,55,45,44,51,45,51,50]],joint:[[-1.35,-.518,-.59,-1.35,-.7,-.408,-1.35,-.7,.488,-1.35,-.518,.67,-1.35,.518,.67,-1.35,.7,.488,-1.35,.7,-.408,-1.35,.518,-.59,1.45,-.41,-.2034,1.45,-.3034,-.31,1.45,.3034,-.31,1.45,.41,-.2034,1.45,.41,.3034,1.45,.3034,.41,1.45,-.3034,.41,1.45,-.41,.3034,-1.21,.5402,-.63,-1.21,-.5402,-.63,-1.21,.73,-.4402,-1.21,.73,.5102,-1.21,.5402,.7,-1.21,-.5402,.7,-1.21,-.73,.5102,-1.21,-.73,-.4402,1.07,.5476,-.63,1.07,-.5476,-.63,1.07,.74,-.4376,1.07,.74,.5076,1.07,.5476,.7,1.07,-.5476,.7,1.07,-.74,.5076,1.07,-.74,-.4376,1.4,.3404,-.36,1.4,-.3404,-.36,1.4,.46,-.2404,1.4,.46,.3404,1.4,.3404,.46,1.4,-.3404,.46,1.4,-.46,.3404,1.4,-.46,-.2404,-1.3525,-.5781,-.605,-1.3525,-.705,-.4781,-1.3525,-.705,.4981,-1.3525,-.5781,.625,-1.3525,.5781,.625,-1.3525,.705,.4981,-1.3525,.705,-.4781,-1.3525,.5781,-.605,-1.2675,-.705,-.4781,-1.2675,-.5781,-.605,-1.2675,.5781,-.605,-1.2675,.705,-.4781,-1.2675,.705,.4981,-1.2675,.5781,.625,-1.2675,-.5781,.625,-1.2675,-.705,.4981],[0,1,2,2,3,4,4,5,6,6,7,0,0,2,4,4,6,0,8,9,10,10,11,12,12,13,14,14,15,8,8,10,12,12,14,8,0,7,16,0,16,17,7,6,18,7,18,16,6,5,19,6,19,18,5,4,20,5,20,19,4,3,21,4,21,20,3,2,22,3,22,21,2,1,23,2,23,22,1,0,17,1,17,23,17,16,24,17,24,25,16,18,26,16,26,24,18,19,27,18,27,26,19,20,28,19,28,27,20,21,29,20,29,28,21,22,30,21,30,29,22,23,31,22,31,30,23,17,25,23,25,31,25,24,32,25,32,33,24,26,34,24,34,32,26,27,35,26,35,34,27,28,36,27,36,35,28,29,37,28,37,36,29,30,38,29,38,37,30,31,39,30,39,38,31,25,33,31,33,39,33,32,10,33,10,9,32,34,11,32,11,10,34,35,12,34,12,11,35,36,13,35,13,12,36,37,14,36,14,13,37,38,15,37,15,14,38,39,8,38,8,15,39,33,9,39,9,8,40,41,42,42,43,44,44,45,46,46,47,40,40,42,44,44,46,40,48,49,50,50,51,52,52,53,54,54,55,48,48,50,52,52,54,48,40,47,50,40,50,49,47,46,51,47,51,50,46,45,52,46,52,51,45,44,53,45,53,52,44,43,54,44,54,53,43,42,55,43,55,54,42,41,48,42,48,55,41,40,49,41,49,48]],paint:[[-1.05,-.922,.06,-.83,-.922,.36,-.94,-.922,.36,-1.16,-.922,.06,-1.16,-.898,.06,-.94,-.898,.36,-.83,-.898,.36,-1.05,-.898,.06,-.89,-.922,.06,-.67,-.922,.36,-.78,-.922,.36,-1,-.922,.06,-1,-.898,.06,-.78,-.898,.36,-.67,-.898,.36,-.89,-.898,.06,-.73,-.922,.06,-.51,-.922,.36,-.62,-.922,.36,-.84,-.922,.06,-.84,-.898,.06,-.62,-.898,.36,-.51,-.898,.36,-.73,-.898,.06,-1.05,.898,.06,-.83,.898,.36,-.94,.898,.36,-1.16,.898,.06,-1.16,.922,.06,-.94,.922,.36,-.83,.922,.36,-1.05,.922,.06,-.89,.898,.06,-.67,.898,.36,-.78,.898,.36,-1,.898,.06,-1,.922,.06,-.78,.922,.36,-.67,.922,.36,-.89,.922,.06,-.73,.898,.06,-.51,.898,.36,-.62,.898,.36,-.84,.898,.06,-.84,.922,.06,-.62,.922,.36,-.51,.922,.36,-.73,.922,.06,-1.045,-.579,.765,-1.045,-.59,.776,-1.045,-.59,.798,-1.045,-.579,.809,-1.045,.579,.809,-1.045,.59,.798,-1.045,.59,.776,-1.045,.579,.765,-.775,-.59,.776,-.775,-.579,.765,-.775,.579,.765,-.775,.59,.776,-.775,.59,.798,-.775,.579,.809,-.775,-.579,.809,-.775,-.59,.798],[0,1,2,0,2,3,4,5,6,4,6,7,3,2,5,3,5,4,2,1,6,2,6,5,1,0,7,1,7,6,0,3,4,0,4,7,8,9,10,8,10,11,12,13,14,12,14,15,11,10,13,11,13,12,10,9,14,10,14,13,9,8,15,9,15,14,8,11,12,8,12,15,16,17,18,16,18,19,20,21,22,20,22,23,19,18,21,19,21,20,18,17,22,18,22,21,17,16,23,17,23,22,16,19,20,16,20,23,24,25,26,24,26,27,28,29,30,28,30,31,27,26,29,27,29,28,26,25,30,26,30,29,25,24,31,25,31,30,24,27,28,24,28,31,32,33,34,32,34,35,36,37,38,36,38,39,35,34,37,35,37,36,34,33,38,34,38,37,33,32,39,33,39,38,32,35,36,32,36,39,40,41,42,40,42,43,44,45,46,44,46,47,43,42,45,43,45,44,42,41,46,42,46,45,41,40,47,41,47,46,40,43,44,40,44,47,48,49,50,50,51,52,52,53,54,54,55,48,48,50,52,52,54,48,56,57,58,58,59,60,60,61,62,62,63,56,56,58,60,60,62,56,48,55,58,48,58,57,55,54,59,55,59,58,54,53,60,54,60,59,53,52,61,53,61,60,52,51,62,52,62,61,51,50,63,51,63,62,50,49,56,50,56,63,49,48,57,49,57,56]],shell:[[-1.28,-.5328,-.52,-1.28,-.72,-.3328,-1.28,-.72,.4928,-1.28,-.5328,.68,-1.28,.5328,.68,-1.28,.72,.4928,-1.28,.72,-.3328,-1.28,.5328,-.52,-.4,-.8,-.332,-.4,-.592,-.54,-.4,.592,-.54,-.4,.8,-.332,-.4,.8,.482,-.4,.592,.69,-.4,-.592,.69,-.4,-.8,.482,-1.07,.6438,-.62,-1.07,-.6438,-.62,-1.07,.87,-.3938,-1.07,.87,.5638,-1.07,.6438,.79,-1.07,-.6438,.79,-1.07,-.87,.5638,-1.07,-.87,-.3938,-.52,.6586,-.62,-.52,-.6586,-.62,-.52,.89,-.3886,-.52,.89,.5686,-.52,.6586,.8,-.52,-.6586,.8,-.52,-.89,.5686,-.52,-.89,-.3886,-.38,-.5772,-.52,-.38,-.78,-.3172,-.38,-.78,.4572,-.38,-.5772,.66,-.38,.5772,.66,-.38,.78,.4572,-.38,.78,-.3172,-.38,.5772,-.52,1.35,-.46,-.2004,1.35,-.3404,-.32,1.35,.3404,-.32,1.35,.46,-.2004,1.35,.46,.3204,1.35,.3404,.44,1.35,-.3404,.44,1.35,-.46,.3204,.57,.6142,-.55,.57,-.6142,-.55,.57,.83,-.3342,.57,.83,.5142,.57,.6142,.73,.57,-.6142,.73,.57,-.83,.5142,.57,-.83,-.3342,1.04,.5698,-.47,1.04,-.5698,-.47,1.04,.77,-.2698,1.04,.77,.4098,1.04,.5698,.61,1.04,-.5698,.61,1.04,-.77,.4098,1.04,-.77,-.2698],[0,1,2,2,3,4,4,5,6,6,7,0,0,2,4,4,6,0,8,9,10,10,11,12,12,13,14,14,15,8,8,10,12,12,14,8,0,7,16,0,16,17,7,6,18,7,18,16,6,5,19,6,19,18,5,4,20,5,20,19,4,3,21,4,21,20,3,2,22,3,22,21,2,1,23,2,23,22,1,0,17,1,17,23,17,16,24,17,24,25,16,18,26,16,26,24,18,19,27,18,27,26,19,20,28,19,28,27,20,21,29,20,29,28,21,22,30,21,30,29,22,23,31,22,31,30,23,17,25,23,25,31,25,24,10,25,10,9,24,26,11,24,11,10,26,27,12,26,12,11,27,28,13,27,13,12,28,29,14,28,14,13,29,30,15,29,15,14,30,31,8,30,8,15,31,25,9,31,9,8,32,33,34,34,35,36,36,37,38,38,39,32,32,34,36,36,38,32,40,41,42,42,43,44,44,45,46,46,47,40,40,42,44,44,46,40,32,39,48,32,48,49,39,38,50,39,50,48,38,37,51,38,51,50,37,36,52,37,52,51,36,35,53,36,53,52,35,34,54,35,54,53,34,33,55,34,55,54,33,32,49,33,49,55,49,48,56,49,56,57,48,50,58,48,58,56,50,51,59,50,59,58,51,52,60,51,60,59,52,53,61,52,61,60,53,54,62,53,62,61,54,55,63,54,63,62,55,49,57,55,57,63,57,56,42,57,42,41,56,58,43,56,43,42,58,59,44,58,44,43,59,60,45,59,45,44,60,61,46,60,46,45,61,62,47,61,47,46,62,63,40,62,40,47,63,57,41,63,41,40]]},bastion:{black:[[.2,-.8344,-.425,.2,-.838,-.4214,.2,-.838,-.2186,.2,-.8344,-.215,.2,-.8016,-.215,.2,-.798,-.2186,.2,-.798,-.4214,.2,-.8016,-.425,.28,-.838,-.4214,.28,-.8344,-.425,.28,-.8016,-.425,.28,-.798,-.4214,.28,-.798,-.2186,.28,-.8016,-.215,.28,-.8344,-.215,.28,-.838,-.2186,.35,-.8344,-.425,.35,-.838,-.4214,.35,-.838,-.2186,.35,-.8344,-.215,.35,-.8016,-.215,.35,-.798,-.2186,.35,-.798,-.4214,.35,-.8016,-.425,.43,-.838,-.4214,.43,-.8344,-.425,.43,-.8016,-.425,.43,-.798,-.4214,.43,-.798,-.2186,.43,-.8016,-.215,.43,-.8344,-.215,.43,-.838,-.2186,.5,-.8344,-.425,.5,-.838,-.4214,.5,-.838,-.2186,.5,-.8344,-.215,.5,-.8016,-.215,.5,-.798,-.2186,.5,-.798,-.4214,.5,-.8016,-.425,.58,-.838,-.4214,.58,-.8344,-.425,.58,-.8016,-.425,.58,-.798,-.4214,.58,-.798,-.2186,.58,-.8016,-.215,.58,-.8344,-.215,.58,-.838,-.2186,.65,-.8344,-.425,.65,-.838,-.4214,.65,-.838,-.2186,.65,-.8344,-.215,.65,-.8016,-.215,.65,-.798,-.2186,.65,-.798,-.4214,.65,-.8016,-.425,.73,-.838,-.4214,.73,-.8344,-.425,.73,-.8016,-.425,.73,-.798,-.4214,.73,-.798,-.2186,.73,-.8016,-.215,.73,-.8344,-.215,.73,-.838,-.2186,.2,.8016,-.425,.2,.798,-.4214,.2,.798,-.2186,.2,.8016,-.215,.2,.8344,-.215,.2,.838,-.2186,.2,.838,-.4214,.2,.8344,-.425,.28,.798,-.4214,.28,.8016,-.425,.28,.8344,-.425,.28,.838,-.4214,.28,.838,-.2186,.28,.8344,-.215,.28,.8016,-.215,.28,.798,-.2186,.35,.8016,-.425,.35,.798,-.4214,.35,.798,-.2186,.35,.8016,-.215,.35,.8344,-.215,.35,.838,-.2186,.35,.838,-.4214,.35,.8344,-.425,.43,.798,-.4214,.43,.8016,-.425,.43,.8344,-.425,.43,.838,-.4214,.43,.838,-.2186,.43,.8344,-.215,.43,.8016,-.215,.43,.798,-.2186,.5,.8016,-.425,.5,.798,-.4214,.5,.798,-.2186,.5,.8016,-.215,.5,.8344,-.215,.5,.838,-.2186,.5,.838,-.4214,.5,.8344,-.425,.58,.798,-.4214,.58,.8016,-.425,.58,.8344,-.425,.58,.838,-.4214,.58,.838,-.2186,.58,.8344,-.215,.58,.8016,-.215,.58,.798,-.2186,.65,.8016,-.425,.65,.798,-.4214,.65,.798,-.2186,.65,.8016,-.215,.65,.8344,-.215,.65,.838,-.2186,.65,.838,-.4214,.65,.8344,-.425,.73,.798,-.4214,.73,.8016,-.425,.73,.8344,-.425,.73,.838,-.4214,.73,.838,-.2186,.73,.8344,-.215,.73,.8016,-.215,.73,.798,-.2186],[0,1,2,2,3,4,4,5,6,6,7,0,0,2,4,4,6,0,8,9,10,10,11,12,12,13,14,14,15,8,8,10,12,12,14,8,0,7,10,0,10,9,7,6,11,7,11,10,6,5,12,6,12,11,5,4,13,5,13,12,4,3,14,4,14,13,3,2,15,3,15,14,2,1,8,2,8,15,1,0,9,1,9,8,16,17,18,18,19,20,20,21,22,22,23,16,16,18,20,20,22,16,24,25,26,26,27,28,28,29,30,30,31,24,24,26,28,28,30,24,16,23,26,16,26,25,23,22,27,23,27,26,22,21,28,22,28,27,21,20,29,21,29,28,20,19,30,20,30,29,19,18,31,19,31,30,18,17,24,18,24,31,17,16,25,17,25,24,32,33,34,34,35,36,36,37,38,38,39,32,32,34,36,36,38,32,40,41,42,42,43,44,44,45,46,46,47,40,40,42,44,44,46,40,32,39,42,32,42,41,39,38,43,39,43,42,38,37,44,38,44,43,37,36,45,37,45,44,36,35,46,36,46,45,35,34,47,35,47,46,34,33,40,34,40,47,33,32,41,33,41,40,48,49,50,50,51,52,52,53,54,54,55,48,48,50,52,52,54,48,56,57,58,58,59,60,60,61,62,62,63,56,56,58,60,60,62,56,48,55,58,48,58,57,55,54,59,55,59,58,54,53,60,54,60,59,53,52,61,53,61,60,52,51,62,52,62,61,51,50,63,51,63,62,50,49,56,50,56,63,49,48,57,49,57,56,64,65,66,66,67,68,68,69,70,70,71,64,64,66,68,68,70,64,72,73,74,74,75,76,76,77,78,78,79,72,72,74,76,76,78,72,64,71,74,64,74,73,71,70,75,71,75,74,70,69,76,70,76,75,69,68,77,69,77,76,68,67,78,68,78,77,67,66,79,67,79,78,66,65,72,66,72,79,65,64,73,65,73,72,80,81,82,82,83,84,84,85,86,86,87,80,80,82,84,84,86,80,88,89,90,90,91,92,92,93,94,94,95,88,88,90,92,92,94,88,80,87,90,80,90,89,87,86,91,87,91,90,86,85,92,86,92,91,85,84,93,85,93,92,84,83,94,84,94,93,83,82,95,83,95,94,82,81,88,82,88,95,81,80,89,81,89,88,96,97,98,98,99,100,100,101,102,102,103,96,96,98,100,100,102,96,104,105,106,106,107,108,108,109,110,110,111,104,104,106,108,108,110,104,96,103,106,96,106,105,103,102,107,103,107,106,102,101,108,102,108,107,101,100,109,101,109,108,100,99,110,100,110,109,99,98,111,99,111,110,98,97,104,98,104,111,97,96,105,97,105,104,112,113,114,114,115,116,116,117,118,118,119,112,112,114,116,116,118,112,120,121,122,122,123,124,124,125,126,126,127,120,120,122,124,124,126,120,112,119,122,112,122,121,119,118,123,119,123,122,118,117,124,118,124,123,117,116,125,117,125,124,116,115,126,116,126,125,115,114,127,115,127,126,114,113,120,114,120,127,113,112,121,113,121,120]],dark:[[-1.1,-.535,-.72,-1.1,-.61,-.645,-1.1,-.61,-.495,-1.1,-.535,-.42,-1.1,.535,-.42,-1.1,.61,-.495,-1.1,.61,-.645,-1.1,.535,-.72,1.1,-.61,-.645,1.1,-.535,-.72,1.1,.535,-.72,1.1,.61,-.645,1.1,.61,-.495,1.1,.535,-.42,1.1,-.535,-.42,1.1,-.61,-.495,-.69,-.5,.62,-.69,-.56,.68,-.69,-.56,.8,-.69,-.5,.86,-.69,.5,.86,-.69,.56,.8,-.69,.56,.68,-.69,.5,.62,.69,-.56,.68,.69,-.5,.62,.69,.5,.62,.69,.56,.68,.69,.56,.8,.69,.5,.86,.69,-.5,.86,.69,-.56,.8,-1.15,-.95,-.47,-.37,-.95,-.45,-.37,-.95,.46,-.5,-.95,.69,-.89,-.95,.69,-1.15,-.95,.48,-.37,-.79,-.45,-1.15,-.79,-.47,-1.15,-.79,.48,-.89,-.79,.69,-.5,-.79,.69,-.37,-.79,.46,-1.15,.79,-.47,-.37,.79,-.45,-.37,.79,.46,-.5,.79,.69,-.89,.79,.69,-1.15,.79,.48,-.37,.95,-.45,-1.15,.95,-.47,-1.15,.95,.48,-.89,.95,.69,-.5,.95,.69,-.37,.95,.46],[0,1,2,2,3,4,4,5,6,6,7,0,0,2,4,4,6,0,8,9,10,10,11,12,12,13,14,14,15,8,8,10,12,12,14,8,0,7,10,0,10,9,7,6,11,7,11,10,6,5,12,6,12,11,5,4,13,5,13,12,4,3,14,4,14,13,3,2,15,3,15,14,2,1,8,2,8,15,1,0,9,1,9,8,16,17,18,18,19,20,20,21,22,22,23,16,16,18,20,20,22,16,24,25,26,26,27,28,28,29,30,30,31,24,24,26,28,28,30,24,16,23,26,16,26,25,23,22,27,23,27,26,22,21,28,22,28,27,21,20,29,21,29,28,20,19,30,20,30,29,19,18,31,19,31,30,18,17,24,18,24,31,17,16,25,17,25,24,32,33,34,34,35,36,36,37,32,34,36,32,38,39,40,40,41,42,42,43,38,40,42,38,32,37,40,32,40,39,37,36,41,37,41,40,36,35,42,36,42,41,35,34,43,35,43,42,34,33,38,34,38,43,33,32,39,33,39,38,44,45,46,46,47,48,48,49,44,46,48,44,50,51,52,52,53,54,54,55,50,52,54,50,44,49,52,44,52,51,49,48,53,49,53,52,48,47,54,48,54,53,47,46,55,47,55,54,46,45,50,46,50,55,45,44,51,45,51,50]],joint:[[-1.35,-.518,-.59,-1.35,-.7,-.408,-1.35,-.7,.488,-1.35,-.518,.67,-1.35,.518,.67,-1.35,.7,.488,-1.35,.7,-.408,-1.35,.518,-.59,1.45,-.41,-.2034,1.45,-.3034,-.31,1.45,.3034,-.31,1.45,.41,-.2034,1.45,.41,.3034,1.45,.3034,.41,1.45,-.3034,.41,1.45,-.41,.3034,-1.21,.5402,-.63,-1.21,-.5402,-.63,-1.21,.73,-.4402,-1.21,.73,.5102,-1.21,.5402,.7,-1.21,-.5402,.7,-1.21,-.73,.5102,-1.21,-.73,-.4402,1.07,.5476,-.63,1.07,-.5476,-.63,1.07,.74,-.4376,1.07,.74,.5076,1.07,.5476,.7,1.07,-.5476,.7,1.07,-.74,.5076,1.07,-.74,-.4376,1.4,.3404,-.36,1.4,-.3404,-.36,1.4,.46,-.2404,1.4,.46,.3404,1.4,.3404,.46,1.4,-.3404,.46,1.4,-.46,.3404,1.4,-.46,-.2404,-1.3525,-.5781,-.605,-1.3525,-.705,-.4781,-1.3525,-.705,.4981,-1.3525,-.5781,.625,-1.3525,.5781,.625,-1.3525,.705,.4981,-1.3525,.705,-.4781,-1.3525,.5781,-.605,-1.2675,-.705,-.4781,-1.2675,-.5781,-.605,-1.2675,.5781,-.605,-1.2675,.705,-.4781,-1.2675,.705,.4981,-1.2675,.5781,.625,-1.2675,-.5781,.625,-1.2675,-.705,.4981],[0,1,2,2,3,4,4,5,6,6,7,0,0,2,4,4,6,0,8,9,10,10,11,12,12,13,14,14,15,8,8,10,12,12,14,8,0,7,16,0,16,17,7,6,18,7,18,16,6,5,19,6,19,18,5,4,20,5,20,19,4,3,21,4,21,20,3,2,22,3,22,21,2,1,23,2,23,22,1,0,17,1,17,23,17,16,24,17,24,25,16,18,26,16,26,24,18,19,27,18,27,26,19,20,28,19,28,27,20,21,29,20,29,28,21,22,30,21,30,29,22,23,31,22,31,30,23,17,25,23,25,31,25,24,32,25,32,33,24,26,34,24,34,32,26,27,35,26,35,34,27,28,36,27,36,35,28,29,37,28,37,36,29,30,38,29,38,37,30,31,39,30,39,38,31,25,33,31,33,39,33,32,10,33,10,9,32,34,11,32,11,10,34,35,12,34,12,11,35,36,13,35,13,12,36,37,14,36,14,13,37,38,15,37,15,14,38,39,8,38,8,15,39,33,9,39,9,8,40,41,42,42,43,44,44,45,46,46,47,40,40,42,44,44,46,40,48,49,50,50,51,52,52,53,54,54,55,48,48,50,52,52,54,48,40,47,50,40,50,49,47,46,51,47,51,50,46,45,52,46,52,51,45,44,53,45,53,52,44,43,54,44,54,53,43,42,55,43,55,54,42,41,48,42,48,55,41,40,49,41,49,48]],paint:[[-1.105,-.9764,.16,-1.105,-.98,.1636,-1.105,-.98,.3564,-1.105,-.9764,.36,-1.105,-.9436,.36,-1.105,-.94,.3564,-1.105,-.94,.1636,-1.105,-.9436,.16,-.555,-.98,.1636,-.555,-.9764,.16,-.555,-.9436,.16,-.555,-.94,.1636,-.555,-.94,.3564,-.555,-.9436,.36,-.555,-.9764,.36,-.555,-.98,.3564,-1.105,.9436,.16,-1.105,.94,.1636,-1.105,.94,.3564,-1.105,.9436,.36,-1.105,.9764,.36,-1.105,.98,.3564,-1.105,.98,.1636,-1.105,.9764,.16,-.555,.94,.1636,-.555,.9436,.16,-.555,.9764,.16,-.555,.98,.1636,-.555,.98,.3564,-.555,.9764,.36,-.555,.9436,.36,-.555,.94,.3564,-1.045,-.579,.765,-1.045,-.59,.776,-1.045,-.59,.798,-1.045,-.579,.809,-1.045,.579,.809,-1.045,.59,.798,-1.045,.59,.776,-1.045,.579,.765,-.775,-.59,.776,-.775,-.579,.765,-.775,.579,.765,-.775,.59,.776,-.775,.59,.798,-.775,.579,.809,-.775,-.579,.809,-.775,-.59,.798],[0,1,2,2,3,4,4,5,6,6,7,0,0,2,4,4,6,0,8,9,10,10,11,12,12,13,14,14,15,8,8,10,12,12,14,8,0,7,10,0,10,9,7,6,11,7,11,10,6,5,12,6,12,11,5,4,13,5,13,12,4,3,14,4,14,13,3,2,15,3,15,14,2,1,8,2,8,15,1,0,9,1,9,8,16,17,18,18,19,20,20,21,22,22,23,16,16,18,20,20,22,16,24,25,26,26,27,28,28,29,30,30,31,24,24,26,28,28,30,24,16,23,26,16,26,25,23,22,27,23,27,26,22,21,28,22,28,27,21,20,29,21,29,28,20,19,30,20,30,29,19,18,31,19,31,30,18,17,24,18,24,31,17,16,25,17,25,24,32,33,34,34,35,36,36,37,38,38,39,32,32,34,36,36,38,32,40,41,42,42,43,44,44,45,46,46,47,40,40,42,44,44,46,40,32,39,42,32,42,41,39,38,43,39,43,42,38,37,44,38,44,43,37,36,45,37,45,44,36,35,46,36,46,45,35,34,47,35,47,46,34,33,40,34,40,47,33,32,41,33,41,40]],shell:[[-1.28,-.5328,-.52,-1.28,-.72,-.3328,-1.28,-.72,.4928,-1.28,-.5328,.68,-1.28,.5328,.68,-1.28,.72,.4928,-1.28,.72,-.3328,-1.28,.5328,-.52,-.4,-.8,-.332,-.4,-.592,-.54,-.4,.592,-.54,-.4,.8,-.332,-.4,.8,.482,-.4,.592,.69,-.4,-.592,.69,-.4,-.8,.482,-1.07,.6438,-.62,-1.07,-.6438,-.62,-1.07,.87,-.3938,-1.07,.87,.5638,-1.07,.6438,.79,-1.07,-.6438,.79,-1.07,-.87,.5638,-1.07,-.87,-.3938,-.52,.6586,-.62,-.52,-.6586,-.62,-.52,.89,-.3886,-.52,.89,.5686,-.52,.6586,.8,-.52,-.6586,.8,-.52,-.89,.5686,-.52,-.89,-.3886,-.365,-.6576,.62,-.365,-.69,.6524,-.365,-.69,.8076,-.365,-.6576,.84,-.365,-.3624,.84,-.365,-.33,.8076,-.365,-.33,.6524,-.365,-.3624,.62,.865,-.69,.6524,.865,-.6576,.62,.865,-.3624,.62,.865,-.33,.6524,.865,-.33,.8076,.865,-.3624,.84,.865,-.6576,.84,.865,-.69,.8076,-.365,.3624,.62,-.365,.33,.6524,-.365,.33,.8076,-.365,.3624,.84,-.365,.6576,.84,-.365,.69,.8076,-.365,.69,.6524,-.365,.6576,.62,.865,.33,.6524,.865,.3624,.62,.865,.6576,.62,.865,.69,.6524,.865,.69,.8076,.865,.6576,.84,.865,.3624,.84,.865,.33,.8076],[0,1,2,2,3,4,4,5,6,6,7,0,0,2,4,4,6,0,8,9,10,10,11,12,12,13,14,14,15,8,8,10,12,12,14,8,0,7,16,0,16,17,7,6,18,7,18,16,6,5,19,6,19,18,5,4,20,5,20,19,4,3,21,4,21,20,3,2,22,3,22,21,2,1,23,2,23,22,1,0,17,1,17,23,17,16,24,17,24,25,16,18,26,16,26,24,18,19,27,18,27,26,19,20,28,19,28,27,20,21,29,20,29,28,21,22,30,21,30,29,22,23,31,22,31,30,23,17,25,23,25,31,25,24,10,25,10,9,24,26,11,24,11,10,26,27,12,26,12,11,27,28,13,27,13,12,28,29,14,28,14,13,29,30,15,29,15,14,30,31,8,30,8,15,31,25,9,31,9,8,32,33,34,34,35,36,36,37,38,38,39,32,32,34,36,36,38,32,40,41,42,42,43,44,44,45,46,46,47,40,40,42,44,44,46,40,32,39,42,32,42,41,39,38,43,39,43,42,38,37,44,38,44,43,37,36,45,37,45,44,36,35,46,36,46,45,35,34,47,35,47,46,34,33,40,34,40,47,33,32,41,33,41,40,48,49,50,50,51,52,52,53,54,54,55,48,48,50,52,52,54,48,56,57,58,58,59,60,60,61,62,62,63,56,56,58,60,60,62,56,48,55,58,48,58,57,55,54,59,55,59,58,54,53,60,54,60,59,53,52,61,53,61,60,52,51,62,52,62,61,51,50,63,51,63,62,50,49,56,50,56,63,49,48,57,49,57,56]],trim:[[-.38,-.5772,-.52,-.38,-.78,-.3172,-.38,-.78,.4572,-.38,-.5772,.66,-.38,.5772,.66,-.38,.78,.4572,-.38,.78,-.3172,-.38,.5772,-.52,1.35,-.46,-.2004,1.35,-.3404,-.32,1.35,.3404,-.32,1.35,.46,-.2004,1.35,.46,.3204,1.35,.3404,.44,1.35,-.3404,.44,1.35,-.46,.3204,.57,.6142,-.55,.57,-.6142,-.55,.57,.83,-.3342,.57,.83,.5142,.57,.6142,.73,.57,-.6142,.73,.57,-.83,.5142,.57,-.83,-.3342,1.04,.5698,-.47,1.04,-.5698,-.47,1.04,.77,-.2698,1.04,.77,.4098,1.04,.5698,.61,1.04,-.5698,.61,1.04,-.77,.4098,1.04,-.77,-.2698,-.07,-.8761,-.56,-.07,-.895,-.5411,-.07,-.895,.0011,-.07,-.8761,.02,-.07,-.7039,.02,-.07,-.685,.0011,-.07,-.685,-.5411,-.07,-.7039,-.56,.21,-.895,-.5411,.21,-.8761,-.56,.21,-.7039,-.56,.21,-.685,-.5411,.21,-.685,.0011,.21,-.7039,.02,.21,-.8761,.02,.21,-.895,.0011,.25,-.8761,-.56,.25,-.895,-.5411,.25,-.895,.0011,.25,-.8761,.02,.25,-.7039,.02,.25,-.685,.0011,.25,-.685,-.5411,.25,-.7039,-.56,.53,-.895,-.5411,.53,-.8761,-.56,.53,-.7039,-.56,.53,-.685,-.5411,.53,-.685,.0011,.53,-.7039,.02,.53,-.8761,.02,.53,-.895,.0011,.57,-.8761,-.56,.57,-.895,-.5411,.57,-.895,.0011,.57,-.8761,.02,.57,-.7039,.02,.57,-.685,.0011,.57,-.685,-.5411,.57,-.7039,-.56,.85,-.895,-.5411,.85,-.8761,-.56,.85,-.7039,-.56,.85,-.685,-.5411,.85,-.685,.0011,.85,-.7039,.02,.85,-.8761,.02,.85,-.895,.0011,-.07,.7039,-.56,-.07,.685,-.5411,-.07,.685,.0011,-.07,.7039,.02,-.07,.8761,.02,-.07,.895,.0011,-.07,.895,-.5411,-.07,.8761,-.56,.21,.685,-.5411,.21,.7039,-.56,.21,.8761,-.56,.21,.895,-.5411,.21,.895,.0011,.21,.8761,.02,.21,.7039,.02,.21,.685,.0011,.25,.7039,-.56,.25,.685,-.5411,.25,.685,.0011,.25,.7039,.02,.25,.8761,.02,.25,.895,.0011,.25,.895,-.5411,.25,.8761,-.56,.53,.685,-.5411,.53,.7039,-.56,.53,.8761,-.56,.53,.895,-.5411,.53,.895,.0011,.53,.8761,.02,.53,.7039,.02,.53,.685,.0011,.57,.7039,-.56,.57,.685,-.5411,.57,.685,.0011,.57,.7039,.02,.57,.8761,.02,.57,.895,.0011,.57,.895,-.5411,.57,.8761,-.56,.85,.685,-.5411,.85,.7039,-.56,.85,.8761,-.56,.85,.895,-.5411,.85,.895,.0011,.85,.8761,.02,.85,.7039,.02,.85,.685,.0011],[0,1,2,2,3,4,4,5,6,6,7,0,0,2,4,4,6,0,8,9,10,10,11,12,12,13,14,14,15,8,8,10,12,12,14,8,0,7,16,0,16,17,7,6,18,7,18,16,6,5,19,6,19,18,5,4,20,5,20,19,4,3,21,4,21,20,3,2,22,3,22,21,2,1,23,2,23,22,1,0,17,1,17,23,17,16,24,17,24,25,16,18,26,16,26,24,18,19,27,18,27,26,19,20,28,19,28,27,20,21,29,20,29,28,21,22,30,21,30,29,22,23,31,22,31,30,23,17,25,23,25,31,25,24,10,25,10,9,24,26,11,24,11,10,26,27,12,26,12,11,27,28,13,27,13,12,28,29,14,28,14,13,29,30,15,29,15,14,30,31,8,30,8,15,31,25,9,31,9,8,32,33,34,34,35,36,36,37,38,38,39,32,32,34,36,36,38,32,40,41,42,42,43,44,44,45,46,46,47,40,40,42,44,44,46,40,32,39,42,32,42,41,39,38,43,39,43,42,38,37,44,38,44,43,37,36,45,37,45,44,36,35,46,36,46,45,35,34,47,35,47,46,34,33,40,34,40,47,33,32,41,33,41,40,48,49,50,50,51,52,52,53,54,54,55,48,48,50,52,52,54,48,56,57,58,58,59,60,60,61,62,62,63,56,56,58,60,60,62,56,48,55,58,48,58,57,55,54,59,55,59,58,54,53,60,54,60,59,53,52,61,53,61,60,52,51,62,52,62,61,51,50,63,51,63,62,50,49,56,50,56,63,49,48,57,49,57,56,64,65,66,66,67,68,68,69,70,70,71,64,64,66,68,68,70,64,72,73,74,74,75,76,76,77,78,78,79,72,72,74,76,76,78,72,64,71,74,64,74,73,71,70,75,71,75,74,70,69,76,70,76,75,69,68,77,69,77,76,68,67,78,68,78,77,67,66,79,67,79,78,66,65,72,66,72,79,65,64,73,65,73,72,80,81,82,82,83,84,84,85,86,86,87,80,80,82,84,84,86,80,88,89,90,90,91,92,92,93,94,94,95,88,88,90,92,92,94,88,80,87,90,80,90,89,87,86,91,87,91,90,86,85,92,86,92,91,85,84,93,85,93,92,84,83,94,84,94,93,83,82,95,83,95,94,82,81,88,82,88,95,81,80,89,81,89,88,96,97,98,98,99,100,100,101,102,102,103,96,96,98,100,100,102,96,104,105,106,106,107,108,108,109,110,110,111,104,104,106,108,108,110,104,96,103,106,96,106,105,103,102,107,103,107,106,102,101,108,102,108,107,101,100,109,101,109,108,100,99,110,100,110,109,99,98,111,99,111,110,98,97,104,98,104,111,97,96,105,97,105,104,112,113,114,114,115,116,116,117,118,118,119,112,112,114,116,116,118,112,120,121,122,122,123,124,124,125,126,126,127,120,120,122,124,124,126,120,112,119,122,112,122,121,119,118,123,119,123,122,118,117,124,118,124,123,117,116,125,117,125,124,116,115,126,116,126,125,115,114,127,115,127,126,114,113,120,114,120,127,113,112,121,113,121,120]]},vista:{dark:[[-2.44,-.2368,-.39,-2.44,-.32,-.3324,-2.44,-.32,-.2676,-2.44,-.2368,-.21,-2.44,.2368,-.21,-2.44,.32,-.2676,-2.44,.32,-.3324,-2.44,.2368,-.39,0,-.69,-.3906,0,-.5106,-.57,0,.5106,-.57,0,.69,-.3906,0,.69,.0606,0,.5106,.24,0,-.5106,.24,0,-.69,.0606,-2.12,.44992,-.57,-2.12,-.44992,-.57,-2.12,.608,-.426,-2.12,.608,-.264,-2.12,.44992,-.12,-2.12,-.44992,-.12,-2.12,-.608,-.264,-2.12,-.608,-.426,-.65,.5624,-.64,-.65,-.5624,-.64,-.65,.76,-.4424,-.65,.76,-.1676,-.65,.5624,.03,-.65,-.5624,.03,-.65,-.76,-.1676,-.65,-.76,-.4424],[0,1,2,2,3,4,4,5,6,6,7,0,0,2,4,4,6,0,8,9,10,10,11,12,12,13,14,14,15,8,8,10,12,12,14,8,0,7,16,0,16,17,7,6,18,7,18,16,6,5,19,6,19,18,5,4,20,5,20,19,4,3,21,4,21,20,3,2,22,3,22,21,2,1,23,2,23,22,1,0,17,1,17,23,17,16,24,17,24,25,16,18,26,16,26,24,18,19,27,18,27,26,19,20,28,19,28,27,20,21,29,20,29,28,21,22,30,21,30,29,22,23,31,22,31,30,23,17,25,23,25,31,25,24,10,25,10,9,24,26,11,24,11,10,26,27,12,26,12,11,27,28,13,27,13,12,28,29,14,28,14,13,29,30,15,29,15,14,30,31,8,30,8,15,31,25,9,31,9,8]],glass:[[-2.13,-.38806,-.095,-2.13,-.5624,-.0822,-2.13,-.5624,-.0678,-2.13,-.38806,-.055,-2.13,.38806,-.055,-2.13,.5624,-.0678,-2.13,.5624,-.0822,-2.13,.38806,-.095,-.2,-.77,.2982,-.2,-.5313,.095,-.2,.5313,.095,-.2,.77,.2982,-.2,.77,.5268,-.2,.5313,.73,-.2,-.5313,.73,-.2,-.77,.5268,-.78,.54234,.008,-.78,-.54234,.008,-.78,.786,.22912,-.78,.786,.47788,-.78,.54234,.699,-.78,-.54234,.699,-.78,-.786,.47788,-.78,-.786,.22912],[0,1,2,2,3,4,4,5,6,6,7,0,0,2,4,4,6,0,8,9,10,10,11,12,12,13,14,14,15,8,8,10,12,12,14,8,0,7,16,0,16,17,7,6,18,7,18,16,6,5,19,6,19,18,5,4,20,5,20,19,4,3,21,4,21,20,3,2,22,3,22,21,2,1,23,2,23,22,1,0,17,1,17,23,17,16,10,17,10,9,16,18,11,16,11,10,18,19,12,18,12,11,19,20,13,19,13,12,20,21,14,20,14,13,21,22,15,21,15,14,22,23,8,22,8,15,23,17,9,23,9,8]],ice:[[-2.30178,-.46107,-.19107,-2.29709,-.45594,-.20379,-2.29586,-.45726,-.21817,-2.29841,-.46467,-.23036,-2.30408,-.47619,-.2371,-2.31133,-.48872,-.23657,-2.31822,-.49893,-.22893,-2.32291,-.50406,-.21621,-2.32414,-.50274,-.20183,-2.32158,-.49533,-.18963,-2.31592,-.48381,-.1829,-2.30867,-.47128,-.18343,-2.00709,-.62194,-.16379,-2.01178,-.62707,-.15107,-2.01867,-.63728,-.14343,-2.02592,-.64981,-.1429,-2.03158,-.66133,-.14964,-2.03414,-.66874,-.16183,-2.03291,-.67006,-.17621,-2.02822,-.66493,-.18893,-2.02133,-.65472,-.19657,-2.01408,-.64219,-.1971,-2.00841,-.63067,-.19037,-2.00586,-.62326,-.17817,-2.32257,.49769,-.19231,-2.3242,.50369,-.2054,-2.32202,.50334,-.21973,-2.31662,.49674,-.23145,-2.30945,.48565,-.23742,-2.30243,.47305,-.23604,-2.29743,.46231,-.22769,-2.2958,.45631,-.2146,-2.29798,.45666,-.20027,-2.30338,.46326,-.18855,-2.31055,.47435,-.18258,-2.31757,.48695,-.18396,-2.0342,.66969,-.1654,-2.03257,.66369,-.15231,-2.02757,.65295,-.14396,-2.02055,.64035,-.14258,-2.01338,.62926,-.14855,-2.00798,.62266,-.16027,-2.0058,.62231,-.1746,-2.00743,.62831,-.18769,-2.01243,.63905,-.19604,-2.01945,.65165,-.19742,-2.02662,.66274,-.19145,-2.03202,.66934,-.17973,-2.541,-.111,-.283,-2.541,-.12,-.274,-2.541,-.12,-.256,-2.541,-.111,-.247,-2.541,.111,-.247,-2.541,.12,-.256,-2.541,.12,-.274,-2.541,.111,-.283,-2.525,-.12,-.274,-2.525,-.111,-.283,-2.525,.111,-.283,-2.525,.12,-.274,-2.525,.12,-.256,-2.525,.111,-.247,-2.525,-.111,-.247,-2.525,-.12,-.256],[0,1,2,2,3,4,4,5,6,6,7,8,8,9,10,10,11,0,0,2,4,4,6,8,8,10,0,4,8,0,12,13,14,14,15,16,16,17,18,18,19,20,20,21,22,22,23,12,12,14,16,16,18,20,20,22,12,16,20,12,0,11,14,0,14,13,11,10,15,11,15,14,10,9,16,10,16,15,9,8,17,9,17,16,8,7,18,8,18,17,7,6,19,7,19,18,6,5,20,6,20,19,5,4,21,5,21,20,4,3,22,4,22,21,3,2,23,3,23,22,2,1,12,2,12,23,1,0,13,1,13,12,24,25,26,26,27,28,28,29,30,30,31,32,32,33,34,34,35,24,24,26,28,28,30,32,32,34,24,28,32,24,36,37,38,38,39,40,40,41,42,42,43,44,44,45,46,46,47,36,36,38,40,40,42,44,44,46,36,40,44,36,24,35,38,24,38,37,35,34,39,35,39,38,34,33,40,34,40,39,33,32,41,33,41,40,32,31,42,32,42,41,31,30,43,31,43,42,30,29,44,30,44,43,29,28,45,29,45,44,28,27,46,28,46,45,27,26,47,27,47,46,26,25,36,26,36,47,25,24,37,25,37,36,48,49,50,50,51,52,52,53,54,54,55,48,48,50,52,52,54,48,56,57,58,58,59,60,60,61,62,62,63,56,56,58,60,60,62,56,48,55,58,48,58,57,55,54,59,55,59,58,54,53,60,54,60,59,53,52,61,53,61,60,52,51,62,52,62,61,51,50,63,51,63,62,50,49,56,50,56,63,49,48,57,49,57,56]],joint:[[-2.18,-.36662,-.15,-2.18,-.5472,-.1308,-2.18,-.5472,-.1092,-2.18,-.36662,-.09,-2.18,.36662,-.09,-2.18,.5472,-.1092,-2.18,.5472,-.1308,-2.18,.36662,-.15,0,-.69,.212,0,-.4623,.02,0,.4623,.02,0,.69,.212,0,.69,.428,0,.4623,.62,0,-.4623,.62,0,-.69,.428,-.78,.5092,-.04,-.78,-.5092,-.04,-.78,.76,.1808,-.78,.76,.4292,-.78,.5092,.65,-.78,-.5092,.65,-.78,-.76,.4292,-.78,-.76,.1808,-.24,.4958,.04,-.24,-.4958,.04,-.24,.74,.2416,-.24,.74,.4684,-.24,.4958,.67,-.24,-.4958,.67,-.24,-.74,.4684,-.24,-.74,.2416,-.7539,-.7609,.00694,-.74359,-.77673,.01243,-.74303,-.7953,.01888,-.75238,-.81165,.02456,-.76913,-.8214,.02794,-.78879,-.82193,.02812,-.8061,-.8131,.02506,-.81641,-.79727,.01957,-.81697,-.7787,.01312,-.80762,-.76235,.00744,-.79087,-.7526,.00406,-.77121,-.75207,.00388,-.74359,-.53693,.70343,-.7539,-.5211,.69794,-.77121,-.51227,.69488,-.79087,-.5128,.69506,-.80762,-.52255,.69844,-.81697,-.5389,.70412,-.81641,-.55747,.71057,-.8061,-.5733,.71606,-.78879,-.58213,.71912,-.76913,-.5816,.71894,-.75238,-.57185,.71556,-.74303,-.5555,.70988,-.7539,.8131,.02506,-.74359,.79727,.01957,-.74303,.7787,.01312,-.75238,.76235,.00744,-.76913,.7526,.00406,-.78879,.75207,.00388,-.8061,.7609,.00694,-.81641,.77673,.01243,-.81697,.7953,.01888,-.80762,.81165,.02456,-.79087,.8214,.02794,-.77121,.82193,.02812,-.74359,.55747,.71057,-.7539,.5733,.71606,-.77121,.58213,.71912,-.79087,.5816,.71894,-.80762,.57185,.71556,-.81697,.5555,.70988,-.81641,.53693,.70343,-.8061,.5211,.69794,-.78879,.51227,.69488,-.76913,.5128,.69506,-.75238,.52255,.69844,-.74303,.5389,.70412,-2.14229,.02166,-.02834,-2.1353,.0312,-.04066,-2.12689,.03239,-.05548,-2.11931,.0249,-.06884,-2.1146,.01074,-.07714,-2.11401,-.00631,-.07817,-2.11771,-.02166,-.07166,-2.1247,-.0312,-.05934,-2.13311,-.03239,-.04452,-2.14069,-.0249,-.03116,-2.1454,-.01074,-.02286,-2.14599,.00631,-.02183,-.7853,.0312,.72534,-.79229,.02166,.73766,-.79599,.00631,.74417,-.7954,-.01074,.74314,-.79069,-.0249,.73484,-.78311,-.03239,.72148,-.7747,-.0312,.70666,-.76771,-.02166,.69434,-.76401,-.00631,.68783,-.7646,.01074,.68886,-.76931,.0249,.69716,-.77689,.03239,.71052,-2.526,-.15775,-.3185,-2.526,-.1825,-.29375,-2.526,-.1825,-.24425,-2.526,-.15775,-.2195,-2.526,.15775,-.2195,-2.526,.1825,-.24425,-2.526,.1825,-.29375,-2.526,.15775,-.3185,-2.496,-.1825,-.29375,-2.496,-.15775,-.3185,-2.496,.15775,-.3185,-2.496,.1825,-.29375,-2.496,.1825,-.24425,-2.496,.15775,-.2195,-2.496,-.15775,-.2195,-2.496,-.1825,-.24425],[0,1,2,2,3,4,4,5,6,6,7,0,0,2,4,4,6,0,8,9,10,10,11,12,12,13,14,14,15,8,8,10,12,12,14,8,0,7,16,0,16,17,7,6,18,7,18,16,6,5,19,6,19,18,5,4,20,5,20,19,4,3,21,4,21,20,3,2,22,3,22,21,2,1,23,2,23,22,1,0,17,1,17,23,17,16,24,17,24,25,16,18,26,16,26,24,18,19,27,18,27,26,19,20,28,19,28,27,20,21,29,20,29,28,21,22,30,21,30,29,22,23,31,22,31,30,23,17,25,23,25,31,25,24,10,25,10,9,24,26,11,24,11,10,26,27,12,26,12,11,27,28,13,27,13,12,28,29,14,28,14,13,29,30,15,29,15,14,30,31,8,30,8,15,31,25,9,31,9,8,32,33,34,34,35,36,36,37,38,38,39,40,40,41,42,42,43,32,32,34,36,36,38,40,40,42,32,36,40,32,44,45,46,46,47,48,48,49,50,50,51,52,52,53,54,54,55,44,44,46,48,48,50,52,52,54,44,48,52,44,32,43,46,32,46,45,43,42,47,43,47,46,42,41,48,42,48,47,41,40,49,41,49,48,40,39,50,40,50,49,39,38,51,39,51,50,38,37,52,38,52,51,37,36,53,37,53,52,36,35,54,36,54,53,35,34,55,35,55,54,34,33,44,34,44,55,33,32,45,33,45,44,56,57,58,58,59,60,60,61,62,62,63,64,64,65,66,66,67,56,56,58,60,60,62,64,64,66,56,60,64,56,68,69,70,70,71,72,72,73,74,74,75,76,76,77,78,78,79,68,68,70,72,72,74,76,76,78,68,72,76,68,56,67,70,56,70,69,67,66,71,67,71,70,66,65,72,66,72,71,65,64,73,65,73,72,64,63,74,64,74,73,63,62,75,63,75,74,62,61,76,62,76,75,61,60,77,61,77,76,60,59,78,60,78,77,59,58,79,59,79,78,58,57,68,58,68,79,57,56,69,57,69,68,80,81,82,82,83,84,84,85,86,86,87,88,88,89,90,90,91,80,80,82,84,84,86,88,88,90,80,84,88,80,92,93,94,94,95,96,96,97,98,98,99,100,100,101,102,102,103,92,92,94,96,96,98,100,100,102,92,96,100,92,80,91,94,80,94,93,91,90,95,91,95,94,90,89,96,90,96,95,89,88,97,89,97,96,88,87,98,88,98,97,87,86,99,87,99,98,86,85,100,86,100,99,85,84,101,85,101,100,84,83,102,84,102,101,83,82,103,83,103,102,82,81,92,82,92,103,81,80,93,81,93,92,104,105,106,106,107,108,108,109,110,110,111,104,104,106,108,108,110,104,112,113,114,114,115,116,116,117,118,118,119,112,112,114,116,116,118,112,104,111,114,104,114,113,111,110,115,111,115,114,110,109,116,110,116,115,109,108,117,109,117,116,108,107,118,108,118,117,107,106,119,107,119,118,106,105,112,106,112,119,105,104,113,105,113,112]],paint:[[-2.506,-.22126,-.34,-2.506,-.299,-.292,-2.506,-.299,-.238,-2.506,-.22126,-.19,-2.506,.22126,-.19,-2.506,.299,-.238,-2.506,.299,-.292,-2.506,.22126,-.34,-2.305,-.49,-.3268,-2.305,-.3626,-.41,-2.305,.3626,-.41,-2.305,.49,-.3268,-2.305,.49,-.2332,-2.305,.3626,-.15,-2.305,-.3626,-.15,-2.305,-.49,-.2332],[0,1,2,2,3,4,4,5,6,6,7,0,0,2,4,4,6,0,8,9,10,10,11,12,12,13,14,14,15,8,8,10,12,12,14,8,0,7,10,0,10,9,7,6,11,7,11,10,6,5,12,6,12,11,5,4,13,5,13,12,4,3,14,4,14,13,3,2,15,3,15,14,2,1,8,2,8,15,1,0,9,1,9,8]],shell:[[-2.48,-.2146,-.34,-2.48,-.29,-.2984,-2.48,-.29,-.2516,-2.48,-.2146,-.21,-2.48,.2146,-.21,-2.48,.29,-.2516,-2.48,.29,-.2984,-2.48,.2146,-.34,-.06,-.75,-.2912,-.06,-.555,-.48,-.06,.555,-.48,-.06,.75,-.2912,-.06,.75,-.0788,-.06,.555,.11,-.06,-.555,.11,-.06,-.75,-.0788,-2.18,.43867,-.48,-2.18,-.43867,-.48,-2.18,.5928,-.3648,-2.18,.5928,-.2352,-2.18,.43867,-.12,-2.18,-.43867,-.12,-2.18,-.5928,-.2352,-2.18,-.5928,-.3648,-.66,.58238,-.51,-.66,-.58238,-.51,-.66,.787,-.35,-.66,.787,-.17,-.66,.58238,-.01,-.66,-.58238,-.01,-.66,-.787,-.17,-.66,-.787,-.35,-.84,-.4144,.675,-.84,-.56,.68588,-.84,-.56,.69812,-.84,-.4144,.709,-.84,.4144,.709,-.84,.56,.69812,-.84,.56,.68588,-.84,.4144,.675,0,-.5,.6256,0,-.37,.6,0,.37,.6,0,.5,.6256,0,.5,.6544,0,.37,.68,0,-.37,.68,0,-.5,.6544,-.64,.444,.68,-.64,-.444,.68,-.64,.6,.7152,-.64,.6,.7548,-.64,.444,.79,-.64,-.444,.79,-.64,-.6,.7548,-.64,-.6,.7152,-.12,.407,.68,-.12,-.407,.68,-.12,.55,.712,-.12,.55,.748,-.12,.407,.78,-.12,-.407,.78,-.12,-.55,.748,-.12,-.55,.712],[0,1,2,2,3,4,4,5,6,6,7,0,0,2,4,4,6,0,8,9,10,10,11,12,12,13,14,14,15,8,8,10,12,12,14,8,0,7,16,0,16,17,7,6,18,7,18,16,6,5,19,6,19,18,5,4,20,5,20,19,4,3,21,4,21,20,3,2,22,3,22,21,2,1,23,2,23,22,1,0,17,1,17,23,17,16,24,17,24,25,16,18,26,16,26,24,18,19,27,18,27,26,19,20,28,19,28,27,20,21,29,20,29,28,21,22,30,21,30,29,22,23,31,22,31,30,23,17,25,23,25,31,25,24,10,25,10,9,24,26,11,24,11,10,26,27,12,26,12,11,27,28,13,27,13,12,28,29,14,28,14,13,29,30,15,29,15,14,30,31,8,30,8,15,31,25,9,31,9,8,32,33,34,34,35,36,36,37,38,38,39,32,32,34,36,36,38,32,40,41,42,42,43,44,44,45,46,46,47,40,40,42,44,44,46,40,32,39,48,32,48,49,39,38,50,39,50,48,38,37,51,38,51,50,37,36,52,37,52,51,36,35,53,36,53,52,35,34,54,35,54,53,34,33,55,34,55,54,33,32,49,33,49,55,49,48,56,49,56,57,48,50,58,48,58,56,50,51,59,50,59,58,51,52,60,51,60,59,52,53,61,52,61,60,53,54,62,53,62,61,54,55,63,54,63,62,55,49,57,55,57,63,57,56,42,57,42,41,56,58,43,56,43,42,58,59,44,58,44,43,59,60,45,59,45,44,60,61,46,60,46,45,61,62,47,61,47,46,62,63,40,62,40,47,63,57,41,63,41,40]],trim:[[-2.12845,-.53857,-.07377,-2.12671,-.53283,-.08405,-2.12585,-.53297,-.09593,-2.12611,-.53896,-.10621,-2.12741,-.54919,-.11216,-2.1294,-.56093,-.11216,-2.13155,-.57103,-.10623,-2.13329,-.57677,-.09595,-2.13415,-.57663,-.08407,-2.13389,-.57064,-.07379,-2.13259,-.56041,-.06784,-2.1306,-.54867,-.06784,-.77671,-.76203,.01595,-.77845,-.76777,.02623,-.7806,-.77787,.03216,-.78259,-.78961,.03216,-.78389,-.79984,.02621,-.78415,-.80583,.01593,-.78329,-.80597,.00405,-.78155,-.80023,-.00623,-.7794,-.79013,-.01216,-.77741,-.77839,-.01216,-.77611,-.76816,-.00621,-.77585,-.76217,.00407,-.17393,-.73893,.06579,-.1636,-.75471,.07136,-.16302,-.77325,.07792,-.17235,-.78958,.08369,-.18909,-.79932,.08713,-.20875,-.79987,.08732,-.22607,-.79107,.08421,-.2364,-.77529,.07864,-.23698,-.75675,.07208,-.22765,-.74042,.06631,-.21091,-.73068,.06287,-.19125,-.73013,.06268,-.1636,-.51971,.73636,-.17393,-.50393,.73079,-.19125,-.49513,.72768,-.21091,-.49568,.72787,-.22765,-.50542,.73131,-.23698,-.52175,.73708,-.2364,-.54029,.74364,-.22607,-.55607,.74921,-.20875,-.56487,.75232,-.18909,-.56432,.75213,-.17235,-.55458,.74869,-.16302,-.53825,.74292,-2.13391,.57083,-.07397,-2.13414,.5767,-.08433,-2.13326,.57671,-.0962,-2.13151,.57084,-.10641,-2.12935,.56068,-.11223,-2.12737,.54894,-.11209,-2.12609,.53877,-.10603,-2.12586,.5329,-.09567,-2.12674,.53289,-.0838,-2.12849,.53876,-.07359,-2.13065,.54892,-.06777,-2.13263,.56066,-.06791,-.78414,.8059,.01567,-.78391,.80003,.02603,-.78263,.78986,.03209,-.78065,.77812,.03223,-.77849,.76796,.02641,-.77674,.76209,.0162,-.77586,.7621,.00433,-.77609,.76797,-.00603,-.77737,.77814,-.01209,-.77935,.78988,-.01223,-.78151,.80004,-.00641,-.78326,.80591,.0038,-.17393,.79107,.08421,-.1636,.77529,.07864,-.16302,.75675,.07208,-.17235,.74042,.06631,-.18909,.73068,.06287,-.20875,.73013,.06268,-.22607,.73893,.06579,-.2364,.75471,.07136,-.23698,.77325,.07792,-.22765,.78958,.08369,-.21091,.79932,.08713,-.19125,.79987,.08732,-.1636,.54029,.74364,-.17393,.55607,.74921,-.19125,.56487,.75232,-.21091,.56432,.75213,-.22765,.55458,.74869,-.23698,.53825,.74292,-.2364,.51971,.73636,-.22607,.50393,.73079,-.20875,.49513,.72768,-.18909,.49568,.72787,-.17235,.50542,.73131,-.16302,.52175,.73708],[0,1,2,2,3,4,4,5,6,6,7,8,8,9,10,10,11,0,0,2,4,4,6,8,8,10,0,4,8,0,12,13,14,14,15,16,16,17,18,18,19,20,20,21,22,22,23,12,12,14,16,16,18,20,20,22,12,16,20,12,0,11,14,0,14,13,11,10,15,11,15,14,10,9,16,10,16,15,9,8,17,9,17,16,8,7,18,8,18,17,7,6,19,7,19,18,6,5,20,6,20,19,5,4,21,5,21,20,4,3,22,4,22,21,3,2,23,3,23,22,2,1,12,2,12,23,1,0,13,1,13,12,24,25,26,26,27,28,28,29,30,30,31,32,32,33,34,34,35,24,24,26,28,28,30,32,32,34,24,28,32,24,36,37,38,38,39,40,40,41,42,42,43,44,44,45,46,46,47,36,36,38,40,40,42,44,44,46,36,40,44,36,24,35,38,24,38,37,35,34,39,35,39,38,34,33,40,34,40,39,33,32,41,33,41,40,32,31,42,32,42,41,31,30,43,31,43,42,30,29,44,30,44,43,29,28,45,29,45,44,28,27,46,28,46,45,27,26,47,27,47,46,26,25,36,26,36,47,25,24,37,25,37,36,48,49,50,50,51,52,52,53,54,54,55,56,56,57,58,58,59,48,48,50,52,52,54,56,56,58,48,52,56,48,60,61,62,62,63,64,64,65,66,66,67,68,68,69,70,70,71,60,60,62,64,64,66,68,68,70,60,64,68,60,48,59,62,48,62,61,59,58,63,59,63,62,58,57,64,58,64,63,57,56,65,57,65,64,56,55,66,56,66,65,55,54,67,55,67,66,54,53,68,54,68,67,53,52,69,53,69,68,52,51,70,52,70,69,51,50,71,51,71,70,50,49,60,50,60,71,49,48,61,49,61,60,72,73,74,74,75,76,76,77,78,78,79,80,80,81,82,82,83,72,72,74,76,76,78,80,80,82,72,76,80,72,84,85,86,86,87,88,88,89,90,90,91,92,92,93,94,94,95,84,84,86,88,88,90,92,92,94,84,88,92,84,72,83,86,72,86,85,83,82,87,83,87,86,82,81,88,82,88,87,81,80,89,81,89,88,80,79,90,80,90,89,79,78,91,79,91,90,78,77,92,78,92,91,77,76,93,77,93,92,76,75,94,76,94,93,75,74,95,75,95,94,74,73,84,74,84,95,73,72,85,73,85,84]]},vault:{dark:[[-1.78,-.2368,-.39,-1.78,-.32,-.3324,-1.78,-.32,-.2676,-1.78,-.2368,-.21,-1.78,.2368,-.21,-1.78,.32,-.2676,-1.78,.32,-.3324,-1.78,.2368,-.39,0,-.69,-.3906,0,-.5106,-.57,0,.5106,-.57,0,.69,-.3906,0,.69,.0606,0,.5106,.24,0,-.5106,.24,0,-.69,.0606,-1.46,.5032,-.57,-1.46,-.5032,-.57,-1.46,.68,-.426,-1.46,.68,-.264,-1.46,.5032,-.12,-1.46,-.5032,-.12,-1.46,-.68,-.264,-1.46,-.68,-.426,-.65,.629,-.64,-.65,-.629,-.64,-.65,.85,-.4256,-.65,.85,-.1844,-.65,.629,.03,-.65,-.629,.03,-.65,-.85,-.1844,-.65,-.85,-.4256],[0,1,2,2,3,4,4,5,6,6,7,0,0,2,4,4,6,0,8,9,10,10,11,12,12,13,14,14,15,8,8,10,12,12,14,8,0,7,16,0,16,17,7,6,18,7,18,16,6,5,19,6,19,18,5,4,20,5,20,19,4,3,21,4,21,20,3,2,22,3,22,21,2,1,23,2,23,22,1,0,17,1,17,23,17,16,24,17,24,25,16,18,26,16,26,24,18,19,27,18,27,26,19,20,28,19,28,27,20,21,29,20,29,28,21,22,30,21,30,29,22,23,31,22,31,30,23,17,25,23,25,31,25,24,10,25,10,9,24,26,11,24,11,10,26,27,12,26,12,11,27,28,13,27,13,12,28,29,14,28,14,13,29,30,15,29,15,14,30,31,8,30,8,15,31,25,9,31,9,8]],glass:[[-1.47,-.43401,-.095,-1.47,-.629,-.0822,-1.47,-.629,-.0678,-1.47,-.43401,-.055,-1.47,.43401,-.055,-1.47,.629,-.0678,-1.47,.629,-.0822,-1.47,.43401,-.095,-.2,-.77,.2982,-.2,-.5313,.095,-.2,.5313,.095,-.2,.77,.2982,-.2,.77,.5268,-.2,.5313,.73,-.2,-.5313,.73,-.2,-.77,.5268,-.78,.60444,.008,-.78,-.60444,.008,-.78,.876,.22912,-.78,.876,.47788,-.78,.60444,.699,-.78,-.60444,.699,-.78,-.876,.47788,-.78,-.876,.22912],[0,1,2,2,3,4,4,5,6,6,7,0,0,2,4,4,6,0,8,9,10,10,11,12,12,13,14,14,15,8,8,10,12,12,14,8,0,7,16,0,16,17,7,6,18,7,18,16,6,5,19,6,19,18,5,4,20,5,20,19,4,3,21,4,21,20,3,2,22,3,22,21,2,1,23,2,23,22,1,0,17,1,17,23,17,16,10,17,10,9,16,18,11,16,11,10,18,19,12,18,12,11,19,20,13,19,13,12,20,21,14,20,14,13,21,22,15,21,15,14,22,23,8,22,8,15,23,17,9,23,9,8]],ice:[[-1.6376,-.46225,-.19225,-1.63267,-.45851,-.20535,-1.63238,-.46052,-.2197,-1.63681,-.46776,-.23145,-1.64477,-.47828,-.23745,-1.65414,-.48926,-.2361,-1.6624,-.49775,-.22775,-1.66733,-.50149,-.21465,-1.66762,-.49948,-.2003,-1.66319,-.49224,-.18855,-1.65523,-.48172,-.18255,-1.64586,-.47074,-.1839,-1.34267,-.70101,-.16535,-1.3476,-.70475,-.15225,-1.35586,-.71325,-.1439,-1.36523,-.72422,-.14255,-1.37319,-.73474,-.14855,-1.37762,-.74198,-.1603,-1.37733,-.74399,-.17465,-1.3724,-.74025,-.18775,-1.36414,-.73176,-.1961,-1.35477,-.72078,-.19745,-1.34681,-.71026,-.19145,-1.34238,-.70302,-.1797,-1.66588,.49631,-.19369,-1.6681,.50118,-.20716,-1.66546,.50037,-.22139,-1.65869,.49411,-.23257,-1.64958,.48407,-.2377,-1.64059,.47293,-.23541,-1.63412,.46369,-.22631,-1.6319,.45882,-.21284,-1.63454,.45963,-.19861,-1.64131,.46589,-.18743,-1.65042,.47593,-.1823,-1.65941,.48707,-.18459,-1.3781,.74368,-.16716,-1.37588,.73881,-.15369,-1.36941,.72957,-.14459,-1.36042,.71843,-.1423,-1.35131,.70839,-.14743,-1.34454,.70213,-.15861,-1.3419,.70132,-.17284,-1.34412,.70619,-.18631,-1.35059,.71543,-.19541,-1.35958,.72657,-.1977,-1.36869,.73661,-.19257,-1.37546,.74287,-.18139,-1.881,-.111,-.283,-1.881,-.12,-.274,-1.881,-.12,-.256,-1.881,-.111,-.247,-1.881,.111,-.247,-1.881,.12,-.256,-1.881,.12,-.274,-1.881,.111,-.283,-1.865,-.12,-.274,-1.865,-.111,-.283,-1.865,.111,-.283,-1.865,.12,-.274,-1.865,.12,-.256,-1.865,.111,-.247,-1.865,-.111,-.247,-1.865,-.12,-.256],[0,1,2,2,3,4,4,5,6,6,7,8,8,9,10,10,11,0,0,2,4,4,6,8,8,10,0,4,8,0,12,13,14,14,15,16,16,17,18,18,19,20,20,21,22,22,23,12,12,14,16,16,18,20,20,22,12,16,20,12,0,11,14,0,14,13,11,10,15,11,15,14,10,9,16,10,16,15,9,8,17,9,17,16,8,7,18,8,18,17,7,6,19,7,19,18,6,5,20,6,20,19,5,4,21,5,21,20,4,3,22,4,22,21,3,2,23,3,23,22,2,1,12,2,12,23,1,0,13,1,13,12,24,25,26,26,27,28,28,29,30,30,31,32,32,33,34,34,35,24,24,26,28,28,30,32,32,34,24,28,32,24,36,37,38,38,39,40,40,41,42,42,43,44,44,45,46,46,47,36,36,38,40,40,42,44,44,46,36,40,44,36,24,35,38,24,38,37,35,34,39,35,39,38,34,33,40,34,40,39,33,32,41,33,41,40,32,31,42,32,42,41,31,30,43,31,43,42,30,29,44,30,44,43,29,28,45,29,45,44,28,27,46,28,46,45,27,26,47,27,47,46,26,25,36,26,36,47,25,24,37,25,37,36,48,49,50,50,51,52,52,53,54,54,55,48,48,50,52,52,54,48,56,57,58,58,59,60,60,61,62,62,63,56,56,58,60,60,62,56,48,55,58,48,58,57,55,54,59,55,59,58,54,53,60,54,60,59,53,52,61,53,61,60,52,51,62,52,62,61,51,50,63,51,63,62,50,49,56,50,56,63,49,48,57,49,57,56]],joint:[[-1.52,-.41004,-.15,-1.52,-.612,-.1308,-1.52,-.612,-.1092,-1.52,-.41004,-.09,-1.52,.41004,-.09,-1.52,.612,-.1092,-1.52,.612,-.1308,-1.52,.41004,-.15,0,-.69,.212,0,-.4623,.02,0,.4623,.02,0,.69,.212,0,.69,.428,0,.4623,.62,0,-.4623,.62,0,-.69,.428,-.78,.5695,-.04,-.78,-.5695,-.04,-.78,.85,.1808,-.78,.85,.4292,-.78,.5695,.65,-.78,-.5695,.65,-.78,-.85,.4292,-.78,-.85,.1808,-.24,.4958,.04,-.24,-.4958,.04,-.24,.74,.2416,-.24,.74,.4684,-.24,.4958,.67,-.24,-.4958,.67,-.24,-.74,.4684,-.24,-.74,.2416,-.75407,-.85107,.00605,-.74365,-.86665,.01203,-.74298,-.885,.01907,-.75222,-.90121,.02529,-.76891,-.91094,.02901,-.78857,-.91157,.02926,-.80593,-.90293,.02595,-.81635,-.88735,.01997,-.81702,-.869,.01293,-.80778,-.85279,.00671,-.79109,-.84306,.00299,-.77143,-.84243,.00274,-.74365,-.60165,.70303,-.75407,-.58607,.69705,-.77143,-.57743,.69374,-.79109,-.57806,.69399,-.80778,-.58779,.69771,-.81702,-.604,.70393,-.81635,-.62235,.71097,-.80593,-.63793,.71695,-.78857,-.64657,.72026,-.76891,-.64594,.72001,-.75222,-.63621,.71629,-.74298,-.62,.71007,-.75407,.90293,.02595,-.74365,.88735,.01997,-.74298,.869,.01293,-.75222,.85279,.00671,-.76891,.84306,.00299,-.78857,.84243,.00274,-.80593,.85107,.00605,-.81635,.86665,.01203,-.81702,.885,.01907,-.80778,.90121,.02529,-.79109,.91094,.02901,-.77143,.91157,.02926,-.74365,.62235,.71097,-.75407,.63793,.71695,-.77143,.64657,.72026,-.79109,.64594,.72001,-.80778,.63621,.71629,-.81702,.62,.71007,-.81635,.60165,.70303,-.80593,.58607,.69705,-.78857,.57743,.69374,-.76891,.57806,.69399,-.75222,.58779,.69771,-.74298,.604,.70393,-1.42825,.04175,-.08761,-1.41834,.00806,-.09654,-1.42226,-.02779,-.093,-1.43898,-.05619,-.07794,-1.46401,-.06953,-.05539,-1.49065,-.06425,-.0314,-1.51175,-.04175,-.01239,-1.52166,-.00806,-.00346,-1.51774,.02779,-.007,-1.50102,.05619,-.02206,-1.47599,.06953,-.04461,-1.44935,.06425,-.0686,-.72834,.00806,.66946,-.73825,.04175,.67839,-.75935,.06425,.6974,-.78599,.06953,.7214,-.81102,.05619,.74394,-.82774,.02779,.759,-.83166,-.00806,.76254,-.82175,-.04175,.75361,-.80065,-.06425,.7346,-.77401,-.06953,.71061,-.74898,-.05619,.68806,-.73226,-.02779,.673,-1.866,-.15775,-.3185,-1.866,-.1825,-.29375,-1.866,-.1825,-.24425,-1.866,-.15775,-.2195,-1.866,.15775,-.2195,-1.866,.1825,-.24425,-1.866,.1825,-.29375,-1.866,.15775,-.3185,-1.836,-.1825,-.29375,-1.836,-.15775,-.3185,-1.836,.15775,-.3185,-1.836,.1825,-.29375,-1.836,.1825,-.24425,-1.836,.15775,-.2195,-1.836,-.15775,-.2195,-1.836,-.1825,-.24425],[0,1,2,2,3,4,4,5,6,6,7,0,0,2,4,4,6,0,8,9,10,10,11,12,12,13,14,14,15,8,8,10,12,12,14,8,0,7,16,0,16,17,7,6,18,7,18,16,6,5,19,6,19,18,5,4,20,5,20,19,4,3,21,4,21,20,3,2,22,3,22,21,2,1,23,2,23,22,1,0,17,1,17,23,17,16,24,17,24,25,16,18,26,16,26,24,18,19,27,18,27,26,19,20,28,19,28,27,20,21,29,20,29,28,21,22,30,21,30,29,22,23,31,22,31,30,23,17,25,23,25,31,25,24,10,25,10,9,24,26,11,24,11,10,26,27,12,26,12,11,27,28,13,27,13,12,28,29,14,28,14,13,29,30,15,29,15,14,30,31,8,30,8,15,31,25,9,31,9,8,32,33,34,34,35,36,36,37,38,38,39,40,40,41,42,42,43,32,32,34,36,36,38,40,40,42,32,36,40,32,44,45,46,46,47,48,48,49,50,50,51,52,52,53,54,54,55,44,44,46,48,48,50,52,52,54,44,48,52,44,32,43,46,32,46,45,43,42,47,43,47,46,42,41,48,42,48,47,41,40,49,41,49,48,40,39,50,40,50,49,39,38,51,39,51,50,38,37,52,38,52,51,37,36,53,37,53,52,36,35,54,36,54,53,35,34,55,35,55,54,34,33,44,34,44,55,33,32,45,33,45,44,56,57,58,58,59,60,60,61,62,62,63,64,64,65,66,66,67,56,56,58,60,60,62,64,64,66,56,60,64,56,68,69,70,70,71,72,72,73,74,74,75,76,76,77,78,78,79,68,68,70,72,72,74,76,76,78,68,72,76,68,56,67,70,56,70,69,67,66,71,67,71,70,66,65,72,66,72,71,65,64,73,65,73,72,64,63,74,64,74,73,63,62,75,63,75,74,62,61,76,62,76,75,61,60,77,61,77,76,60,59,78,60,78,77,59,58,79,59,79,78,58,57,68,58,68,79,57,56,69,57,69,68,80,81,82,82,83,84,84,85,86,86,87,88,88,89,90,90,91,80,80,82,84,84,86,88,88,90,80,84,88,80,92,93,94,94,95,96,96,97,98,98,99,100,100,101,102,102,103,92,92,94,96,96,98,100,100,102,92,96,100,92,80,91,94,80,94,93,91,90,95,91,95,94,90,89,96,90,96,95,89,88,97,89,97,96,88,87,98,88,98,97,87,86,99,87,99,98,86,85,100,86,100,99,85,84,101,85,101,100,84,83,102,84,102,101,83,82,103,83,103,102,82,81,92,82,92,103,81,80,93,81,93,92,104,105,106,106,107,108,108,109,110,110,111,104,104,106,108,108,110,104,112,113,114,114,115,116,116,117,118,118,119,112,112,114,116,116,118,112,104,111,114,104,114,113,111,110,115,111,115,114,110,109,116,110,116,115,109,108,117,109,117,116,108,107,118,108,118,117,107,106,119,107,119,118,106,105,112,106,112,119,105,104,113,105,113,112]],paint:[[-1.145,-.88312,-.35,-1.145,-.886,-.34712,-1.145,-.886,-.23288,-1.145,-.88312,-.23,-1.145,-.85688,-.23,-1.145,-.854,-.23288,-1.145,-.854,-.34712,-1.145,-.85688,-.35,-.695,-.886,-.34712,-.695,-.88312,-.35,-.695,-.85688,-.35,-.695,-.854,-.34712,-.695,-.854,-.23288,-.695,-.85688,-.23,-.695,-.88312,-.23,-.695,-.886,-.23288,-1.145,.85688,-.35,-1.145,.854,-.34712,-1.145,.854,-.23288,-1.145,.85688,-.23,-1.145,.88312,-.23,-1.145,.886,-.23288,-1.145,.886,-.34712,-1.145,.88312,-.35,-.695,.854,-.34712,-.695,.85688,-.35,-.695,.88312,-.35,-.695,.886,-.34712,-.695,.886,-.23288,-.695,.88312,-.23,-.695,.85688,-.23,-.695,.854,-.23288,-1.846,-.22126,-.34,-1.846,-.299,-.292,-1.846,-.299,-.238,-1.846,-.22126,-.19,-1.846,.22126,-.19,-1.846,.299,-.238,-1.846,.299,-.292,-1.846,.22126,-.34,-1.645,-.49,-.3268,-1.645,-.3626,-.41,-1.645,.3626,-.41,-1.645,.49,-.3268,-1.645,.49,-.2332,-1.645,.3626,-.15,-1.645,-.3626,-.15,-1.645,-.49,-.2332],[0,1,2,2,3,4,4,5,6,6,7,0,0,2,4,4,6,0,8,9,10,10,11,12,12,13,14,14,15,8,8,10,12,12,14,8,0,7,10,0,10,9,7,6,11,7,11,10,6,5,12,6,12,11,5,4,13,5,13,12,4,3,14,4,14,13,3,2,15,3,15,14,2,1,8,2,8,15,1,0,9,1,9,8,16,17,18,18,19,20,20,21,22,22,23,16,16,18,20,20,22,16,24,25,26,26,27,28,28,29,30,30,31,24,24,26,28,28,30,24,16,23,26,16,26,25,23,22,27,23,27,26,22,21,28,22,28,27,21,20,29,21,29,28,20,19,30,20,30,29,19,18,31,19,31,30,18,17,24,18,24,31,17,16,25,17,25,24,32,33,34,34,35,36,36,37,38,38,39,32,32,34,36,36,38,32,40,41,42,42,43,44,44,45,46,46,47,40,40,42,44,44,46,40,32,39,42,32,42,41,39,38,43,39,43,42,38,37,44,38,44,43,37,36,45,37,45,44,36,35,46,36,46,45,35,34,47,35,47,46,34,33,40,34,40,47,33,32,41,33,41,40]],shell:[[-1.82,-.2146,-.34,-1.82,-.29,-.2984,-1.82,-.29,-.2516,-1.82,-.2146,-.21,-1.82,.2146,-.21,-1.82,.29,-.2516,-1.82,.29,-.2984,-1.82,.2146,-.34,-.06,-.75,-.2912,-.06,-.555,-.48,-.06,.555,-.48,-.06,.75,-.2912,-.06,.75,-.0788,-.06,.555,.11,-.06,-.555,.11,-.06,-.75,-.0788,-1.52,.49062,-.48,-1.52,-.49062,-.48,-1.52,.663,-.3648,-1.52,.663,-.2352,-1.52,.49062,-.12,-1.52,-.49062,-.12,-1.52,-.663,-.2352,-1.52,-.663,-.3648,-.66,.64898,-.51,-.66,-.64898,-.51,-.66,.877,-.35,-.66,.877,-.17,-.66,.64898,-.01,-.66,-.64898,-.01,-.66,-.877,-.17,-.66,-.877,-.35,-.84,-.4144,.675,-.84,-.56,.68588,-.84,-.56,.69812,-.84,-.4144,.709,-.84,.4144,.709,-.84,.56,.69812,-.84,.56,.68588,-.84,.4144,.675,0,-.5,.6256,0,-.37,.6,0,.37,.6,0,.5,.6256,0,.5,.6544,0,.37,.68,0,-.37,.68,0,-.5,.6544,-.64,.444,.68,-.64,-.444,.68,-.64,.6,.7152,-.64,.6,.7548,-.64,.444,.79,-.64,-.444,.79,-.64,-.6,.7548,-.64,-.6,.7152,-.12,.407,.68,-.12,-.407,.68,-.12,.55,.712,-.12,.55,.748,-.12,.407,.78,-.12,-.407,.78,-.12,-.55,.748,-.12,-.55,.712],[0,1,2,2,3,4,4,5,6,6,7,0,0,2,4,4,6,0,8,9,10,10,11,12,12,13,14,14,15,8,8,10,12,12,14,8,0,7,16,0,16,17,7,6,18,7,18,16,6,5,19,6,19,18,5,4,20,5,20,19,4,3,21,4,21,20,3,2,22,3,22,21,2,1,23,2,23,22,1,0,17,1,17,23,17,16,24,17,24,25,16,18,26,16,26,24,18,19,27,18,27,26,19,20,28,19,28,27,20,21,29,20,29,28,21,22,30,21,30,29,22,23,31,22,31,30,23,17,25,23,25,31,25,24,10,25,10,9,24,26,11,24,11,10,26,27,12,26,12,11,27,28,13,27,13,12,28,29,14,28,14,13,29,30,15,29,15,14,30,31,8,30,8,15,31,25,9,31,9,8,32,33,34,34,35,36,36,37,38,38,39,32,32,34,36,36,38,32,40,41,42,42,43,44,44,45,46,46,47,40,40,42,44,44,46,40,32,39,48,32,48,49,39,38,50,39,50,48,38,37,51,38,51,50,37,36,52,37,52,51,36,35,53,36,53,52,35,34,54,35,54,53,34,33,55,34,55,54,33,32,49,33,49,55,49,48,56,49,56,57,48,50,58,48,58,56,50,51,59,50,59,58,51,52,60,51,60,59,52,53,61,52,61,60,53,54,62,53,62,61,54,55,63,54,63,62,55,49,57,55,57,63,57,56,42,57,42,41,56,58,43,56,43,42,58,59,44,58,44,43,59,60,45,59,45,44,60,61,46,60,46,45,61,62,47,61,47,46,62,63,40,62,40,47,63,57,41,63,41,40]],trim:[[-1.46643,-.60443,-.07393,-1.46308,-.59936,-.08417,-1.46158,-.59994,-.09597,-1.46234,-.60604,-.10616,-1.46516,-.61601,-.11203,-1.46927,-.62718,-.112,-1.47357,-.63657,-.10607,-1.47692,-.64164,-.09583,-1.47842,-.64106,-.08403,-1.47766,-.63496,-.07384,-1.47484,-.62499,-.06797,-1.47073,-.61382,-.068,-.77308,-.85286,.01583,-.77643,-.85793,.02607,-.78073,-.86732,.032,-.78484,-.87849,.03203,-.78766,-.88846,.02616,-.78842,-.89456,.01597,-.78692,-.89514,.00417,-.78357,-.89007,-.00607,-.77927,-.88068,-.012,-.77516,-.86951,-.01203,-.77234,-.85954,-.00616,-.77158,-.85344,.00403,-.17393,-.73893,.06579,-.1636,-.75471,.07136,-.16302,-.77325,.07792,-.17235,-.78958,.08369,-.18909,-.79932,.08713,-.20875,-.79987,.08732,-.22607,-.79107,.08421,-.2364,-.77529,.07864,-.23698,-.75675,.07208,-.22765,-.74042,.06631,-.21091,-.73068,.06287,-.19125,-.73013,.06268,-.1636,-.51971,.73636,-.17393,-.50393,.73079,-.19125,-.49513,.72768,-.21091,-.49568,.72787,-.22765,-.50542,.73131,-.23698,-.52175,.73708,-.2364,-.54029,.74364,-.22607,-.55607,.74921,-.20875,-.56487,.75232,-.18909,-.56432,.75213,-.17235,-.55458,.74869,-.16302,-.53825,.74292,-1.72,-.865,-.27,-1.38,-.865,-.48,-.61,-.865,-.48,-.32,-.865,-.055,-.93,-.865,-.07,-1.38,-.645,-.48,-1.72,-.645,-.27,-.93,-.645,-.07,-.32,-.645,-.055,-.61,-.645,-.48,-1.47783,.63579,-.07471,-1.47837,.64138,-.08521,-1.47666,.64138,-.09699,-1.47316,.63578,-.1069,-1.46882,.62609,-.11228,-1.4648,.6149,-.11169,-1.46217,.60521,-.10529,-1.46163,.59962,-.09479,-1.46334,.59962,-.08301,-1.46684,.60522,-.0731,-1.47118,.61491,-.06772,-1.4752,.6261,-.06831,-.78837,.89488,.01479,-.78783,.88929,.02529,-.7852,.8796,.03169,-.78118,.86841,.03228,-.77684,.85872,.0269,-.77334,.85312,.01699,-.77163,.85312,.00521,-.77217,.85871,-.00529,-.7748,.8684,-.01169,-.77882,.87959,-.01228,-.78316,.88928,-.0069,-.78666,.89488,.00301,-.17393,.79107,.08421,-.1636,.77529,.07864,-.16302,.75675,.07208,-.17235,.74042,.06631,-.18909,.73068,.06287,-.20875,.73013,.06268,-.22607,.73893,.06579,-.2364,.75471,.07136,-.23698,.77325,.07792,-.22765,.78958,.08369,-.21091,.79932,.08713,-.19125,.79987,.08732,-.1636,.54029,.74364,-.17393,.55607,.74921,-.19125,.56487,.75232,-.21091,.56432,.75213,-.22765,.55458,.74869,-.23698,.53825,.74292,-.2364,.51971,.73636,-.22607,.50393,.73079,-.20875,.49513,.72768,-.18909,.49568,.72787,-.17235,.50542,.73131,-.16302,.52175,.73708,-1.72,.645,-.27,-1.38,.645,-.48,-.61,.645,-.48,-.32,.645,-.055,-.93,.645,-.07,-1.38,.865,-.48,-1.72,.865,-.27,-.93,.865,-.07,-.32,.865,-.055,-.61,.865,-.48],[0,1,2,2,3,4,4,5,6,6,7,8,8,9,10,10,11,0,0,2,4,4,6,8,8,10,0,4,8,0,12,13,14,14,15,16,16,17,18,18,19,20,20,21,22,22,23,12,12,14,16,16,18,20,20,22,12,16,20,12,0,11,14,0,14,13,11,10,15,11,15,14,10,9,16,10,16,15,9,8,17,9,17,16,8,7,18,8,18,17,7,6,19,7,19,18,6,5,20,6,20,19,5,4,21,5,21,20,4,3,22,4,22,21,3,2,23,3,23,22,2,1,12,2,12,23,1,0,13,1,13,12,24,25,26,26,27,28,28,29,30,30,31,32,32,33,34,34,35,24,24,26,28,28,30,32,32,34,24,28,32,24,36,37,38,38,39,40,40,41,42,42,43,44,44,45,46,46,47,36,36,38,40,40,42,44,44,46,36,40,44,36,24,35,38,24,38,37,35,34,39,35,39,38,34,33,40,34,40,39,33,32,41,33,41,40,32,31,42,32,42,41,31,30,43,31,43,42,30,29,44,30,44,43,29,28,45,29,45,44,28,27,46,28,46,45,27,26,47,27,47,46,26,25,36,26,36,47,25,24,37,25,37,36,48,49,50,50,51,52,50,52,48,53,54,55,55,56,57,55,57,53,48,52,55,48,55,54,52,51,56,52,56,55,51,50,57,51,57,56,50,49,53,50,53,57,49,48,54,49,54,53,58,59,60,60,61,62,62,63,64,64,65,66,66,67,68,68,69,58,58,60,62,62,64,66,66,68,58,62,66,58,70,71,72,72,73,74,74,75,76,76,77,78,78,79,80,80,81,70,70,72,74,74,76,78,78,80,70,74,78,70,58,69,72,58,72,71,69,68,73,69,73,72,68,67,74,68,74,73,67,66,75,67,75,74,66,65,76,66,76,75,65,64,77,65,77,76,64,63,78,64,78,77,63,62,79,63,79,78,62,61,80,62,80,79,61,60,81,61,81,80,60,59,70,60,70,81,59,58,71,59,71,70,82,83,84,84,85,86,86,87,88,88,89,90,90,91,92,92,93,82,82,84,86,86,88,90,90,92,82,86,90,82,94,95,96,96,97,98,98,99,100,100,101,102,102,103,104,104,105,94,94,96,98,98,100,102,102,104,94,98,102,94,82,93,96,82,96,95,93,92,97,93,97,96,92,91,98,92,98,97,91,90,99,91,99,98,90,89,100,90,100,99,89,88,101,89,101,100,88,87,102,88,102,101,87,86,103,87,103,102,86,85,104,86,104,103,85,84,105,85,105,104,84,83,94,84,94,105,83,82,95,83,95,94,106,107,108,108,109,110,108,110,106,111,112,113,113,114,115,113,115,111,106,110,113,106,113,112,110,109,114,110,114,113,109,108,115,109,115,114,108,107,111,108,111,115,107,106,112,107,112,111]]},swift:{dark:[[.30406,.30406,.51,.39727,.16455,.51,.43,0,.51,.39727,-.16455,.51,.30406,-.30406,.51,.16455,-.39727,.51,0,-.43,.51,-.16455,-.39727,.51,-.30406,-.30406,.51,-.39727,-.16455,.51,-.43,0,.51,-.39727,.16455,.51,-.30406,.30406,.51,-.16455,.39727,.51,0,.43,.51,.16455,.39727,.51,.42498,.17603,.66,.32527,.32527,.66,.17603,.42498,.66,0,.46,.66,-.17603,.42498,.66,-.32527,.32527,.66,-.42498,.17603,.66,-.46,0,.66,-.42498,-.17603,.66,-.32527,-.32527,.66,-.17603,-.42498,.66,0,-.46,.66,.17603,-.42498,.66,.32527,-.32527,.66,.42498,-.17603,.66,.46,0,.66,.62204,.07338,.598,.57628,.2454,.598,.57628,.2454,.543,.62204,.07338,.543,3.6364,1.03399,.553,3.57182,1.27677,.553,3.57182,1.27677,.608,3.6364,1.03399,.608,.92551,.41074,.593,1.00727,.10342,.593,.92551,.41074,.648,1.00727,.10342,.648,-.37457,.50201,.598,-.50066,.37638,.598,-.50066,.37638,.543,-.37457,.50201,.543,-2.71366,2.63222,.553,-2.89162,2.4549,.553,-2.89162,2.4549,.608,-2.71366,2.63222,.608,-.81847,.59615,.593,-.5932,.82061,.593,-.81847,.59615,.648,-.5932,.82061,.648,-.24747,-.57539,.598,-.07562,-.62177,.598,-.07562,-.62177,.543,-.24747,-.57539,.543,-.92274,-3.66621,.553,-.6802,-3.73167,.553,-.6802,-3.73167,.608,-.92274,-3.66621,.608,-.10705,-1.00689,.593,-.41406,-.92403,.593,-.10705,-1.00689,.648,-.41406,-.92403,.648],[0,1,2,2,3,4,4,5,6,6,7,8,8,9,10,10,11,12,12,13,14,14,15,0,0,2,4,4,6,8,8,10,12,12,14,0,0,4,8,8,12,0,16,17,18,18,19,20,20,21,22,22,23,24,24,25,26,26,27,28,28,29,30,30,31,16,16,18,20,20,22,24,24,26,28,28,30,16,16,20,24,24,28,16,0,15,18,0,18,17,15,14,19,15,19,18,14,13,20,14,20,19,13,12,21,13,21,20,12,11,22,12,22,21,11,10,23,11,23,22,10,9,24,10,24,23,9,8,25,9,25,24,8,7,26,8,26,25,7,6,27,7,27,26,6,5,28,6,28,27,5,4,29,5,29,28,4,3,30,4,30,29,3,2,31,3,31,30,2,1,16,2,16,31,1,0,17,1,17,16,32,33,34,32,34,35,36,37,38,36,38,39,35,34,40,35,40,41,34,33,42,34,42,40,33,32,43,33,43,42,32,35,41,32,41,43,41,40,37,41,37,36,40,42,38,40,38,37,42,43,39,42,39,38,43,41,36,43,36,39,44,45,46,44,46,47,48,49,50,48,50,51,47,46,52,47,52,53,46,45,54,46,54,52,45,44,55,45,55,54,44,47,53,44,53,55,53,52,49,53,49,48,52,54,50,52,50,49,54,55,51,54,51,50,55,53,48,55,48,51,56,57,58,56,58,59,60,61,62,60,62,63,59,58,64,59,64,65,58,57,66,58,66,64,57,56,67,57,67,66,56,59,65,56,65,67,65,64,61,65,61,60,64,66,62,64,62,61,66,67,63,66,63,62,67,65,60,67,60,63]],joint:[[.23335,.23335,.16,.30488,.12629,.16,.33,0,.16,.30488,-.12629,.16,.23335,-.23335,.16,.12629,-.30488,.16,0,-.33,.16,-.12629,-.30488,.16,-.23335,-.23335,.16,-.30488,-.12629,.16,-.33,0,.16,-.30488,.12629,.16,-.23335,.23335,.16,-.12629,.30488,.16,0,.33,.16,.12629,.30488,.16,.2864,.11863,.27,.2192,.2192,.27,.11863,.2864,.27,0,.31,.27,-.11863,.2864,.27,-.2192,.2192,.27,-.2864,.11863,.27,-.31,0,.27,-.2864,-.11863,.27,-.2192,-.2192,.27,-.11863,-.2864,.27,0,-.31,.27,.11863,-.2864,.27,.2192,-.2192,.27,.2864,-.11863,.27,.31,0,.27],[0,1,2,2,3,4,4,5,6,6,7,8,8,9,10,10,11,12,12,13,14,14,15,0,0,2,4,4,6,8,8,10,12,12,14,0,0,4,8,8,12,0,16,17,18,18,19,20,20,21,22,22,23,24,24,25,26,26,27,28,28,29,30,30,31,16,16,18,20,20,22,24,24,26,28,28,30,16,16,20,24,24,28,16,0,15,18,0,18,17,15,14,19,15,19,18,14,13,20,14,20,19,13,12,21,13,21,20,12,11,22,12,22,21,11,10,23,11,23,22,10,9,24,10,24,23,9,8,25,9,25,24,8,7,26,8,26,25,7,6,27,7,27,26,6,5,28,6,28,27,5,4,29,5,29,28,4,3,30,4,30,29,3,2,31,3,31,30,2,1,16,2,16,31,1,0,17,1,17,16]],paint:[[.13435,.13435,.33,.17554,.07271,.33,.19,0,.33,.17554,-.07271,.33,.13435,-.13435,.33,.07271,-.17554,.33,-0,-.19,.33,-.07271,-.17554,.33,-.13435,-.13435,.33,-.17554,-.07271,.33,-.19,-0,.33,-.17554,.07271,.33,-.13435,.13435,.33,-.07271,.17554,.33,0,.19,.33,.07271,.17554,.33,.17554,.07271,.39,.13435,.13435,.39,.07271,.17554,.39,0,.19,.39,-.07271,.17554,.39,-.13435,.13435,.39,-.17554,.07271,.39,-.19,-0,.39,-.17554,-.07271,.39,-.13435,-.13435,.39,-.07271,-.17554,.39,-0,-.19,.39,.07271,-.17554,.39,.13435,-.13435,.39,.17554,-.07271,.39,.19,0,.39,3.6364,1.03399,.608,3.57182,1.27677,.608,3.57182,1.27677,.553,3.6364,1.03399,.553,3.77572,1.13266,.543,3.71604,1.357,.543,3.71604,1.357,.598,3.77572,1.13266,.598,-2.71366,2.63222,.608,-2.89162,2.4549,.608,-2.89162,2.4549,.553,-2.71366,2.63222,.553,-2.86877,2.70354,.543,-3.03322,2.53968,.543,-3.03322,2.53968,.598,-2.86877,2.70354,.598,-.92274,-3.66621,.608,-.6802,-3.73167,.608,-.6802,-3.73167,.553,-.92274,-3.66621,.553,-.90694,-3.8362,.543,-.68282,-3.89668,.543,-.68282,-3.89668,.598,-.90694,-3.8362,.598],[0,1,2,2,3,4,4,5,6,6,7,8,8,9,10,10,11,12,12,13,14,14,15,0,0,2,4,4,6,8,8,10,12,12,14,0,0,4,8,8,12,0,16,17,18,18,19,20,20,21,22,22,23,24,24,25,26,26,27,28,28,29,30,30,31,16,16,18,20,20,22,24,24,26,28,28,30,16,16,20,24,24,28,16,0,15,18,0,18,17,15,14,19,15,19,18,14,13,20,14,20,19,13,12,21,13,21,20,12,11,22,12,22,21,11,10,23,11,23,22,10,9,24,10,24,23,9,8,25,9,25,24,8,7,26,8,26,25,7,6,27,7,27,26,6,5,28,6,28,27,5,4,29,5,29,28,4,3,30,4,30,29,3,2,31,3,31,30,2,1,16,2,16,31,1,0,17,1,17,16,32,33,34,32,34,35,36,37,38,36,38,39,35,34,37,35,37,36,34,33,38,34,38,37,33,32,39,33,39,38,32,35,36,32,36,39,40,41,42,40,42,43,44,45,46,44,46,47,43,42,45,43,45,44,42,41,46,42,46,45,41,40,47,41,47,46,40,43,44,40,44,47,48,49,50,48,50,51,52,53,54,52,54,55,51,50,53,51,53,52,50,49,54,50,54,53,49,48,55,49,55,54,48,51,52,48,52,55]],shell:[[.2687,.2687,.66,.35107,.14542,.66,.38,0,.66,.35107,-.14542,.66,.2687,-.2687,.66,.14542,-.35107,.66,0,-.38,.66,-.14542,-.35107,.66,-.2687,-.2687,.66,-.35107,-.14542,.66,-.38,0,.66,-.35107,.14542,.66,-.2687,.2687,.66,-.14542,.35107,.66,0,.38,.66,.14542,.35107,.66,.24945,.10332,.77,.19092,.19092,.77,.10332,.24945,.77,0,.27,.77,-.10332,.24945,.77,-.19092,.19092,.77,-.24945,.10332,.77,-.27,0,.77,-.24945,-.10332,.77,-.19092,-.19092,.77,-.10332,-.24945,.77,0,-.27,.77,.10332,-.24945,.77,.19092,-.19092,.77,.24945,-.10332,.77,.27,0,.77],[0,1,2,2,3,4,4,5,6,6,7,8,8,9,10,10,11,12,12,13,14,14,15,0,0,2,4,4,6,8,8,10,12,12,14,0,0,4,8,8,12,0,16,17,18,18,19,20,20,21,22,22,23,24,24,25,26,26,27,28,28,29,30,30,31,16,16,18,20,20,22,24,24,26,28,28,30,16,16,20,24,24,28,16,0,15,18,0,18,17,15,14,19,15,19,18,14,13,20,14,20,19,13,12,21,13,21,20,12,11,22,12,22,21,11,10,23,11,23,22,10,9,24,10,24,23,9,8,25,9,25,24,8,7,26,8,26,25,7,6,27,7,27,26,6,5,28,6,28,27,5,4,29,5,29,28,4,3,30,4,30,29,3,2,31,3,31,30,2,1,16,2,16,31,1,0,17,1,17,16]],trim:[[.38184,.38184,0,.49889,.20665,0,.54,0,0,.49889,-.20665,0,.38184,-.38184,0,.20665,-.49889,0,0,-.54,0,-.20665,-.49889,0,-.38184,-.38184,0,-.49889,-.20665,0,-.54,0,0,-.49889,.20665,0,-.38184,.38184,0,-.20665,.49889,0,0,.54,0,.20665,.49889,0,.37879,.1569,.16,.28991,.28991,.16,.1569,.37879,.16,0,.41,.16,-.1569,.37879,.16,-.28991,.28991,.16,-.37879,.1569,.16,-.41,0,.16,-.37879,-.1569,.16,-.28991,-.28991,.16,-.1569,-.37879,.16,0,-.41,.16,.1569,-.37879,.16,.28991,-.28991,.16,.37879,-.1569,.16,.41,0,.16,.11102,.11102,.27,.14505,.06008,.27,.157,0,.27,.14505,-.06008,.27,.11102,-.11102,.27,.06008,-.14505,.27,0,-.157,.27,-.06008,-.14505,.27,-.11102,-.11102,.27,-.14505,-.06008,.27,-.157,0,.27,-.14505,.06008,.27,-.11102,.11102,.27,-.06008,.14505,.27,0,.157,.27,.06008,.14505,.27,.14505,.06008,.55,.11102,.11102,.55,.06008,.14505,.55,0,.157,.55,-.06008,.14505,.55,-.11102,.11102,.55,-.14505,.06008,.55,-.157,0,.55,-.14505,-.06008,.55,-.11102,-.11102,.55,-.06008,-.14505,.55,0,-.157,.55,.06008,-.14505,.55,.11102,-.11102,.55,.14505,-.06008,.55,.157,0,.55,.23278,.13633,.63949,.22632,.1606,.59423,.22655,.15975,.54247,.2334,.134,.49809,.24503,.09025,.47298,.25834,.04024,.47386,.26975,-.00265,.50051,.2762,-.02692,.54577,.27598,-.02606,.59753,.26913,-32e-5,.64191,.25749,.04343,.66702,.24418,.09344,.66614,.77323,.283,.58866,.77821,.26431,.62351,.78699,.23129,.64402,.79724,.19278,.64471,.8062,.1591,.62537,.81147,.13927,.5912,.81165,.13861,.55134,.80667,.1573,.51649,.79789,.19032,.49598,.78764,.22883,.49529,.77868,.26252,.51463,.77341,.28234,.5488,3.77572,1.13266,.598,3.71604,1.357,.598,3.71604,1.357,.543,3.77572,1.13266,.543,3.92923,1.29464,.523,3.89376,1.428,.523,3.89376,1.428,.578,3.92923,1.29464,.578,-.12571,.24177,.6278,-.15393,.21366,.66086,-.19008,.17764,.66957,-.22446,.14338,.6516,-.24788,.12005,.61177,-.25405,.1139,.56074,-.24132,.12658,.5122,-.2131,.1547,.47914,-.17696,.19071,.47043,-.14257,.22498,.4884,-.11915,.24831,.52823,-.11298,.25446,.57926,-.556,.60357,.63996,-.53427,.62522,.61451,-.52447,.63499,.57713,-.52922,.63025,.53784,-.54725,.61229,.50717,-.57373,.5859,.49333,-.60156,.55817,.50004,-.62329,.53652,.52549,-.63309,.52675,.56287,-.62834,.53149,.60216,-.61031,.54945,.63283,-.58383,.57584,.64667,-2.86877,2.70354,.598,-3.03322,2.53968,.598,-3.03322,2.53968,.543,-2.86877,2.70354,.543,-3.08581,2.7555,.523,-3.18357,2.65809,.523,-3.18357,2.65809,.578,-3.08581,2.7555,.578,-.1372,-.23227,.50054,-.16143,-.22574,.54582,-.16055,-.22597,.59758,-.1348,-.23292,.64194,-.09109,-.24472,.66703,-.04112,-.2582,.66612,.00171,-.26976,.63946,.02594,-.2763,.59418,.02506,-.27606,.54242,-69e-5,-.26912,.49806,-.0444,-.25732,.47297,-.09437,-.24383,.47388,-.28579,-.77221,.55138,-.26714,-.77724,.51652,-.23416,-.78614,.49599,-.19568,-.79653,.49529,-.16202,-.80561,.5146,-.1422,-.81096,.54877,-.14152,-.81114,.58862,-.16017,-.80611,.62348,-.19316,-.79721,.64401,-.23163,-.78682,.64471,-.26529,-.77774,.6254,-.28511,-.77239,.59123,-.90694,-3.8362,.598,-.68282,-3.89668,.598,-.68282,-3.89668,.543,-.90694,-3.8362,.543,-.84342,-4.05014,.523,-.71019,-4.08609,.523,-.71019,-4.08609,.578,-.84342,-4.05014,.578],[0,1,2,2,3,4,4,5,6,6,7,8,8,9,10,10,11,12,12,13,14,14,15,0,0,2,4,4,6,8,8,10,12,12,14,0,0,4,8,8,12,0,16,17,18,18,19,20,20,21,22,22,23,24,24,25,26,26,27,28,28,29,30,30,31,16,16,18,20,20,22,24,24,26,28,28,30,16,16,20,24,24,28,16,0,15,18,0,18,17,15,14,19,15,19,18,14,13,20,14,20,19,13,12,21,13,21,20,12,11,22,12,22,21,11,10,23,11,23,22,10,9,24,10,24,23,9,8,25,9,25,24,8,7,26,8,26,25,7,6,27,7,27,26,6,5,28,6,28,27,5,4,29,5,29,28,4,3,30,4,30,29,3,2,31,3,31,30,2,1,16,2,16,31,1,0,17,1,17,16,32,33,34,34,35,36,36,37,38,38,39,40,40,41,42,42,43,44,44,45,46,46,47,32,32,34,36,36,38,40,40,42,44,44,46,32,32,36,40,40,44,32,48,49,50,50,51,52,52,53,54,54,55,56,56,57,58,58,59,60,60,61,62,62,63,48,48,50,52,52,54,56,56,58,60,60,62,48,48,52,56,56,60,48,32,47,50,32,50,49,47,46,51,47,51,50,46,45,52,46,52,51,45,44,53,45,53,52,44,43,54,44,54,53,43,42,55,43,55,54,42,41,56,42,56,55,41,40,57,41,57,56,40,39,58,40,58,57,39,38,59,39,59,58,38,37,60,38,60,59,37,36,61,37,61,60,36,35,62,36,62,61,35,34,63,35,63,62,34,33,48,34,48,63,33,32,49,33,49,48,64,65,66,66,67,68,68,69,70,70,71,72,72,73,74,74,75,64,64,66,68,68,70,72,72,74,64,68,72,64,76,77,78,78,79,80,80,81,82,82,83,84,84,85,86,86,87,76,76,78,80,80,82,84,84,86,76,80,84,76,64,75,78,64,78,77,75,74,79,75,79,78,74,73,80,74,80,79,73,72,81,73,81,80,72,71,82,72,82,81,71,70,83,71,83,82,70,69,84,70,84,83,69,68,85,69,85,84,68,67,86,68,86,85,67,66,87,67,87,86,66,65,76,66,76,87,65,64,77,65,77,76,88,89,90,88,90,91,92,93,94,92,94,95,91,90,93,91,93,92,90,89,94,90,94,93,89,88,95,89,95,94,88,91,92,88,92,95,96,97,98,98,99,100,100,101,102,102,103,104,104,105,106,106,107,96,96,98,100,100,102,104,104,106,96,100,104,96,108,109,110,110,111,112,112,113,114,114,115,116,116,117,118,118,119,108,108,110,112,112,114,116,116,118,108,112,116,108,96,107,110,96,110,109,107,106,111,107,111,110,106,105,112,106,112,111,105,104,113,105,113,112,104,103,114,104,114,113,103,102,115,103,115,114,102,101,116,102,116,115,101,100,117,101,117,116,100,99,118,100,118,117,99,98,119,99,119,118,98,97,108,98,108,119,97,96,109,97,109,108,120,121,122,120,122,123,124,125,126,124,126,127,123,122,125,123,125,124,122,121,126,122,126,125,121,120,127,121,127,126,120,123,124,120,124,127,128,129,130,130,131,132,132,133,134,134,135,136,136,137,138,138,139,128,128,130,132,132,134,136,136,138,128,132,136,128,140,141,142,142,143,144,144,145,146,146,147,148,148,149,150,150,151,140,140,142,144,144,146,148,148,150,140,144,148,140,128,139,142,128,142,141,139,138,143,139,143,142,138,137,144,138,144,143,137,136,145,137,145,144,136,135,146,136,146,145,135,134,147,135,147,146,134,133,148,134,148,147,133,132,149,133,149,148,132,131,150,132,150,149,131,130,151,131,151,150,130,129,140,130,140,151,129,128,141,129,141,140,152,153,154,152,154,155,156,157,158,156,158,159,155,154,157,155,157,156,154,153,158,154,158,157,153,152,159,153,159,158,152,155,156,152,156,159]]},atlas:{dark:[[.30406,.30406,.51,.39727,.16455,.51,.43,0,.51,.39727,-.16455,.51,.30406,-.30406,.51,.16455,-.39727,.51,0,-.43,.51,-.16455,-.39727,.51,-.30406,-.30406,.51,-.39727,-.16455,.51,-.43,0,.51,-.39727,.16455,.51,-.30406,.30406,.51,-.16455,.39727,.51,0,.43,.51,.16455,.39727,.51,.42498,.17603,.66,.32527,.32527,.66,.17603,.42498,.66,0,.46,.66,-.17603,.42498,.66,-.32527,.32527,.66,-.42498,.17603,.66,-.46,0,.66,-.42498,-.17603,.66,-.32527,-.32527,.66,-.17603,-.42498,.66,0,-.46,.66,.17603,-.42498,.66,.32527,-.32527,.66,.42498,-.17603,.66,.46,0,.66,.6176,.10438,.598,.5633,.27389,.598,.5633,.27389,.543,.6176,.10438,.543,3.84912,1.25994,.553,3.74886,1.57292,.553,3.74886,1.57292,.608,3.84912,1.25994,.608,.88888,.50314,.593,1.01579,.10697,.593,.88888,.50314,.648,1.01579,.10697,.648,-.10438,.6176,.598,-.27389,.5633,.598,-.27389,.5633,.543,-.10438,.6176,.543,-1.25994,3.84912,.553,-1.57292,3.74886,.553,-1.57292,3.74886,.608,-1.25994,3.84912,.608,-.50314,.88888,.593,-.10697,1.01579,.593,-.50314,.88888,.648,-.10697,1.01579,.648,-.6176,-.10438,.598,-.5633,-.27389,.598,-.5633,-.27389,.543,-.6176,-.10438,.543,-3.84912,-1.25994,.553,-3.74886,-1.57292,.553,-3.74886,-1.57292,.608,-3.84912,-1.25994,.608,-.88888,-.50314,.593,-1.01579,-.10697,.593,-.88888,-.50314,.648,-1.01579,-.10697,.648,.10438,-.6176,.598,.27389,-.5633,.598,.27389,-.5633,.543,.10438,-.6176,.543,1.25994,-3.84912,.553,1.57292,-3.74886,.553,1.57292,-3.74886,.608,1.25994,-3.84912,.608,.50314,-.88888,.593,.10697,-1.01579,.593,.50314,-.88888,.648,.10697,-1.01579,.648],[0,1,2,2,3,4,4,5,6,6,7,8,8,9,10,10,11,12,12,13,14,14,15,0,0,2,4,4,6,8,8,10,12,12,14,0,0,4,8,8,12,0,16,17,18,18,19,20,20,21,22,22,23,24,24,25,26,26,27,28,28,29,30,30,31,16,16,18,20,20,22,24,24,26,28,28,30,16,16,20,24,24,28,16,0,15,18,0,18,17,15,14,19,15,19,18,14,13,20,14,20,19,13,12,21,13,21,20,12,11,22,12,22,21,11,10,23,11,23,22,10,9,24,10,24,23,9,8,25,9,25,24,8,7,26,8,26,25,7,6,27,7,27,26,6,5,28,6,28,27,5,4,29,5,29,28,4,3,30,4,30,29,3,2,31,3,31,30,2,1,16,2,16,31,1,0,17,1,17,16,32,33,34,32,34,35,36,37,38,36,38,39,35,34,40,35,40,41,34,33,42,34,42,40,33,32,43,33,43,42,32,35,41,32,41,43,41,40,37,41,37,36,40,42,38,40,38,37,42,43,39,42,39,38,43,41,36,43,36,39,44,45,46,44,46,47,48,49,50,48,50,51,47,46,52,47,52,53,46,45,54,46,54,52,45,44,55,45,55,54,44,47,53,44,53,55,53,52,49,53,49,48,52,54,50,52,50,49,54,55,51,54,51,50,55,53,48,55,48,51,56,57,58,56,58,59,60,61,62,60,62,63,59,58,64,59,64,65,58,57,66,58,66,64,57,56,67,57,67,66,56,59,65,56,65,67,65,64,61,65,61,60,64,66,62,64,62,61,66,67,63,66,63,62,67,65,60,67,60,63,68,69,70,68,70,71,72,73,74,72,74,75,71,70,76,71,76,77,70,69,78,70,78,76,69,68,79,69,79,78,68,71,77,68,77,79,77,76,73,77,73,72,76,78,74,76,74,73,78,79,75,78,75,74,79,77,72,79,72,75]],joint:[[.23335,.23335,.16,.30488,.12629,.16,.33,0,.16,.30488,-.12629,.16,.23335,-.23335,.16,.12629,-.30488,.16,0,-.33,.16,-.12629,-.30488,.16,-.23335,-.23335,.16,-.30488,-.12629,.16,-.33,0,.16,-.30488,.12629,.16,-.23335,.23335,.16,-.12629,.30488,.16,0,.33,.16,.12629,.30488,.16,.2864,.11863,.27,.2192,.2192,.27,.11863,.2864,.27,0,.31,.27,-.11863,.2864,.27,-.2192,.2192,.27,-.2864,.11863,.27,-.31,0,.27,-.2864,-.11863,.27,-.2192,-.2192,.27,-.11863,-.2864,.27,0,-.31,.27,.11863,-.2864,.27,.2192,-.2192,.27,.2864,-.11863,.27,.31,0,.27],[0,1,2,2,3,4,4,5,6,6,7,8,8,9,10,10,11,12,12,13,14,14,15,0,0,2,4,4,6,8,8,10,12,12,14,0,0,4,8,8,12,0,16,17,18,18,19,20,20,21,22,22,23,24,24,25,26,26,27,28,28,29,30,30,31,16,16,18,20,20,22,24,24,26,28,28,30,16,16,20,24,24,28,16,0,15,18,0,18,17,15,14,19,15,19,18,14,13,20,14,20,19,13,12,21,13,21,20,12,11,22,12,22,21,11,10,23,11,23,22,10,9,24,10,24,23,9,8,25,9,25,24,8,7,26,8,26,25,7,6,27,7,27,26,6,5,28,6,28,27,5,4,29,5,29,28,4,3,30,4,30,29,3,2,31,3,31,30,2,1,16,2,16,31,1,0,17,1,17,16]],paint:[[.13435,.13435,.33,.17554,.07271,.33,.19,0,.33,.17554,-.07271,.33,.13435,-.13435,.33,.07271,-.17554,.33,-0,-.19,.33,-.07271,-.17554,.33,-.13435,-.13435,.33,-.17554,-.07271,.33,-.19,-0,.33,-.17554,.07271,.33,-.13435,.13435,.33,-.07271,.17554,.33,0,.19,.33,.07271,.17554,.33,.17554,.07271,.39,.13435,.13435,.39,.07271,.17554,.39,0,.19,.39,-.07271,.17554,.39,-.13435,.13435,.39,-.17554,.07271,.39,-.19,-0,.39,-.17554,-.07271,.39,-.13435,-.13435,.39,-.07271,-.17554,.39,-0,-.19,.39,.07271,-.17554,.39,.13435,-.13435,.39,.17554,-.07271,.39,.19,0,.39,3.84912,1.25994,.608,3.74886,1.57292,.608,3.74886,1.57292,.553,3.84912,1.25994,.553,3.98243,1.36825,.543,3.88979,1.65746,.543,3.88979,1.65746,.598,3.98243,1.36825,.598,-1.25994,3.84912,.608,-1.57292,3.74886,.608,-1.57292,3.74886,.553,-1.25994,3.84912,.553,-1.36825,3.98243,.543,-1.65746,3.88979,.543,-1.65746,3.88979,.598,-1.36825,3.98243,.598,-3.84912,-1.25994,.608,-3.74886,-1.57292,.608,-3.74886,-1.57292,.553,-3.84912,-1.25994,.553,-3.98243,-1.36825,.543,-3.88979,-1.65746,.543,-3.88979,-1.65746,.598,-3.98243,-1.36825,.598,1.25994,-3.84912,.608,1.57292,-3.74886,.608,1.57292,-3.74886,.553,1.25994,-3.84912,.553,1.36825,-3.98243,.543,1.65746,-3.88979,.543,1.65746,-3.88979,.598,1.36825,-3.98243,.598],[0,1,2,2,3,4,4,5,6,6,7,8,8,9,10,10,11,12,12,13,14,14,15,0,0,2,4,4,6,8,8,10,12,12,14,0,0,4,8,8,12,0,16,17,18,18,19,20,20,21,22,22,23,24,24,25,26,26,27,28,28,29,30,30,31,16,16,18,20,20,22,24,24,26,28,28,30,16,16,20,24,24,28,16,0,15,18,0,18,17,15,14,19,15,19,18,14,13,20,14,20,19,13,12,21,13,21,20,12,11,22,12,22,21,11,10,23,11,23,22,10,9,24,10,24,23,9,8,25,9,25,24,8,7,26,8,26,25,7,6,27,7,27,26,6,5,28,6,28,27,5,4,29,5,29,28,4,3,30,4,30,29,3,2,31,3,31,30,2,1,16,2,16,31,1,0,17,1,17,16,32,33,34,32,34,35,36,37,38,36,38,39,35,34,37,35,37,36,34,33,38,34,38,37,33,32,39,33,39,38,32,35,36,32,36,39,40,41,42,40,42,43,44,45,46,44,46,47,43,42,45,43,45,44,42,41,46,42,46,45,41,40,47,41,47,46,40,43,44,40,44,47,48,49,50,48,50,51,52,53,54,52,54,55,51,50,53,51,53,52,50,49,54,50,54,53,49,48,55,49,55,54,48,51,52,48,52,55,56,57,58,56,58,59,60,61,62,60,62,63,59,58,61,59,61,60,58,57,62,58,62,61,57,56,63,57,63,62,56,59,60,56,60,63]],shell:[[.2687,.2687,.66,.35107,.14542,.66,.38,0,.66,.35107,-.14542,.66,.2687,-.2687,.66,.14542,-.35107,.66,0,-.38,.66,-.14542,-.35107,.66,-.2687,-.2687,.66,-.35107,-.14542,.66,-.38,0,.66,-.35107,.14542,.66,-.2687,.2687,.66,-.14542,.35107,.66,0,.38,.66,.14542,.35107,.66,.24945,.10332,.77,.19092,.19092,.77,.10332,.24945,.77,0,.27,.77,-.10332,.24945,.77,-.19092,.19092,.77,-.24945,.10332,.77,-.27,0,.77,-.24945,-.10332,.77,-.19092,-.19092,.77,-.10332,-.24945,.77,0,-.27,.77,.10332,-.24945,.77,.19092,-.19092,.77,.24945,-.10332,.77,.27,0,.77],[0,1,2,2,3,4,4,5,6,6,7,8,8,9,10,10,11,12,12,13,14,14,15,0,0,2,4,4,6,8,8,10,12,12,14,0,0,4,8,8,12,0,16,17,18,18,19,20,20,21,22,22,23,24,24,25,26,26,27,28,28,29,30,30,31,16,16,18,20,20,22,24,24,26,28,28,30,16,16,20,24,24,28,16,0,15,18,0,18,17,15,14,19,15,19,18,14,13,20,14,20,19,13,12,21,13,21,20,12,11,22,12,22,21,11,10,23,11,23,22,10,9,24,10,24,23,9,8,25,9,25,24,8,7,26,8,26,25,7,6,27,7,27,26,6,5,28,6,28,27,5,4,29,5,29,28,4,3,30,4,30,29,3,2,31,3,31,30,2,1,16,2,16,31,1,0,17,1,17,16]],trim:[[.38184,.38184,0,.49889,.20665,0,.54,0,0,.49889,-.20665,0,.38184,-.38184,0,.20665,-.49889,0,0,-.54,0,-.20665,-.49889,0,-.38184,-.38184,0,-.49889,-.20665,0,-.54,0,0,-.49889,.20665,0,-.38184,.38184,0,-.20665,.49889,0,0,.54,0,.20665,.49889,0,.37879,.1569,.16,.28991,.28991,.16,.1569,.37879,.16,0,.41,.16,-.1569,.37879,.16,-.28991,.28991,.16,-.37879,.1569,.16,-.41,0,.16,-.37879,-.1569,.16,-.28991,-.28991,.16,-.1569,-.37879,.16,0,-.41,.16,.1569,-.37879,.16,.28991,-.28991,.16,.37879,-.1569,.16,.41,0,.16,.11102,.11102,.27,.14505,.06008,.27,.157,0,.27,.14505,-.06008,.27,.11102,-.11102,.27,.06008,-.14505,.27,0,-.157,.27,-.06008,-.14505,.27,-.11102,-.11102,.27,-.14505,-.06008,.27,-.157,0,.27,-.14505,.06008,.27,-.11102,.11102,.27,-.06008,.14505,.27,0,.157,.27,.06008,.14505,.27,.14505,.06008,.55,.11102,.11102,.55,.06008,.14505,.55,0,.157,.55,-.06008,.14505,.55,-.11102,.11102,.55,-.14505,.06008,.55,-.157,0,.55,-.14505,-.06008,.55,-.11102,-.11102,.55,-.06008,-.14505,.55,0,-.157,.55,.06008,-.14505,.55,.11102,-.11102,.55,.14505,-.06008,.55,.157,0,.55,.22552,.14828,.63896,.21796,.17188,.59352,.21834,.17067,.54177,.22657,.14499,.49758,.24043,.10171,.4728,.25622,.05243,.47407,.2697,.01035,.50104,.27726,-.01325,.54648,.27687,-.01204,.59823,.26864,.01364,.64242,.25478,.05692,.6672,.23899,.1062,.66593,.75808,.32142,.58811,.7639,.30325,.6231,.77428,.27085,.64387,.78644,.2329,.64484,.79711,.19958,.62576,.80345,.1798,.59174,.80374,.17887,.55189,.79792,.19705,.5169,.78755,.22945,.49613,.77539,.26739,.49516,.76471,.30072,.51424,.75838,.32049,.54826,3.98243,1.36825,.598,3.88979,1.65746,.598,3.88979,1.65746,.543,3.98243,1.36825,.543,4.11675,1.57177,.523,4.07465,1.70319,.523,4.07465,1.70319,.578,4.11675,1.57177,.578,-.01035,.2697,.63896,-.05243,.25622,.66593,-.10171,.24043,.6672,-.14499,.22657,.64242,-.17067,.21834,.59823,-.17188,.21796,.54648,-.14828,.22552,.50104,-.1062,.23899,.47407,-.05692,.25478,.4728,-.01364,.26864,.49758,.01204,.27687,.54177,.01325,.27726,.59352,-.22945,.78755,.64387,-.19705,.79792,.6231,-.17887,.80374,.58811,-.1798,.80345,.54826,-.19958,.79711,.51424,-.2329,.78644,.49516,-.27085,.77428,.49613,-.30325,.7639,.5169,-.32142,.75808,.55189,-.32049,.75838,.59174,-.30072,.76471,.62576,-.26739,.77539,.64484,-1.36825,3.98243,.598,-1.65746,3.88979,.598,-1.65746,3.88979,.543,-1.36825,3.98243,.543,-1.57177,4.11675,.523,-1.70319,4.07465,.523,-1.70319,4.07465,.578,-1.57177,4.11675,.578,-.22552,-.14828,.50104,-.23899,-.1062,.47407,-.25478,-.05692,.4728,-.26864,-.01364,.49758,-.27687,.01204,.54177,-.27726,.01325,.59352,-.2697,-.01035,.63896,-.25622,-.05243,.66593,-.24043,-.10171,.6672,-.22657,-.14499,.64242,-.21834,-.17067,.59823,-.21796,-.17188,.54648,-.77428,-.27085,.49613,-.7639,-.30325,.5169,-.75808,-.32142,.55189,-.75838,-.32049,.59174,-.76471,-.30072,.62576,-.77539,-.26739,.64484,-.78755,-.22945,.64387,-.79792,-.19705,.6231,-.80374,-.17887,.58811,-.80345,-.1798,.54826,-.79711,-.19958,.51424,-.78644,-.2329,.49516,-3.98243,-1.36825,.598,-3.88979,-1.65746,.598,-3.88979,-1.65746,.543,-3.98243,-1.36825,.543,-4.11675,-1.57177,.523,-4.07465,-1.70319,.523,-4.07465,-1.70319,.578,-4.11675,-1.57177,.578,.01035,-.2697,.50104,-.01325,-.27726,.54648,-.01204,-.27687,.59823,.01364,-.26864,.64242,.05692,-.25478,.6672,.1062,-.23899,.66593,.14828,-.22552,.63896,.17188,-.21796,.59352,.17067,-.21834,.54177,.14499,-.22657,.49758,.10171,-.24043,.4728,.05243,-.25622,.47407,.17887,-.80374,.55189,.19705,-.79792,.5169,.22945,-.78755,.49613,.26739,-.77539,.49516,.30072,-.76471,.51424,.32049,-.75838,.54826,.32142,-.75808,.58811,.30325,-.7639,.6231,.27085,-.77428,.64387,.2329,-.78644,.64484,.19958,-.79711,.62576,.1798,-.80345,.59174,1.36825,-3.98243,.598,1.65746,-3.88979,.598,1.65746,-3.88979,.543,1.36825,-3.98243,.543,1.57177,-4.11675,.523,1.70319,-4.07465,.523,1.70319,-4.07465,.578,1.57177,-4.11675,.578],[0,1,2,2,3,4,4,5,6,6,7,8,8,9,10,10,11,12,12,13,14,14,15,0,0,2,4,4,6,8,8,10,12,12,14,0,0,4,8,8,12,0,16,17,18,18,19,20,20,21,22,22,23,24,24,25,26,26,27,28,28,29,30,30,31,16,16,18,20,20,22,24,24,26,28,28,30,16,16,20,24,24,28,16,0,15,18,0,18,17,15,14,19,15,19,18,14,13,20,14,20,19,13,12,21,13,21,20,12,11,22,12,22,21,11,10,23,11,23,22,10,9,24,10,24,23,9,8,25,9,25,24,8,7,26,8,26,25,7,6,27,7,27,26,6,5,28,6,28,27,5,4,29,5,29,28,4,3,30,4,30,29,3,2,31,3,31,30,2,1,16,2,16,31,1,0,17,1,17,16,32,33,34,34,35,36,36,37,38,38,39,40,40,41,42,42,43,44,44,45,46,46,47,32,32,34,36,36,38,40,40,42,44,44,46,32,32,36,40,40,44,32,48,49,50,50,51,52,52,53,54,54,55,56,56,57,58,58,59,60,60,61,62,62,63,48,48,50,52,52,54,56,56,58,60,60,62,48,48,52,56,56,60,48,32,47,50,32,50,49,47,46,51,47,51,50,46,45,52,46,52,51,45,44,53,45,53,52,44,43,54,44,54,53,43,42,55,43,55,54,42,41,56,42,56,55,41,40,57,41,57,56,40,39,58,40,58,57,39,38,59,39,59,58,38,37,60,38,60,59,37,36,61,37,61,60,36,35,62,36,62,61,35,34,63,35,63,62,34,33,48,34,48,63,33,32,49,33,49,48,64,65,66,66,67,68,68,69,70,70,71,72,72,73,74,74,75,64,64,66,68,68,70,72,72,74,64,68,72,64,76,77,78,78,79,80,80,81,82,82,83,84,84,85,86,86,87,76,76,78,80,80,82,84,84,86,76,80,84,76,64,75,78,64,78,77,75,74,79,75,79,78,74,73,80,74,80,79,73,72,81,73,81,80,72,71,82,72,82,81,71,70,83,71,83,82,70,69,84,70,84,83,69,68,85,69,85,84,68,67,86,68,86,85,67,66,87,67,87,86,66,65,76,66,76,87,65,64,77,65,77,76,88,89,90,88,90,91,92,93,94,92,94,95,91,90,93,91,93,92,90,89,94,90,94,93,89,88,95,89,95,94,88,91,92,88,92,95,96,97,98,98,99,100,100,101,102,102,103,104,104,105,106,106,107,96,96,98,100,100,102,104,104,106,96,100,104,96,108,109,110,110,111,112,112,113,114,114,115,116,116,117,118,118,119,108,108,110,112,112,114,116,116,118,108,112,116,108,96,107,110,96,110,109,107,106,111,107,111,110,106,105,112,106,112,111,105,104,113,105,113,112,104,103,114,104,114,113,103,102,115,103,115,114,102,101,116,102,116,115,101,100,117,101,117,116,100,99,118,100,118,117,99,98,119,99,119,118,98,97,108,98,108,119,97,96,109,97,109,108,120,121,122,120,122,123,124,125,126,124,126,127,123,122,125,123,125,124,122,121,126,122,126,125,121,120,127,121,127,126,120,123,124,120,124,127,128,129,130,130,131,132,132,133,134,134,135,136,136,137,138,138,139,128,128,130,132,132,134,136,136,138,128,132,136,128,140,141,142,142,143,144,144,145,146,146,147,148,148,149,150,150,151,140,140,142,144,144,146,148,148,150,140,144,148,140,128,139,142,128,142,141,139,138,143,139,143,142,138,137,144,138,144,143,137,136,145,137,145,144,136,135,146,136,146,145,135,134,147,135,147,146,134,133,148,134,148,147,133,132,149,133,149,148,132,131,150,132,150,149,131,130,151,131,151,150,130,129,140,130,140,151,129,128,141,129,141,140,152,153,154,152,154,155,156,157,158,156,158,159,155,154,157,155,157,156,154,153,158,154,158,157,153,152,159,153,159,158,152,155,156,152,156,159,160,161,162,162,163,164,164,165,166,166,167,168,168,169,170,170,171,160,160,162,164,164,166,168,168,170,160,164,168,160,172,173,174,174,175,176,176,177,178,178,179,180,180,181,182,182,183,172,172,174,176,176,178,180,180,182,172,176,180,172,160,171,174,160,174,173,171,170,175,171,175,174,170,169,176,170,176,175,169,168,177,169,177,176,168,167,178,168,178,177,167,166,179,167,179,178,166,165,180,166,180,179,165,164,181,165,181,180,164,163,182,164,182,181,163,162,183,163,183,182,162,161,172,162,172,183,161,160,173,161,173,172,184,185,186,184,186,187,188,189,190,188,190,191,187,186,189,187,189,188,186,185,190,186,190,189,185,184,191,185,191,190,184,187,188,184,188,191]]},halo:{dark:[[0,-.296,-.33,0,-.4,-.226,0,-.4,.236,0,-.296,.34,0,.296,.34,0,.4,.236,0,.4,-.226,0,.296,-.33,2.78,-.14,.1664,2.78,-.1036,.13,2.78,.1036,.13,2.78,.14,.1664,2.78,.14,.3636,2.78,.1036,.4,2.78,-.1036,.4,2.78,-.14,.3636,.22,.3108,-.32,.22,-.3108,-.32,.22,.42,-.2108,.22,.42,.2308,.22,.3108,.34,.22,-.3108,.34,.22,-.42,.2308,.22,-.42,-.2108,.62,.2072,-.19,.62,-.2072,-.19,.62,.28,-.1172,.62,.28,.2172,.62,.2072,.29,.62,-.2072,.29,.62,-.28,.2172,.62,-.28,-.1172,3.32,.04101,.42101,3.32,.05168,.35367,3.32,-.00907,.32271,3.32,-.05729,.37093,3.32,-.02633,.43168,3.85,.03208,.36366,3.85,.02546,.40546,3.85,-.01634,.41208,3.85,-.03556,.37437,3.85,-.00563,.34444,3.2904,.03527,.41527,3.33242,.05469,.3652,3.35727,-.00147,.33558,3.33062,-.0556,.36735,3.28929,-.03289,.4166,3.73371,.03394,.71149,3.70763,.02189,.74257,3.70694,-.02041,.74339,3.73259,-.03451,.71282,3.74914,-91e-5,.69311,3.3607,.0407,.37282,3.37069,-.02673,.37106,3.31063,-.05721,.38165,3.26352,-.00863,.38996,3.29446,.05188,.3845,3.4435,-.01659,.8964,3.43729,.02526,.89749,3.39618,.0322,.90474,3.37698,-.00536,.90813,3.40622,-.03551,.90297,3.35797,.03797,.40192,3.36301,-.02996,.40483,3.30861,-.05649,.37342,3.26995,-.00495,.35111,3.30046,.05343,.36872,3.08169,-.0186,.85441,3.07857,.02357,.8526,3.04287,.03316,.83199,3.02394,-.00307,.82106,3.04793,-.03506,.83491,3.30554,-.03972,.34028,3.30261,.02792,.33223,3.32371,.05698,.39019,3.33968,.00729,.43407,3.32845,-.05247,.40322,2.81117,.01733,.53162,2.81299,-.02465,.53662,2.82721,-.03257,.57568,2.83418,.00452,.59483,2.82427,.03536,.5676,3.33446,-.03972,.34028,3.33739,.02792,.33223,3.31629,.05698,.39019,3.30032,.00729,.43407,3.31155,-.05247,.40322,2.83275,.01733,.16908,2.83094,-.02465,.17408,2.81672,-.03257,.21314,2.80975,.00452,.23229,2.81966,.03536,.20506,3.28203,-.03797,.40192,3.33954,-.05343,.36872,3.37005,.00495,.35111,3.33139,.05649,.37342,3.27699,.02996,.40483,3.06713,-.03316,-.086,3.03143,-.02357,-.06539,3.02831,.0186,-.06358,3.06207,.03506,-.08308,3.08606,.00307,-.09693,3.2793,-.0407,.37282,3.34554,-.05188,.3845,3.37648,.00863,.38996,3.32937,.05721,.38165,3.26931,.02673,.37106,3.42789,-.0322,-.13915,3.38677,-.02526,-.1464,3.38057,.01659,-.1475,3.41785,.03551,-.14092,3.44709,.00536,-.13577,3.3496,.03527,.41527,3.30758,.05469,.3652,3.28273,-.00147,.33558,3.30938,-.0556,.36735,3.35071,-.03289,.4166,3.7183,.03394,.03014,3.74437,.02189,.06121,3.74506,-.02041,.06204,3.71941,-.03451,.03147,3.70287,-91e-5,.01175],[0,1,2,2,3,4,4,5,6,6,7,0,0,2,4,4,6,0,8,9,10,10,11,12,12,13,14,14,15,8,8,10,12,12,14,8,0,7,16,0,16,17,7,6,18,7,18,16,6,5,19,6,19,18,5,4,20,5,20,19,4,3,21,4,21,20,3,2,22,3,22,21,2,1,23,2,23,22,1,0,17,1,17,23,17,16,24,17,24,25,16,18,26,16,26,24,18,19,27,18,27,26,19,20,28,19,28,27,20,21,29,20,29,28,21,22,30,21,30,29,22,23,31,22,31,30,23,17,25,23,25,31,25,24,10,25,10,9,24,26,11,24,11,10,26,27,12,26,12,11,27,28,13,27,13,12,28,29,14,28,14,13,29,30,15,29,15,14,30,31,8,30,8,15,31,25,9,31,9,8,32,33,34,34,35,36,34,36,32,37,38,39,39,40,41,39,41,37,32,36,39,32,39,38,36,35,40,36,40,39,35,34,41,35,41,40,34,33,37,34,37,41,33,32,38,33,38,37,42,43,44,44,45,46,44,46,42,47,48,49,49,50,51,49,51,47,42,46,49,42,49,48,46,45,50,46,50,49,45,44,51,45,51,50,44,43,47,44,47,51,43,42,48,43,48,47,52,53,54,54,55,56,54,56,52,57,58,59,59,60,61,59,61,57,52,56,59,52,59,58,56,55,60,56,60,59,55,54,61,55,61,60,54,53,57,54,57,61,53,52,58,53,58,57,62,63,64,64,65,66,64,66,62,67,68,69,69,70,71,69,71,67,62,66,69,62,69,68,66,65,70,66,70,69,65,64,71,65,71,70,64,63,67,64,67,71,63,62,68,63,68,67,72,73,74,74,75,76,74,76,72,77,78,79,79,80,81,79,81,77,72,76,79,72,79,78,76,75,80,76,80,79,75,74,81,75,81,80,74,73,77,74,77,81,73,72,78,73,78,77,82,83,84,84,85,86,84,86,82,87,88,89,89,90,91,89,91,87,82,86,89,82,89,88,86,85,90,86,90,89,85,84,91,85,91,90,84,83,87,84,87,91,83,82,88,83,88,87,92,93,94,94,95,96,94,96,92,97,98,99,99,100,101,99,101,97,92,96,99,92,99,98,96,95,100,96,100,99,95,94,101,95,101,100,94,93,97,94,97,101,93,92,98,93,98,97,102,103,104,104,105,106,104,106,102,107,108,109,109,110,111,109,111,107,102,106,109,102,109,108,106,105,110,106,110,109,105,104,111,105,111,110,104,103,107,104,107,111,103,102,108,103,108,107,112,113,114,114,115,116,114,116,112,117,118,119,119,120,121,119,121,117,112,116,119,112,119,118,116,115,120,116,120,119,115,114,121,115,121,120,114,113,117,114,117,121,113,112,118,113,118,117]],joint:[[3.74285,-.17,.80285,3.81722,-.17,.71223,3.81722,.17,.71223,3.74285,.17,.80285,3.87248,-.17,.60884,3.87248,.17,.60884,3.90651,-.17,.49666,3.90651,.17,.49666,3.918,-.17,.38,3.918,.17,.38,3.90651,-.17,.26334,3.90651,.17,.26334,3.87248,-.17,.15116,3.87248,.17,.15116,3.81722,-.17,.04777,3.81722,.17,.04777,3.74285,-.17,-.04285,3.74285,.17,-.04285,3.65223,-.17,-.11722,3.65223,.17,-.11722,3.54884,-.17,-.17248,3.54884,.17,-.17248,3.43666,-.17,-.20651,3.43666,.17,-.20651,3.32,-.17,-.218,3.32,.17,-.218,3.20334,-.17,-.20651,3.20334,.17,-.20651,3.09116,-.17,-.17248,3.09116,.17,-.17248,2.98777,-.17,-.11722,2.98777,.17,-.11722,2.89715,-.17,-.04285,2.89715,.17,-.04285,2.82278,-.17,.04777,2.82278,.17,.04777,2.76752,-.17,.15116,2.76752,.17,.15116,2.73349,-.17,.26334,2.73349,.17,.26334,2.722,-.17,.38,2.722,.17,.38,2.73349,-.17,.49666,2.73349,.17,.49666,2.76752,-.17,.60884,2.76752,.17,.60884,2.82278,-.17,.71223,2.82278,.17,.71223,2.89715,-.17,.80285,2.89715,.17,.80285,2.98777,-.17,.87722,2.98777,.17,.87722,3.09116,-.17,.93248,3.09116,.17,.93248,3.20334,-.17,.96651,3.20334,.17,.96651,3.32,-.17,.978,3.32,.17,.978,3.43666,-.17,.96651,3.43666,.17,.96651,3.54884,-.17,.93248,3.54884,.17,.93248,3.65223,-.17,.87722,3.65223,.17,.87722,3.72742,.17,.65223,3.66648,.17,.72648,3.7727,.17,.56751,3.80058,.17,.47559,3.81,.17,.38,3.80058,.17,.28441,3.7727,.17,.19249,3.72742,.17,.10777,3.66648,.17,.03352,3.59223,.17,-.02742,3.50751,.17,-.0727,3.41559,.17,-.10058,3.32,.17,-.11,3.22441,.17,-.10058,3.13249,.17,-.0727,3.04777,.17,-.02742,2.97352,.17,.03352,2.91258,.17,.10777,2.8673,.17,.19249,2.83942,.17,.28441,2.83,.17,.38,2.83942,.17,.47559,2.8673,.17,.56751,2.91258,.17,.65223,2.97352,.17,.72648,3.04777,.17,.78742,3.13249,.17,.8327,3.22441,.17,.86058,3.32,.17,.87,3.41559,.17,.86058,3.50751,.17,.8327,3.59223,.17,.78742,3.72742,-.17,.65223,3.66648,-.17,.72648,3.7727,-.17,.56751,3.80058,-.17,.47559,3.81,-.17,.38,3.80058,-.17,.28441,3.7727,-.17,.19249,3.72742,-.17,.10777,3.66648,-.17,.03352,3.59223,-.17,-.02742,3.50751,-.17,-.0727,3.41559,-.17,-.10058,3.32,-.17,-.11,3.22441,-.17,-.10058,3.13249,-.17,-.0727,3.04777,-.17,-.02742,2.97352,-.17,.03352,2.91258,-.17,.10777,2.8673,-.17,.19249,2.83942,-.17,.28441,2.83,-.17,.38,2.83942,-.17,.47559,2.8673,-.17,.56751,2.91258,-.17,.65223,2.97352,-.17,.72648,3.04777,-.17,.78742,3.13249,-.17,.8327,3.22441,-.17,.86058,3.32,-.17,.87,3.41559,-.17,.86058,3.50751,-.17,.8327,3.59223,-.17,.78742],[0,1,2,0,2,3,1,4,5,1,5,2,4,6,7,4,7,5,6,8,9,6,9,7,8,10,11,8,11,9,10,12,13,10,13,11,12,14,15,12,15,13,14,16,17,14,17,15,16,18,19,16,19,17,18,20,21,18,21,19,20,22,23,20,23,21,22,24,25,22,25,23,24,26,27,24,27,25,26,28,29,26,29,27,28,30,31,28,31,29,30,32,33,30,33,31,32,34,35,32,35,33,34,36,37,34,37,35,36,38,39,36,39,37,38,40,41,38,41,39,40,42,43,40,43,41,42,44,45,42,45,43,44,46,47,44,47,45,46,48,49,46,49,47,48,50,51,48,51,49,50,52,53,50,53,51,52,54,55,52,55,53,54,56,57,54,57,55,56,58,59,56,59,57,58,60,61,58,61,59,60,62,63,60,63,61,62,0,3,62,3,63,3,2,64,3,64,65,2,5,66,2,66,64,5,7,67,5,67,66,7,9,68,7,68,67,9,11,69,9,69,68,11,13,70,11,70,69,13,15,71,13,71,70,15,17,72,15,72,71,17,19,73,17,73,72,19,21,74,19,74,73,21,23,75,21,75,74,23,25,76,23,76,75,25,27,77,25,77,76,27,29,78,27,78,77,29,31,79,29,79,78,31,33,80,31,80,79,33,35,81,33,81,80,35,37,82,35,82,81,37,39,83,37,83,82,39,41,84,39,84,83,41,43,85,41,85,84,43,45,86,43,86,85,45,47,87,45,87,86,47,49,88,47,88,87,49,51,89,49,89,88,51,53,90,51,90,89,53,55,91,53,91,90,55,57,92,55,92,91,57,59,93,57,93,92,59,61,94,59,94,93,61,63,95,61,95,94,63,3,65,63,65,95,65,64,96,65,96,97,64,66,98,64,98,96,66,67,99,66,99,98,67,68,100,67,100,99,68,69,101,68,101,100,69,70,102,69,102,101,70,71,103,70,103,102,71,72,104,71,104,103,72,73,105,72,105,104,73,74,106,73,106,105,74,75,107,74,107,106,75,76,108,75,108,107,76,77,109,76,109,108,77,78,110,77,110,109,78,79,111,78,111,110,79,80,112,79,112,111,80,81,113,80,113,112,81,82,114,81,114,113,82,83,115,82,115,114,83,84,116,83,116,115,84,85,117,84,117,116,85,86,118,85,118,117,86,87,119,86,119,118,87,88,120,87,120,119,88,89,121,88,121,120,89,90,122,89,122,121,90,91,123,90,123,122,91,92,124,91,124,123,92,93,125,92,125,124,93,94,126,93,126,125,94,95,127,94,127,126,95,65,97,95,97,127,97,96,1,97,1,0,96,98,4,96,4,1,98,99,6,98,6,4,99,100,8,99,8,6,100,101,10,100,10,8,101,102,12,101,12,10,102,103,14,102,14,12,103,104,16,103,16,14,104,105,18,104,18,16,105,106,20,105,20,18,106,107,22,106,22,20,107,108,24,107,24,22,108,109,26,108,26,24,109,110,28,109,28,26,110,111,30,110,30,28,111,112,32,111,32,30,112,113,34,112,34,32,113,114,36,113,36,34,114,115,38,114,38,36,115,116,40,115,40,38,116,117,42,116,42,40,117,118,44,117,44,42,118,119,46,118,46,44,119,120,48,119,48,46,120,121,50,120,50,48,121,122,52,121,52,50,122,123,54,122,54,52,123,124,56,123,56,54,124,125,58,124,58,56,125,126,60,125,60,58,126,127,62,126,62,60,127,97,0,127,0,62]],paint:[[.54,-.26122,-.12,.54,-.353,-.02822,.54,-.353,.26822,.54,-.26122,.36,.54,.26122,.36,.54,.353,.26822,.54,.353,-.02822,.54,.26122,-.12,.79,-.33,-2e-4,.79,-.2442,-.086,.79,.2442,-.086,.79,.33,-2e-4,.79,.33,.2842,.79,.2442,.37,.79,-.2442,.37,.79,-.33,.2842,3.81,-.1075,1.24,3.88,-.1075,1.49,3.42,-.1075,1.49,3.22,-.1075,1.24,3.22,.1075,1.24,3.42,.1075,1.49,3.88,.1075,1.49,3.81,.1075,1.24,3.77326,-.178,.83326,3.85297,-.178,.73612,3.85297,.178,.73612,3.77326,.178,.83326,3.91221,-.178,.6253,3.91221,.178,.6253,3.94868,-.178,.50505,3.94868,.178,.50505,3.961,-.178,.38,3.961,.178,.38,3.94868,-.178,.25495,3.94868,.178,.25495,3.91221,-.178,.1347,3.91221,.178,.1347,3.85297,-.178,.02388,3.85297,.178,.02388,3.77326,-.178,-.07326,3.77326,.178,-.07326,3.67612,-.178,-.15297,3.67612,.178,-.15297,3.5653,-.178,-.21221,3.5653,.178,-.21221,3.44505,-.178,-.24868,3.44505,.178,-.24868,3.32,-.178,-.261,3.32,.178,-.261,3.19495,-.178,-.24868,3.19495,.178,-.24868,3.0747,-.178,-.21221,3.0747,.178,-.21221,2.96388,-.178,-.15297,2.96388,.178,-.15297,2.86674,-.178,-.07326,2.86674,.178,-.07326,2.78703,-.178,.02388,2.78703,.178,.02388,2.72779,-.178,.1347,2.72779,.178,.1347,2.69132,-.178,.25495,2.69132,.178,.25495,2.679,-.178,.38,2.679,.178,.38,2.69132,-.178,.50505,2.69132,.178,.50505,2.72779,-.178,.6253,2.72779,.178,.6253,2.78703,-.178,.73612,2.78703,.178,.73612,2.86674,-.178,.83326,2.86674,.178,.83326,2.96388,-.178,.91297,2.96388,.178,.91297,3.0747,-.178,.97221,3.0747,.178,.97221,3.19495,-.178,1.00868,3.19495,.178,1.00868,3.32,-.178,1.021,3.32,.178,1.021,3.44505,-.178,1.00868,3.44505,.178,1.00868,3.5653,-.178,.97221,3.5653,.178,.97221,3.67612,-.178,.91297,3.67612,.178,.91297,3.81805,.178,.71279,3.74356,.178,.80356,3.8734,.178,.60923,3.90749,.178,.49686,3.919,.178,.38,3.90749,.178,.26314,3.8734,.178,.15077,3.81805,.178,.04721,3.74356,.178,-.04356,3.65279,.178,-.11805,3.54923,.178,-.1734,3.43686,.178,-.20749,3.32,.178,-.219,3.20314,.178,-.20749,3.09077,.178,-.1734,2.98721,.178,-.11805,2.89644,.178,-.04356,2.82195,.178,.04721,2.7666,.178,.15077,2.73251,.178,.26314,2.721,.178,.38,2.73251,.178,.49686,2.7666,.178,.60923,2.82195,.178,.71279,2.89644,.178,.80356,2.98721,.178,.87805,3.09077,.178,.9334,3.20314,.178,.96749,3.32,.178,.979,3.43686,.178,.96749,3.54923,.178,.9334,3.65279,.178,.87805,3.81805,-.178,.71279,3.74356,-.178,.80356,3.8734,-.178,.60923,3.90749,-.178,.49686,3.919,-.178,.38,3.90749,-.178,.26314,3.8734,-.178,.15077,3.81805,-.178,.04721,3.74356,-.178,-.04356,3.65279,-.178,-.11805,3.54923,-.178,-.1734,3.43686,-.178,-.20749,3.32,-.178,-.219,3.20314,-.178,-.20749,3.09077,-.178,-.1734,2.98721,-.178,-.11805,2.89644,-.178,-.04356,2.82195,-.178,.04721,2.7666,-.178,.15077,2.73251,-.178,.26314,2.721,-.178,.38,2.73251,-.178,.49686,2.7666,-.178,.60923,2.82195,-.178,.71279,2.89644,-.178,.80356,2.98721,-.178,.87805,3.09077,-.178,.9334,3.20314,-.178,.96749,3.32,-.178,.979,3.43686,-.178,.96749,3.54923,-.178,.9334,3.65279,-.178,.87805],[0,1,2,2,3,4,4,5,6,6,7,0,0,2,4,4,6,0,8,9,10,10,11,12,12,13,14,14,15,8,8,10,12,12,14,8,0,7,10,0,10,9,7,6,11,7,11,10,6,5,12,6,12,11,5,4,13,5,13,12,4,3,14,4,14,13,3,2,15,3,15,14,2,1,8,2,8,15,1,0,9,1,9,8,16,17,18,16,18,19,20,21,22,20,22,23,19,18,21,19,21,20,18,17,22,18,22,21,17,16,23,17,23,22,16,19,20,16,20,23,24,25,26,24,26,27,25,28,29,25,29,26,28,30,31,28,31,29,30,32,33,30,33,31,32,34,35,32,35,33,34,36,37,34,37,35,36,38,39,36,39,37,38,40,41,38,41,39,40,42,43,40,43,41,42,44,45,42,45,43,44,46,47,44,47,45,46,48,49,46,49,47,48,50,51,48,51,49,50,52,53,50,53,51,52,54,55,52,55,53,54,56,57,54,57,55,56,58,59,56,59,57,58,60,61,58,61,59,60,62,63,60,63,61,62,64,65,62,65,63,64,66,67,64,67,65,66,68,69,66,69,67,68,70,71,68,71,69,70,72,73,70,73,71,72,74,75,72,75,73,74,76,77,74,77,75,76,78,79,76,79,77,78,80,81,78,81,79,80,82,83,80,83,81,82,84,85,82,85,83,84,86,87,84,87,85,86,24,27,86,27,87,27,26,88,27,88,89,26,29,90,26,90,88,29,31,91,29,91,90,31,33,92,31,92,91,33,35,93,33,93,92,35,37,94,35,94,93,37,39,95,37,95,94,39,41,96,39,96,95,41,43,97,41,97,96,43,45,98,43,98,97,45,47,99,45,99,98,47,49,100,47,100,99,49,51,101,49,101,100,51,53,102,51,102,101,53,55,103,53,103,102,55,57,104,55,104,103,57,59,105,57,105,104,59,61,106,59,106,105,61,63,107,61,107,106,63,65,108,63,108,107,65,67,109,65,109,108,67,69,110,67,110,109,69,71,111,69,111,110,71,73,112,71,112,111,73,75,113,73,113,112,75,77,114,75,114,113,77,79,115,77,115,114,79,81,116,79,116,115,81,83,117,81,117,116,83,85,118,83,118,117,85,87,119,85,119,118,87,27,89,87,89,119,89,88,120,89,120,121,88,90,122,88,122,120,90,91,123,90,123,122,91,92,124,91,124,123,92,93,125,92,125,124,93,94,126,93,126,125,94,95,127,94,127,126,95,96,128,95,128,127,96,97,129,96,129,128,97,98,130,97,130,129,98,99,131,98,131,130,99,100,132,99,132,131,100,101,133,100,133,132,101,102,134,101,134,133,102,103,135,102,135,134,103,104,136,103,136,135,104,105,137,104,137,136,105,106,138,105,138,137,106,107,139,106,139,138,107,108,140,107,140,139,108,109,141,108,141,140,109,110,142,109,142,141,110,111,143,110,143,142,111,112,144,111,144,143,112,113,145,112,145,144,113,114,146,113,146,145,114,115,147,114,147,146,115,116,148,115,148,147,116,117,149,116,149,148,117,118,150,117,150,149,118,119,151,118,151,150,119,89,121,119,121,151,121,120,25,121,25,24,120,122,28,120,28,25,122,123,30,122,30,28,123,124,32,123,32,30,124,125,34,124,34,32,125,126,36,125,36,34,126,127,38,126,38,36,127,128,40,127,40,38,128,129,42,128,42,40,129,130,44,129,44,42,130,131,46,130,46,44,131,132,48,131,48,46,132,133,50,132,50,48,133,134,52,133,52,50,134,135,54,134,54,52,135,136,56,135,56,54,136,137,58,136,58,56,137,138,60,137,60,58,138,139,62,138,62,60,139,140,64,139,64,62,140,141,66,140,66,64,141,142,68,141,68,66,142,143,70,142,70,68,143,144,72,143,72,70,144,145,74,144,74,72,145,146,76,145,76,74,146,147,78,146,78,76,147,148,80,147,80,78,148,149,82,148,82,80,149,150,84,149,84,82,150,151,86,150,86,84,151,121,24,151,24,86]],shell:[[.16,-.3256,-.18,.16,-.44,-.0656,.16,-.44,.2056,.16,-.3256,.32,.16,.3256,.32,.16,.44,.2056,.16,.44,-.0656,.16,.3256,-.18,2.78,-.11,.2886,2.78,-.0814,.26,2.78,.0814,.26,2.78,.11,.2886,2.78,.11,.3714,2.78,.0814,.4,2.78,-.0814,.4,2.78,-.11,.3714,.49,.25974,-.1,.49,-.25974,-.1,.49,.351,-.00874,.49,.351,.26874,.49,.25974,.36,.49,-.25974,.36,.49,-.351,.26874,.49,-.351,-.00874,2.48,.1258,.216,2.48,-.1258,.216,2.48,.17,.2602,2.48,.17,.4078,2.48,.1258,.452,2.48,-.1258,.452,2.48,-.17,.4078,2.48,-.17,.2602,3.35,-.1,1,3.77,-.1,.83,3.86,-.1,1.48,3.42,-.1,1.48,2.84,-.1,.81,3.35,.1,1,2.84,.1,.81,3.42,.1,1.48,3.86,.1,1.48,3.77,.1,.83,3.81215,-.154,.87215,3.8987,-.154,.76668,3.8987,.154,.76668,3.81215,.154,.87215,3.96302,-.154,.64635,3.96302,.154,.64635,4.00263,-.154,.51578,4.00263,.154,.51578,4.016,-.154,.38,4.016,.154,.38,4.00263,-.154,.24422,4.00263,.154,.24422,3.96302,-.154,.11365,3.96302,.154,.11365,3.8987,-.154,-.00668,3.8987,.154,-.00668,3.81215,-.154,-.11215,3.81215,.154,-.11215,3.70668,-.154,-.1987,3.70668,.154,-.1987,3.58635,-.154,-.26302,3.58635,.154,-.26302,3.45578,-.154,-.30263,3.45578,.154,-.30263,3.32,-.154,-.316,3.32,.154,-.316,3.18422,-.154,-.30263,3.18422,.154,-.30263,3.05365,-.154,-.26302,3.05365,.154,-.26302,2.93332,-.154,-.1987,2.93332,.154,-.1987,2.82785,-.154,-.11215,2.82785,.154,-.11215,2.7413,-.154,-.00668,2.7413,.154,-.00668,2.67698,-.154,.11365,2.67698,.154,.11365,2.63737,-.154,.24422,2.63737,.154,.24422,2.624,-.154,.38,2.624,.154,.38,2.63737,-.154,.51578,2.63737,.154,.51578,2.67698,-.154,.64635,2.67698,.154,.64635,2.7413,-.154,.76668,2.7413,.154,.76668,2.82785,-.154,.87215,2.82785,.154,.87215,2.93332,-.154,.9587,2.93332,.154,.9587,3.05365,-.154,1.02302,3.05365,.154,1.02302,3.18422,-.154,1.06263,3.18422,.154,1.06263,3.32,-.154,1.076,3.32,.154,1.076,3.45578,-.154,1.06263,3.45578,.154,1.06263,3.58635,-.154,1.02302,3.58635,.154,1.02302,3.70668,-.154,.9587,3.70668,.154,.9587,3.75486,.154,.67056,3.68982,.154,.74982,3.80319,.154,.58014,3.83295,.154,.48203,3.843,.154,.38,3.83295,.154,.27797,3.80319,.154,.17986,3.75486,.154,.08944,3.68982,.154,.01018,3.61056,.154,-.05486,3.52014,.154,-.10319,3.42203,.154,-.13295,3.32,.154,-.143,3.21797,.154,-.13295,3.11986,.154,-.10319,3.02944,.154,-.05486,2.95018,.154,.01018,2.88514,.154,.08944,2.83681,.154,.17986,2.80705,.154,.27797,2.797,.154,.38,2.80705,.154,.48203,2.83681,.154,.58014,2.88514,.154,.67056,2.95018,.154,.74982,3.02944,.154,.81486,3.11986,.154,.86319,3.21797,.154,.89295,3.32,.154,.903,3.42203,.154,.89295,3.52014,.154,.86319,3.61056,.154,.81486,3.75486,-.154,.67056,3.68982,-.154,.74982,3.80319,-.154,.58014,3.83295,-.154,.48203,3.843,-.154,.38,3.83295,-.154,.27797,3.80319,-.154,.17986,3.75486,-.154,.08944,3.68982,-.154,.01018,3.61056,-.154,-.05486,3.52014,-.154,-.10319,3.42203,-.154,-.13295,3.32,-.154,-.143,3.21797,-.154,-.13295,3.11986,-.154,-.10319,3.02944,-.154,-.05486,2.95018,-.154,.01018,2.88514,-.154,.08944,2.83681,-.154,.17986,2.80705,-.154,.27797,2.797,-.154,.38,2.80705,-.154,.48203,2.83681,-.154,.58014,2.88514,-.154,.67056,2.95018,-.154,.74982,3.02944,-.154,.81486,3.11986,-.154,.86319,3.21797,-.154,.89295,3.32,-.154,.903,3.42203,-.154,.89295,3.52014,-.154,.86319,3.61056,-.154,.81486],[0,1,2,2,3,4,4,5,6,6,7,0,0,2,4,4,6,0,8,9,10,10,11,12,12,13,14,14,15,8,8,10,12,12,14,8,0,7,16,0,16,17,7,6,18,7,18,16,6,5,19,6,19,18,5,4,20,5,20,19,4,3,21,4,21,20,3,2,22,3,22,21,2,1,23,2,23,22,1,0,17,1,17,23,17,16,24,17,24,25,16,18,26,16,26,24,18,19,27,18,27,26,19,20,28,19,28,27,20,21,29,20,29,28,21,22,30,21,30,29,22,23,31,22,31,30,23,17,25,23,25,31,25,24,10,25,10,9,24,26,11,24,11,10,26,27,12,26,12,11,27,28,13,27,13,12,28,29,14,28,14,13,29,30,15,29,15,14,30,31,8,30,8,15,31,25,9,31,9,8,32,33,34,34,35,36,32,34,36,37,38,39,39,40,41,39,41,37,36,35,39,36,39,38,35,34,40,35,40,39,34,33,41,34,41,40,33,32,37,33,37,41,32,36,38,32,38,37,42,43,44,42,44,45,43,46,47,43,47,44,46,48,49,46,49,47,48,50,51,48,51,49,50,52,53,50,53,51,52,54,55,52,55,53,54,56,57,54,57,55,56,58,59,56,59,57,58,60,61,58,61,59,60,62,63,60,63,61,62,64,65,62,65,63,64,66,67,64,67,65,66,68,69,66,69,67,68,70,71,68,71,69,70,72,73,70,73,71,72,74,75,72,75,73,74,76,77,74,77,75,76,78,79,76,79,77,78,80,81,78,81,79,80,82,83,80,83,81,82,84,85,82,85,83,84,86,87,84,87,85,86,88,89,86,89,87,88,90,91,88,91,89,90,92,93,90,93,91,92,94,95,92,95,93,94,96,97,94,97,95,96,98,99,96,99,97,98,100,101,98,101,99,100,102,103,100,103,101,102,104,105,102,105,103,104,42,45,104,45,105,45,44,106,45,106,107,44,47,108,44,108,106,47,49,109,47,109,108,49,51,110,49,110,109,51,53,111,51,111,110,53,55,112,53,112,111,55,57,113,55,113,112,57,59,114,57,114,113,59,61,115,59,115,114,61,63,116,61,116,115,63,65,117,63,117,116,65,67,118,65,118,117,67,69,119,67,119,118,69,71,120,69,120,119,71,73,121,71,121,120,73,75,122,73,122,121,75,77,123,75,123,122,77,79,124,77,124,123,79,81,125,79,125,124,81,83,126,81,126,125,83,85,127,83,127,126,85,87,128,85,128,127,87,89,129,87,129,128,89,91,130,89,130,129,91,93,131,91,131,130,93,95,132,93,132,131,95,97,133,95,133,132,97,99,134,97,134,133,99,101,135,99,135,134,101,103,136,101,136,135,103,105,137,103,137,136,105,45,107,105,107,137,107,106,138,107,138,139,106,108,140,106,140,138,108,109,141,108,141,140,109,110,142,109,142,141,110,111,143,110,143,142,111,112,144,111,144,143,112,113,145,112,145,144,113,114,146,113,146,145,114,115,147,114,147,146,115,116,148,115,148,147,116,117,149,116,149,148,117,118,150,117,150,149,118,119,151,118,151,150,119,120,152,119,152,151,120,121,153,120,153,152,121,122,154,121,154,153,122,123,155,122,155,154,123,124,156,123,156,155,124,125,157,124,157,156,125,126,158,125,158,157,126,127,159,126,159,158,127,128,160,127,160,159,128,129,161,128,161,160,129,130,162,129,162,161,130,131,163,130,163,162,131,132,164,131,164,163,132,133,165,132,165,164,133,134,166,133,166,165,134,135,167,134,167,166,135,136,168,135,168,167,136,137,169,136,169,168,137,107,139,137,139,169,139,138,43,139,43,42,138,140,46,138,46,43,140,141,48,140,48,46,141,142,50,141,50,48,142,143,52,142,52,50,143,144,54,143,54,52,144,145,56,144,56,54,145,146,58,145,58,56,146,147,60,146,60,58,147,148,62,147,62,60,148,149,64,148,64,62,149,150,66,149,66,64,150,151,68,150,68,66,151,152,70,151,70,68,152,153,72,152,72,70,153,154,74,153,74,72,154,155,76,154,76,74,155,156,78,155,78,76,156,157,80,156,80,78,157,158,82,157,82,80,158,159,84,158,84,82,159,160,86,159,86,84,160,161,88,160,88,86,161,162,90,161,90,88,162,163,92,162,92,90,163,164,94,163,94,92,164,165,96,164,96,94,165,166,98,165,98,96,166,167,100,166,100,98,167,168,102,167,102,100,168,169,104,168,104,102,169,139,42,169,42,104]],trim:[[3.25,-.07,-.2,2.8,-.07,-.046,3.39,-.07,-.66,3.69,-.07,-.66,3.6,-.07,-.16,3.39,.07,-.66,2.8,.07,-.046,3.25,.07,-.2,3.6,.07,-.16,3.69,.07,-.66,3.42112,-.2,.48112,3.35701,-.2,.51813,3.28299,-.2,.51813,3.21888,-.2,.48112,3.18187,-.2,.41701,3.18187,-.2,.34299,3.21888,-.2,.27888,3.28299,-.2,.24187,3.35701,-.2,.24187,3.42112,-.2,.27888,3.45813,-.2,.34299,3.45813,-.2,.41701,3.35701,.2,.51813,3.42112,.2,.48112,3.45813,.2,.41701,3.45813,.2,.34299,3.42112,.2,.27888,3.35701,.2,.24187,3.28299,.2,.24187,3.21888,.2,.27888,3.18187,.2,.34299,3.18187,.2,.41701,3.21888,.2,.48112,3.28299,.2,.51813],[0,1,2,2,3,4,0,2,4,5,6,7,7,8,9,7,9,5,1,6,5,1,5,2,2,5,9,2,9,3,3,9,8,3,8,4,4,8,7,4,7,0,0,7,6,0,6,1,10,11,12,12,13,14,14,15,16,16,17,18,18,19,20,20,21,10,10,12,14,14,16,18,18,20,10,14,18,10,22,23,24,24,25,26,26,27,28,28,29,30,30,31,32,32,33,22,22,24,26,26,28,30,30,32,22,26,30,22,10,21,24,10,24,23,21,20,25,21,25,24,20,19,26,20,26,25,19,18,27,19,27,26,18,17,28,18,28,27,17,16,29,17,29,28,16,15,30,16,30,29,15,14,31,15,31,30,14,13,32,14,32,31,13,12,33,13,33,32,12,11,22,12,22,33,11,10,23,11,23,22]]},fork:{dark:[[0,-.296,-.33,0,-.4,-.226,0,-.4,.236,0,-.296,.34,0,.296,.34,0,.4,.236,0,.4,-.226,0,.296,-.33,3.67,-.14,.1664,3.67,-.1036,.13,3.67,.1036,.13,3.67,.14,.1664,3.67,.14,.3636,3.67,.1036,.4,3.67,-.1036,.4,3.67,-.14,.3636,.22,.3108,-.32,.22,-.3108,-.32,.22,.42,-.2108,.22,.42,.2308,.22,.3108,.34,.22,-.3108,.34,.22,-.42,.2308,.22,-.42,-.2108,.62,.2072,-.19,.62,-.2072,-.19,.62,.28,-.1172,.62,.28,.2172,.62,.2072,.29,.62,-.2072,.29,.62,-.28,.2172,.62,-.28,-.1172,3.5,.18385,.47385,3.5,.25114,.35729,3.5,.25114,.22271,3.5,.18385,.10615,3.5,.06729,.03886,3.5,-.06729,.03886,3.5,-.18385,.10615,3.5,-.25114,.22271,3.5,-.25114,.35729,3.5,-.18385,.47385,3.5,-.06729,.54114,3.5,.06729,.54114,3.88,.22216,.34953,3.88,.16263,.45263,3.88,.05953,.51216,3.88,-.05953,.51216,3.88,-.16263,.45263,3.88,-.22216,.34953,3.88,-.22216,.23047,3.88,-.16263,.12737,3.88,-.05953,.06784,3.88,.05953,.06784,3.88,.16263,.12737,3.88,.22216,.23047],[0,1,2,2,3,4,4,5,6,6,7,0,0,2,4,4,6,0,8,9,10,10,11,12,12,13,14,14,15,8,8,10,12,12,14,8,0,7,16,0,16,17,7,6,18,7,18,16,6,5,19,6,19,18,5,4,20,5,20,19,4,3,21,4,21,20,3,2,22,3,22,21,2,1,23,2,23,22,1,0,17,1,17,23,17,16,24,17,24,25,16,18,26,16,26,24,18,19,27,18,27,26,19,20,28,19,28,27,20,21,29,20,29,28,21,22,30,21,30,29,22,23,31,22,31,30,23,17,25,23,25,31,25,24,10,25,10,9,24,26,11,24,11,10,26,27,12,26,12,11,27,28,13,27,13,12,28,29,14,28,14,13,29,30,15,29,15,14,30,31,8,30,8,15,31,25,9,31,9,8,32,33,34,34,35,36,36,37,38,38,39,40,40,41,42,42,43,32,32,34,36,36,38,40,40,42,32,36,40,32,44,45,46,46,47,48,48,49,50,50,51,52,52,53,54,54,55,44,44,46,48,48,50,52,52,54,44,48,52,44,32,43,46,32,46,45,43,42,47,43,47,46,42,41,48,42,48,47,41,40,49,41,49,48,40,39,50,40,50,49,39,38,51,39,51,50,38,37,52,38,52,51,37,36,53,37,53,52,36,35,54,36,54,53,35,34,55,35,55,54,34,33,44,34,44,55,33,32,45,33,45,44]],ice:[[3.88,.10324,.39324,3.88,.14103,.32779,3.88,.14103,.25221,3.88,.10324,.18676,3.88,.03779,.14897,3.88,-.03779,.14897,3.88,-.10324,.18676,3.88,-.14103,.25221,3.88,-.14103,.32779,3.88,-.10324,.39324,3.88,-.03779,.43103,3.88,.03779,.43103,3.89,.14103,.32779,3.89,.10324,.39324,3.89,.03779,.43103,3.89,-.03779,.43103,3.89,-.10324,.39324,3.89,-.14103,.32779,3.89,-.14103,.25221,3.89,-.10324,.18676,3.89,-.03779,.14897,3.89,.03779,.14897,3.89,.10324,.18676,3.89,.14103,.25221],[0,1,2,2,3,4,4,5,6,6,7,8,8,9,10,10,11,0,0,2,4,4,6,8,8,10,0,4,8,0,12,13,14,14,15,16,16,17,18,18,19,20,20,21,22,22,23,12,12,14,16,16,18,20,20,22,12,16,20,12,0,11,14,0,14,13,11,10,15,11,15,14,10,9,16,10,16,15,9,8,17,9,17,16,8,7,18,8,18,17,7,6,19,7,19,18,6,5,20,6,20,19,5,4,21,5,21,20,4,3,22,4,22,21,3,2,23,3,23,22,2,1,12,2,12,23,1,0,13,1,13,12]],paint:[[.54,-.26122,-.12,.54,-.353,-.02822,.54,-.353,.26822,.54,-.26122,.36,.54,.26122,.36,.54,.353,.26822,.54,.353,-.02822,.54,.26122,-.12,.79,-.33,-2e-4,.79,-.2442,-.086,.79,.2442,-.086,.79,.33,-2e-4,.79,.33,.2842,.79,.2442,.37,.79,-.2442,.37,.79,-.33,.2842,4.06,-1.0375,.97,4.11,-1.0375,1.23,3.7,-1.0375,1.23,3.54,-1.0375,.97,3.54,-.8825,.97,3.7,-.8825,1.23,4.11,-.8825,1.23,4.06,-.8825,.97,4.06,.8825,.97,4.11,.8825,1.23,3.7,.8825,1.23,3.54,.8825,.97,3.54,1.0375,.97,3.7,1.0375,1.23,4.11,1.0375,1.23,4.06,1.0375,.97],[0,1,2,2,3,4,4,5,6,6,7,0,0,2,4,4,6,0,8,9,10,10,11,12,12,13,14,14,15,8,8,10,12,12,14,8,0,7,10,0,10,9,7,6,11,7,11,10,6,5,12,6,12,11,5,4,13,5,13,12,4,3,14,4,14,13,3,2,15,3,15,14,2,1,8,2,8,15,1,0,9,1,9,8,16,17,18,16,18,19,20,21,22,20,22,23,19,18,21,19,21,20,18,17,22,18,22,21,17,16,23,17,23,22,16,19,20,16,20,23,24,25,26,24,26,27,28,29,30,28,30,31,27,26,29,27,29,28,26,25,30,26,30,29,25,24,31,25,31,30,24,27,28,24,28,31]],shell:[[.16,-.3256,-.18,.16,-.44,-.0656,.16,-.44,.2056,.16,-.3256,.32,.16,.3256,.32,.16,.44,.2056,.16,.44,-.0656,.16,.3256,-.18,3.67,-.11,.2886,3.67,-.0814,.26,3.67,.0814,.26,3.67,.11,.2886,3.67,.11,.3714,3.67,.0814,.4,3.67,-.0814,.4,3.67,-.11,.3714,.49,.25974,-.1,.49,-.25974,-.1,.49,.351,-.00874,.49,.351,.26874,.49,.25974,.36,.49,-.25974,.36,.49,-.351,.26874,.49,-.351,-.00874,3.37,.1258,.216,3.37,-.1258,.216,3.37,.17,.2602,3.37,.17,.4078,3.37,.1258,.452,3.37,-.1258,.452,3.37,-.17,.4078,3.37,-.17,.2602,3.01,-1.0325,.12,3.61,-1.0325,-.31,3.94,-1.0325,-.31,3.86,-1.0325,.16,4.09,-1.0325,1.23,3.7,-1.0325,1.23,3.61,-.8875,-.31,3.01,-.8875,.12,3.7,-.8875,1.23,4.09,-.8875,1.23,3.86,-.8875,.16,3.94,-.8875,-.31,3.01,.8875,.12,3.61,.8875,-.31,3.94,.8875,-.31,3.86,.8875,.16,4.09,.8875,1.23,3.7,.8875,1.23,3.61,1.0325,-.31,3.01,1.0325,.12,3.7,1.0325,1.23,4.09,1.0325,1.23,3.86,1.0325,.16,3.94,1.0325,-.31],[0,1,2,2,3,4,4,5,6,6,7,0,0,2,4,4,6,0,8,9,10,10,11,12,12,13,14,14,15,8,8,10,12,12,14,8,0,7,16,0,16,17,7,6,18,7,18,16,6,5,19,6,19,18,5,4,20,5,20,19,4,3,21,4,21,20,3,2,22,3,22,21,2,1,23,2,23,22,1,0,17,1,17,23,17,16,24,17,24,25,16,18,26,16,26,24,18,19,27,18,27,26,19,20,28,19,28,27,20,21,29,20,29,28,21,22,30,21,30,29,22,23,31,22,31,30,23,17,25,23,25,31,25,24,10,25,10,9,24,26,11,24,11,10,26,27,12,26,12,11,27,28,13,27,13,12,28,29,14,28,14,13,29,30,15,29,15,14,30,31,8,30,8,15,31,25,9,31,9,8,32,33,34,35,36,37,32,34,35,35,37,32,38,39,40,40,41,42,42,43,38,40,42,38,32,37,40,32,40,39,37,36,41,37,41,40,36,35,42,36,42,41,35,34,43,35,43,42,34,33,38,34,38,43,33,32,39,33,39,38,44,45,46,47,48,49,44,46,47,47,49,44,50,51,52,52,53,54,54,55,50,52,54,50,44,49,52,44,52,51,49,48,53,49,53,52,48,47,54,48,54,53,47,46,55,47,55,54,46,45,50,46,50,55,45,44,51,45,51,50]],trim:[[3.135,-1.025,.24,3.135,-1.065,.28,3.135,-1.065,.36,3.135,-1.025,.4,3.135,1.025,.4,3.135,1.065,.36,3.135,1.065,.28,3.135,1.025,.24,3.745,-1.065,.28,3.745,-1.025,.24,3.745,1.025,.24,3.745,1.065,.28,3.745,1.065,.36,3.745,1.025,.4,3.745,-1.025,.4,3.745,-1.065,.36],[0,1,2,2,3,4,4,5,6,6,7,0,0,2,4,4,6,0,8,9,10,10,11,12,12,13,14,14,15,8,8,10,12,12,14,8,0,7,10,0,10,9,7,6,11,7,11,10,6,5,12,6,12,11,5,4,13,5,13,12,4,3,14,4,14,13,3,2,15,3,15,14,2,1,8,2,8,15,1,0,9,1,9,8]]},dart:{dark:[[.81,2.0025,-.18,.88,2.0025,.14,.68,2.0025,.14,.31,2.0025,-.14,.31,2.0775,-.14,.68,2.0775,.14,.88,2.0775,.14,.81,2.0775,-.18],[0,1,2,0,2,3,4,5,6,4,6,7,3,2,5,3,5,4,2,1,6,2,6,5,1,0,7,1,7,6,0,3,4,0,4,7]],paint:[[.212,1.83,-.1449,.25912,1.83,-.203,.708,1.83,-.203,.708,1.83,-.07518,.28144,1.83,-.037,.4018,2.04,-.176,.36,2.04,-.127,.4216,2.04,-.036,.8,2.04,-.0682,.8,2.04,-.176],[0,1,2,2,3,4,2,4,0,5,6,7,7,8,9,7,9,5,0,4,7,0,7,6,4,3,8,4,8,7,3,2,9,3,9,8,2,1,5,2,5,9,1,0,6,1,6,5]],shell:[[-.53,.69,-.042,-.4293,.69,-.14,.53,.69,-.14,.53,.69,.0756,-.3816,.69,.14,.25912,1.83,-.203,.212,1.83,-.1449,.28144,1.83,-.037,.708,1.83,-.07518,.708,1.83,-.203],[0,1,2,2,3,4,2,4,0,5,6,7,7,8,9,7,9,5,0,4,7,0,7,6,4,3,8,4,8,7,3,2,9,3,9,8,2,1,5,2,5,9,1,0,6,1,6,5]]},anvil:{dark:[[-.45,2.2838,-.23,-.45,2.25,-.1962,-.45,2.25,-.0838,-.45,2.2838,-.05,-.45,2.4762,-.05,-.45,2.51,-.0838,-.45,2.51,-.1962,-.45,2.4762,-.23,.91,2.26,-.1688,.91,2.2912,-.2,.91,2.4688,-.2,.91,2.5,-.1688,.91,2.5,-.0312,.91,2.4688,0,.91,2.2912,0,.91,2.26,-.0312,-.33,2.5132,-.26,-.33,2.2468,-.26,-.33,2.56,-.2132,-.33,2.56,.0532,-.33,2.5132,.1,-.33,2.2468,.1,-.33,2.2,.0532,-.33,2.2,-.2132,.65,2.5132,-.24,.65,2.2468,-.24,.65,2.56,-.1932,.65,2.56,.0732,.65,2.5132,.12,.65,2.2468,.12,.65,2.2,.0732,.65,2.2,-.1932],[0,1,2,2,3,4,4,5,6,6,7,0,0,2,4,4,6,0,8,9,10,10,11,12,12,13,14,14,15,8,8,10,12,12,14,8,0,7,16,0,16,17,7,6,18,7,18,16,6,5,19,6,19,18,5,4,20,5,20,19,4,3,21,4,21,20,3,2,22,3,22,21,2,1,23,2,23,22,1,0,17,1,17,23,17,16,24,17,24,25,16,18,26,16,26,24,18,19,27,18,27,26,19,20,28,19,28,27,20,21,29,20,29,28,21,22,30,21,30,29,22,23,31,22,31,30,23,17,25,23,25,31,25,24,10,25,10,9,24,26,11,24,11,10,26,27,12,26,12,11,27,28,13,27,13,12,28,29,14,28,14,13,29,30,15,29,15,14,30,31,8,30,8,15,31,25,9,31,9,8]],ice:[[-.467,2.308,-.153,-.467,2.295,-.14,-.467,2.295,-.114,-.467,2.308,-.101,-.467,2.452,-.101,-.467,2.465,-.114,-.467,2.465,-.14,-.467,2.452,-.153,-.447,2.295,-.14,-.447,2.308,-.153,-.447,2.452,-.153,-.447,2.465,-.14,-.447,2.465,-.114,-.447,2.452,-.101,-.447,2.308,-.101,-.447,2.295,-.114],[0,1,2,2,3,4,4,5,6,6,7,0,0,2,4,4,6,0,8,9,10,10,11,12,12,13,14,14,15,8,8,10,12,12,14,8,0,7,10,0,10,9,7,6,11,7,11,10,6,5,12,6,12,11,5,4,13,5,13,12,4,3,14,4,14,13,3,2,15,3,15,14,2,1,8,2,8,15,1,0,9,1,9,8]],paint:[[-.23,2.17,-.1449,-.1521,2.17,-.203,.59,2.17,-.203,.59,2.17,-.07518,-.1152,2.17,-.037,-.0378,2.38,-.176,-.11,2.38,-.127,-.0036,2.38,-.036,.65,2.38,-.0682,.65,2.38,-.176],[0,1,2,2,3,4,2,4,0,5,6,7,7,8,9,7,9,5,0,4,7,0,7,6,4,3,8,4,8,7,3,2,9,3,9,8,2,1,5,2,5,9,1,0,6,1,6,5]],trim:[[-.53,.69,-.042,-.4293,.69,-.14,.53,.69,-.14,.53,.69,.0756,-.3816,.69,.14,-.1521,2.17,-.203,-.23,2.17,-.1449,-.1152,2.17,-.037,.59,2.17,-.07518,.59,2.17,-.203],[0,1,2,2,3,4,2,4,0,5,6,7,7,8,9,7,9,5,0,4,7,0,7,6,4,3,8,4,8,7,3,2,9,3,9,8,2,1,5,2,5,9,1,0,6,1,6,5]]},surge:{black:[[-.914,1.20631,.18031,-.914,1.26159,.09758,-.914,1.281,0,-.914,1.26159,-.09758,-.914,1.20631,-.18031,-.914,1.12358,-.23559,-.914,1.026,-.255,-.914,.92842,-.23559,-.914,.84569,-.18031,-.914,.79041,-.09758,-.914,.771,0,-.914,.79041,.09758,-.914,.84569,.18031,-.914,.92842,.23559,-.914,1.026,.255,-.914,1.12358,.23559,-.911,1.26159,.09758,-.911,1.20631,.18031,-.911,1.12358,.23559,-.911,1.026,.255,-.911,.92842,.23559,-.911,.84569,.18031,-.911,.79041,.09758,-.911,.771,0,-.911,.79041,-.09758,-.911,.84569,-.18031,-.911,.92842,-.23559,-.911,1.026,-.255,-.911,1.12358,-.23559,-.911,1.20631,-.18031,-.911,1.26159,-.09758,-.911,1.281,0],[0,1,2,2,3,4,4,5,6,6,7,8,8,9,10,10,11,12,12,13,14,14,15,0,0,2,4,4,6,8,8,10,12,12,14,0,0,4,8,8,12,0,16,17,18,18,19,20,20,21,22,22,23,24,24,25,26,26,27,28,28,29,30,30,31,16,16,18,20,20,22,24,24,26,28,28,30,16,16,20,24,24,28,16,0,15,18,0,18,17,15,14,19,15,19,18,14,13,20,14,20,19,13,12,21,13,21,20,12,11,22,12,22,21,11,10,23,11,23,22,10,9,24,10,24,23,9,8,25,9,25,24,8,7,26,8,26,25,7,6,27,7,27,26,6,5,28,6,28,27,5,4,29,5,29,28,4,3,30,4,30,29,3,2,31,3,31,30,2,1,16,2,16,31,1,0,17,1,17,16]],dark:[[-.88,1.25015,.22415,-.88,1.31887,.12131,-.88,1.343,0,-.88,1.31887,-.12131,-.88,1.25015,-.22415,-.88,1.14731,-.29287,-.88,1.026,-.317,-.88,.90469,-.29287,-.88,.80185,-.22415,-.88,.73313,-.12131,-.88,.709,0,-.88,.73313,.12131,-.88,.80185,.22415,-.88,.90469,.29287,-.88,1.026,.317,-.88,1.14731,.29287,.89,1.2773,.10409,.89,1.21833,.19233,.89,1.13009,.2513,.89,1.026,.272,.89,.92191,.2513,.89,.83367,.19233,.89,.7747,.10409,.89,.754,0,.89,.7747,-.10409,.89,.83367,-.19233,.89,.92191,-.2513,.89,1.026,-.272,.89,1.13009,-.2513,.89,1.21833,-.19233,.89,1.2773,-.10409,.89,1.298,0,-.02,1.3527,-.08,-.02,1.35,-.0773,-.02,1.35,.0773,-.02,1.3527,.08,-.02,1.3773,.08,-.02,1.38,.0773,-.02,1.38,-.0773,-.02,1.3773,-.08,.04,1.35,-.0773,.04,1.3527,-.08,.04,1.3773,-.08,.04,1.38,-.0773,.04,1.38,.0773,.04,1.3773,.08,.04,1.3527,.08,.04,1.35,.0773,.085,1.3527,-.08,.085,1.35,-.0773,.085,1.35,.0773,.085,1.3527,.08,.085,1.3773,.08,.085,1.38,.0773,.085,1.38,-.0773,.085,1.3773,-.08,.145,1.35,-.0773,.145,1.3527,-.08,.145,1.3773,-.08,.145,1.38,-.0773,.145,1.38,.0773,.145,1.3773,.08,.145,1.3527,.08,.145,1.35,.0773,.19,1.3527,-.08,.19,1.35,-.0773,.19,1.35,.0773,.19,1.3527,.08,.19,1.3773,.08,.19,1.38,.0773,.19,1.38,-.0773,.19,1.3773,-.08,.25,1.35,-.0773,.25,1.3527,-.08,.25,1.3773,-.08,.25,1.38,-.0773,.25,1.38,.0773,.25,1.3773,.08,.25,1.3527,.08,.25,1.35,.0773,.295,1.3527,-.08,.295,1.35,-.0773,.295,1.35,.0773,.295,1.3527,.08,.295,1.3773,.08,.295,1.38,.0773,.295,1.38,-.0773,.295,1.3773,-.08,.355,1.35,-.0773,.355,1.3527,-.08,.355,1.3773,-.08,.355,1.38,-.0773,.355,1.38,.0773,.355,1.3773,.08,.355,1.3527,.08,.355,1.35,.0773],[0,1,2,2,3,4,4,5,6,6,7,8,8,9,10,10,11,12,12,13,14,14,15,0,0,2,4,4,6,8,8,10,12,12,14,0,0,4,8,8,12,0,16,17,18,18,19,20,20,21,22,22,23,24,24,25,26,26,27,28,28,29,30,30,31,16,16,18,20,20,22,24,24,26,28,28,30,16,16,20,24,24,28,16,0,15,18,0,18,17,15,14,19,15,19,18,14,13,20,14,20,19,13,12,21,13,21,20,12,11,22,12,22,21,11,10,23,11,23,22,10,9,24,10,24,23,9,8,25,9,25,24,8,7,26,8,26,25,7,6,27,7,27,26,6,5,28,6,28,27,5,4,29,5,29,28,4,3,30,4,30,29,3,2,31,3,31,30,2,1,16,2,16,31,1,0,17,1,17,16,32,33,34,34,35,36,36,37,38,38,39,32,32,34,36,36,38,32,40,41,42,42,43,44,44,45,46,46,47,40,40,42,44,44,46,40,32,39,42,32,42,41,39,38,43,39,43,42,38,37,44,38,44,43,37,36,45,37,45,44,36,35,46,36,46,45,35,34,47,35,47,46,34,33,40,34,40,47,33,32,41,33,41,40,48,49,50,50,51,52,52,53,54,54,55,48,48,50,52,52,54,48,56,57,58,58,59,60,60,61,62,62,63,56,56,58,60,60,62,56,48,55,58,48,58,57,55,54,59,55,59,58,54,53,60,54,60,59,53,52,61,53,61,60,52,51,62,52,62,61,51,50,63,51,63,62,50,49,56,50,56,63,49,48,57,49,57,56,64,65,66,66,67,68,68,69,70,70,71,64,64,66,68,68,70,64,72,73,74,74,75,76,76,77,78,78,79,72,72,74,76,76,78,72,64,71,74,64,74,73,71,70,75,71,75,74,70,69,76,70,76,75,69,68,77,69,77,76,68,67,78,68,78,77,67,66,79,67,79,78,66,65,72,66,72,79,65,64,73,65,73,72,80,81,82,82,83,84,84,85,86,86,87,80,80,82,84,84,86,80,88,89,90,90,91,92,92,93,94,94,95,88,88,90,92,92,94,88,80,87,90,80,90,89,87,86,91,87,91,90,86,85,92,86,92,91,85,84,93,85,93,92,84,83,94,84,94,93,83,82,95,83,95,94,82,81,88,82,88,95,81,80,89,81,89,88]],joint:[[-.675,.6192,-.259,-.675,.585,-.2248,-.675,.585,.1568,-.675,.6192,.191,-.675,.9308,.191,-.675,.965,.1568,-.675,.965,-.2248,-.675,.9308,-.259,.715,.585,-.2248,.715,.6192,-.259,.715,.9308,-.259,.715,.965,-.2248,.715,.965,.1568,.715,.9308,.191,.715,.6192,.191,.715,.585,.1568],[0,1,2,2,3,4,4,5,6,6,7,0,0,2,4,4,6,0,8,9,10,10,11,12,12,13,14,14,15,8,8,10,12,12,14,8,0,7,10,0,10,9,7,6,11,7,11,10,6,5,12,6,12,11,5,4,13,5,13,12,4,3,14,4,14,13,3,2,15,3,15,14,2,1,8,2,8,15,1,0,9,1,9,8]],paint:[[-.91,1.27066,.24466,-.91,1.15841,.31966,-.803,1.15841,.31966,-.803,1.27066,.24466,-.91,1.026,.346,-.803,1.026,.346,-.91,.89359,.31966,-.803,.89359,.31966,-.91,.78134,.24466,-.803,.78134,.24466,-.91,.70634,.13241,-.803,.70634,.13241,-.91,.68,0,-.803,.68,0,-.91,.70634,-.13241,-.803,.70634,-.13241,-.91,.78134,-.24466,-.803,.78134,-.24466,-.91,.89359,-.31966,-.803,.89359,-.31966,-.91,1.026,-.346,-.803,1.026,-.346,-.91,1.15841,-.31966,-.803,1.15841,-.31966,-.91,1.27066,-.24466,-.803,1.27066,-.24466,-.91,1.34566,-.13241,-.803,1.34566,-.13241,-.91,1.372,0,-.803,1.372,0,-.91,1.34566,.13241,-.803,1.34566,.13241,-.803,1.1232,.23467,-.803,1.20561,.17961,-.803,1.026,.254,-.803,.9288,.23467,-.803,.84639,.17961,-.803,.79133,.0972,-.803,.772,0,-.803,.79133,-.0972,-.803,.84639,-.17961,-.803,.9288,-.23467,-.803,1.026,-.254,-.803,1.1232,-.23467,-.803,1.20561,-.17961,-.803,1.26067,-.0972,-.803,1.28,0,-.803,1.26067,.0972,-.91,1.1232,.23467,-.91,1.20561,.17961,-.91,1.026,.254,-.91,.9288,.23467,-.91,.84639,.17961,-.91,.79133,.0972,-.91,.772,0,-.91,.79133,-.0972,-.91,.84639,-.17961,-.91,.9288,-.23467,-.91,1.026,-.254,-.91,1.1232,-.23467,-.91,1.20561,-.17961,-.91,1.26067,-.0972,-.91,1.28,0,-.91,1.26067,.0972],[0,1,2,0,2,3,1,4,5,1,5,2,4,6,7,4,7,5,6,8,9,6,9,7,8,10,11,8,11,9,10,12,13,10,13,11,12,14,15,12,15,13,14,16,17,14,17,15,16,18,19,16,19,17,18,20,21,18,21,19,20,22,23,20,23,21,22,24,25,22,25,23,24,26,27,24,27,25,26,28,29,26,29,27,28,30,31,28,31,29,30,0,3,30,3,31,3,2,32,3,32,33,2,5,34,2,34,32,5,7,35,5,35,34,7,9,36,7,36,35,9,11,37,9,37,36,11,13,38,11,38,37,13,15,39,13,39,38,15,17,40,15,40,39,17,19,41,17,41,40,19,21,42,19,42,41,21,23,43,21,43,42,23,25,44,23,44,43,25,27,45,25,45,44,27,29,46,27,46,45,29,31,47,29,47,46,31,3,33,31,33,47,33,32,48,33,48,49,32,34,50,32,50,48,34,35,51,34,51,50,35,36,52,35,52,51,36,37,53,36,53,52,37,38,54,37,54,53,38,39,55,38,55,54,39,40,56,39,56,55,40,41,57,40,57,56,41,42,58,41,58,57,42,43,59,42,59,58,43,44,60,43,60,59,44,45,61,44,61,60,45,46,62,45,62,61,46,47,63,46,63,62,47,33,49,47,49,63,49,48,1,49,1,0,48,50,4,48,4,1,50,51,6,50,6,4,51,52,8,51,8,6,52,53,10,52,10,8,53,54,12,53,12,10,54,55,14,54,14,12,55,56,16,55,16,14,56,57,18,56,18,16,57,58,20,57,20,18,58,59,22,58,22,20,59,60,24,59,24,22,60,61,26,60,26,24,61,62,28,61,28,26,62,63,30,62,30,28,63,49,0,63,0,30]],shell:[[-.845,1.25652,.23052,-.845,1.32718,.12475,-.845,1.352,0,-.845,1.32718,-.12475,-.845,1.25652,-.23052,-.845,1.15075,-.30118,-.845,1.026,-.326,-.845,.90125,-.30118,-.845,.79548,-.23052,-.845,.72482,-.12475,-.845,.7,0,-.845,.72482,.12475,-.845,.79548,.23052,-.845,.90125,.30118,-.845,1.026,.326,-.845,1.15075,.30118,.46,1.3586,.13777,.46,1.28056,.25456,.46,1.16377,.3326,.46,1.026,.36,.46,.88823,.3326,.46,.77144,.25456,.46,.6934,.13777,.46,.666,0,.46,.6934,-.13777,.46,.77144,-.25456,.46,.88823,-.3326,.46,1.026,-.36,.46,1.16377,-.3326,.46,1.28056,-.25456,.46,1.3586,-.13777,.46,1.386,0],[0,1,2,2,3,4,4,5,6,6,7,8,8,9,10,10,11,12,12,13,14,14,15,0,0,2,4,4,6,8,8,10,12,12,14,0,0,4,8,8,12,0,16,17,18,18,19,20,20,21,22,22,23,24,24,25,26,26,27,28,28,29,30,30,31,16,16,18,20,20,22,24,24,26,28,28,30,16,16,20,24,24,28,16,0,15,18,0,18,17,15,14,19,15,19,18,14,13,20,14,20,19,13,12,21,13,21,20,12,11,22,12,22,21,11,10,23,11,23,22,10,9,24,10,24,23,9,8,25,9,25,24,8,7,26,8,26,25,7,6,27,7,27,26,6,5,28,6,28,27,5,4,29,5,29,28,4,3,30,4,30,29,3,2,31,3,31,30,2,1,16,2,16,31,1,0,17,1,17,16]],trim:[[-.982,1.06277,.03677,-.982,1.07623,.01346,-.982,1.07623,-.01346,-.982,1.06277,-.03677,-.982,1.03946,-.05023,-.982,1.01254,-.05023,-.982,.98923,-.03677,-.982,.97577,-.01346,-.982,.97577,.01346,-.982,.98923,.03677,-.982,1.01254,.05023,-.982,1.03946,.05023,-.915,1.14964,.03313,-.915,1.11651,.09051,-.915,1.05913,.12364,-.915,.99287,.12364,-.915,.93549,.09051,-.915,.90236,.03313,-.915,.90236,-.03313,-.915,.93549,-.09051,-.915,.99287,-.12364,-.915,1.05913,-.12364,-.915,1.11651,-.09051,-.915,1.14964,-.03313,.46,1.28056,.25456,.46,1.3586,.13777,.46,1.386,0,.46,1.3586,-.13777,.46,1.28056,-.25456,.46,1.16377,-.3326,.46,1.026,-.36,.46,.88823,-.3326,.46,.77144,-.25456,.46,.6934,-.13777,.46,.666,0,.46,.6934,.13777,.46,.77144,.25456,.46,.88823,.3326,.46,1.026,.36,.46,1.16377,.3326,.78,1.29762,.11251,.78,1.23389,.20789,.78,1.13851,.27162,.78,1.026,.294,.78,.91349,.27162,.78,.81811,.20789,.78,.75438,.11251,.78,.732,0,.78,.75438,-.11251,.78,.81811,-.20789,.78,.91349,-.27162,.78,1.026,-.294,.78,1.13851,-.27162,.78,1.23389,-.20789,.78,1.29762,-.11251,.78,1.32,0],[0,1,2,2,3,4,4,5,6,6,7,8,8,9,10,10,11,0,0,2,4,4,6,8,8,10,0,4,8,0,12,13,14,14,15,16,16,17,18,18,19,20,20,21,22,22,23,12,12,14,16,16,18,20,20,22,12,16,20,12,0,11,14,0,14,13,11,10,15,11,15,14,10,9,16,10,16,15,9,8,17,9,17,16,8,7,18,8,18,17,7,6,19,7,19,18,6,5,20,6,20,19,5,4,21,5,21,20,4,3,22,4,22,21,3,2,23,3,23,22,2,1,12,2,12,23,1,0,13,1,13,12,24,25,26,26,27,28,28,29,30,30,31,32,32,33,34,34,35,36,36,37,38,38,39,24,24,26,28,28,30,32,32,34,36,36,38,24,24,28,32,32,36,24,40,41,42,42,43,44,44,45,46,46,47,48,48,49,50,50,51,52,52,53,54,54,55,40,40,42,44,44,46,48,48,50,52,52,54,40,40,44,48,48,52,40,24,39,42,24,42,41,39,38,43,39,43,42,38,37,44,38,44,43,37,36,45,37,45,44,36,35,46,36,46,45,35,34,47,35,47,46,34,33,48,34,48,47,33,32,49,33,49,48,32,31,50,32,50,49,31,30,51,31,51,50,30,29,52,30,52,51,29,28,53,29,53,52,28,27,54,28,54,53,27,26,55,27,55,54,26,25,40,26,40,55,25,24,41,25,41,40]]},hammer:{dark:[[-1.032,.8135,-.16,-1.032,.8035,-.15,-1.032,.8035,-.13,-1.032,.8135,-.12,-1.032,1.2385,-.12,-1.032,1.2485,-.13,-1.032,1.2485,-.15,-1.032,1.2385,-.16,-1.006,.8035,-.15,-1.006,.8135,-.16,-1.006,1.2385,-.16,-1.006,1.2485,-.15,-1.006,1.2485,-.13,-1.006,1.2385,-.12,-1.006,.8135,-.12,-1.006,.8035,-.13,-1.032,.8135,-.066,-1.032,.8035,-.056,-1.032,.8035,-.036,-1.032,.8135,-.026,-1.032,1.2385,-.026,-1.032,1.2485,-.036,-1.032,1.2485,-.056,-1.032,1.2385,-.066,-1.006,.8035,-.056,-1.006,.8135,-.066,-1.006,1.2385,-.066,-1.006,1.2485,-.056,-1.006,1.2485,-.036,-1.006,1.2385,-.026,-1.006,.8135,-.026,-1.006,.8035,-.036,-1.032,.8135,.028,-1.032,.8035,.038,-1.032,.8035,.058,-1.032,.8135,.068,-1.032,1.2385,.068,-1.032,1.2485,.058,-1.032,1.2485,.038,-1.032,1.2385,.028,-1.006,.8035,.038,-1.006,.8135,.028,-1.006,1.2385,.028,-1.006,1.2485,.038,-1.006,1.2485,.058,-1.006,1.2385,.068,-1.006,.8135,.068,-1.006,.8035,.058,-1.032,.8135,.122,-1.032,.8035,.132,-1.032,.8035,.152,-1.032,.8135,.162,-1.032,1.2385,.162,-1.032,1.2485,.152,-1.032,1.2485,.132,-1.032,1.2385,.122,-1.006,.8035,.132,-1.006,.8135,.122,-1.006,1.2385,.122,-1.006,1.2485,.132,-1.006,1.2485,.152,-1.006,1.2385,.162,-1.006,.8135,.162,-1.006,.8035,.152,-.575,1.39204,-.1725,-.575,1.387,-.16746,-.575,1.387,.16746,-.575,1.39204,.1725,-.575,1.43796,.1725,-.575,1.443,.16746,-.575,1.443,-.16746,-.575,1.43796,-.1725,-.265,1.387,-.16746,-.265,1.39204,-.1725,-.265,1.43796,-.1725,-.265,1.443,-.16746,-.265,1.443,.16746,-.265,1.43796,.1725,-.265,1.39204,.1725,-.265,1.387,.16746,-.215,1.39204,-.1725,-.215,1.387,-.16746,-.215,1.387,.16746,-.215,1.39204,.1725,-.215,1.43796,.1725,-.215,1.443,.16746,-.215,1.443,-.16746,-.215,1.43796,-.1725,.095,1.387,-.16746,.095,1.39204,-.1725,.095,1.43796,-.1725,.095,1.443,-.16746,.095,1.443,.16746,.095,1.43796,.1725,.095,1.39204,.1725,.095,1.387,.16746,.145,1.39204,-.1725,.145,1.387,-.16746,.145,1.387,.16746,.145,1.39204,.1725,.145,1.43796,.1725,.145,1.443,.16746,.145,1.443,-.16746,.145,1.43796,-.1725,.455,1.387,-.16746,.455,1.39204,-.1725,.455,1.43796,-.1725,.455,1.443,-.16746,.455,1.443,.16746,.455,1.43796,.1725,.455,1.39204,.1725,.455,1.387,.16746],[0,1,2,2,3,4,4,5,6,6,7,0,0,2,4,4,6,0,8,9,10,10,11,12,12,13,14,14,15,8,8,10,12,12,14,8,0,7,10,0,10,9,7,6,11,7,11,10,6,5,12,6,12,11,5,4,13,5,13,12,4,3,14,4,14,13,3,2,15,3,15,14,2,1,8,2,8,15,1,0,9,1,9,8,16,17,18,18,19,20,20,21,22,22,23,16,16,18,20,20,22,16,24,25,26,26,27,28,28,29,30,30,31,24,24,26,28,28,30,24,16,23,26,16,26,25,23,22,27,23,27,26,22,21,28,22,28,27,21,20,29,21,29,28,20,19,30,20,30,29,19,18,31,19,31,30,18,17,24,18,24,31,17,16,25,17,25,24,32,33,34,34,35,36,36,37,38,38,39,32,32,34,36,36,38,32,40,41,42,42,43,44,44,45,46,46,47,40,40,42,44,44,46,40,32,39,42,32,42,41,39,38,43,39,43,42,38,37,44,38,44,43,37,36,45,37,45,44,36,35,46,36,46,45,35,34,47,35,47,46,34,33,40,34,40,47,33,32,41,33,41,40,48,49,50,50,51,52,52,53,54,54,55,48,48,50,52,52,54,48,56,57,58,58,59,60,60,61,62,62,63,56,56,58,60,60,62,56,48,55,58,48,58,57,55,54,59,55,59,58,54,53,60,54,60,59,53,52,61,53,61,60,52,51,62,52,62,61,51,50,63,51,63,62,50,49,56,50,56,63,49,48,57,49,57,56,64,65,66,66,67,68,68,69,70,70,71,64,64,66,68,68,70,64,72,73,74,74,75,76,76,77,78,78,79,72,72,74,76,76,78,72,64,71,74,64,74,73,71,70,75,71,75,74,70,69,76,70,76,75,69,68,77,69,77,76,68,67,78,68,78,77,67,66,79,67,79,78,66,65,72,66,72,79,65,64,73,65,73,72,80,81,82,82,83,84,84,85,86,86,87,80,80,82,84,84,86,80,88,89,90,90,91,92,92,93,94,94,95,88,88,90,92,92,94,88,80,87,90,80,90,89,87,86,91,87,91,90,86,85,92,86,92,91,85,84,93,85,93,92,84,83,94,84,94,93,83,82,95,83,95,94,82,81,88,82,88,95,81,80,89,81,89,88,96,97,98,98,99,100,100,101,102,102,103,96,96,98,100,100,102,96,104,105,106,106,107,108,108,109,110,110,111,104,104,106,108,108,110,104,96,103,106,96,106,105,103,102,107,103,107,106,102,101,108,102,108,107,101,100,109,101,109,108,100,99,110,100,110,109,99,98,111,99,111,110,98,97,104,98,104,111,97,96,105,97,105,104]],joint:[[-.675,.6192,-.259,-.675,.585,-.2248,-.675,.585,.1568,-.675,.6192,.191,-.675,.9308,.191,-.675,.965,.1568,-.675,.965,-.2248,-.675,.9308,-.259,.715,.585,-.2248,.715,.6192,-.259,.715,.9308,-.259,.715,.965,-.2248,.715,.965,.1568,.715,.9308,.191,.715,.6192,.191,.715,.585,.1568,-1.01,.8333,-.1975,-1.01,.791,-.1552,-1.01,.791,.1552,-1.01,.8333,.1975,-1.01,1.2187,.1975,-1.01,1.261,.1552,-1.01,1.261,-.1552,-1.01,1.2187,-.1975,-.95,.791,-.1552,-.95,.8333,-.1975,-.95,1.2187,-.1975,-.95,1.261,-.1552,-.95,1.261,.1552,-.95,1.2187,.1975,-.95,.8333,.1975,-.95,.791,.1552],[0,1,2,2,3,4,4,5,6,6,7,0,0,2,4,4,6,0,8,9,10,10,11,12,12,13,14,14,15,8,8,10,12,12,14,8,0,7,10,0,10,9,7,6,11,7,11,10,6,5,12,6,12,11,5,4,13,5,13,12,4,3,14,4,14,13,3,2,15,3,15,14,2,1,8,2,8,15,1,0,9,1,9,8,16,17,18,18,19,20,20,21,22,22,23,16,16,18,20,20,22,16,24,25,26,26,27,28,28,29,30,30,31,24,24,26,28,28,30,24,16,23,26,16,26,25,23,22,27,23,27,26,22,21,28,22,28,27,21,20,29,21,29,28,20,19,30,20,30,29,19,18,31,19,31,30,18,17,24,18,24,31,17,16,25,17,25,24]],paint:[[.4675,.698,-.33,.4675,.626,-.258,.4675,.626,.258,.4675,.698,.33,.4675,1.354,.33,.4675,1.426,.258,.4675,1.426,-.258,.4675,1.354,-.33,.6125,.626,-.258,.6125,.698,-.33,.6125,1.354,-.33,.6125,1.426,-.258,.6125,1.426,.258,.6125,1.354,.33,.6125,.698,.33,.6125,.626,.258],[0,1,2,2,3,4,4,5,6,6,7,0,0,2,4,4,6,0,8,9,10,10,11,12,12,13,14,14,15,8,8,10,12,12,14,8,0,7,10,0,10,9,7,6,11,7,11,10,6,5,12,6,12,11,5,4,13,5,13,12,4,3,14,4,14,13,3,2,15,3,15,14,2,1,8,2,8,15,1,0,9,1,9,8]],trim:[[-.98,.8225,-.21,-.98,.751,-.1385,-.98,.751,.1485,-.98,.8225,.22,-.98,1.2295,.22,-.98,1.301,.1485,-.98,1.301,-.1385,-.98,1.2295,-.21,.89,.728,-.17252,.89,.80548,-.25,.89,1.24652,-.25,.89,1.324,-.17252,.89,1.324,.18252,.89,1.24652,.26,.89,.80548,.26,.89,.728,.18252,-.83,1.3146,-.325,-.83,.7374,-.325,-.83,1.416,-.2236,-.83,1.416,.2286,-.83,1.3146,.33,-.83,.7374,.33,-.83,.636,.2286,-.83,.636,-.2236,.6,1.3146,-.325,.6,.7374,-.325,.6,1.416,-.2236,.6,1.416,.2286,.6,1.3146,.33,.6,.7374,.33,.6,.636,.2286,.6,.636,-.2236],[0,1,2,2,3,4,4,5,6,6,7,0,0,2,4,4,6,0,8,9,10,10,11,12,12,13,14,14,15,8,8,10,12,12,14,8,0,7,16,0,16,17,7,6,18,7,18,16,6,5,19,6,19,18,5,4,20,5,20,19,4,3,21,4,21,20,3,2,22,3,22,21,2,1,23,2,23,22,1,0,17,1,17,23,17,16,24,17,24,25,16,18,26,16,26,24,18,19,27,18,27,26,19,20,28,19,28,27,20,21,29,20,29,28,21,22,30,21,30,29,22,23,31,22,31,30,23,17,25,23,25,31,25,24,10,25,10,9,24,26,11,24,11,10,26,27,12,26,12,11,27,28,13,27,13,12,28,29,14,28,14,13,29,30,15,29,15,14,30,31,8,30,8,15,31,25,9,31,9,8]]},flare:{hot:[[.375,1.16035,.13435,.375,1.20154,.07271,.375,1.216,0,.375,1.20154,-.07271,.375,1.16035,-.13435,.375,1.09871,-.17554,.375,1.026,-.19,.375,.95329,-.17554,.375,.89165,-.13435,.375,.85046,-.07271,.375,.836,0,.375,.85046,.07271,.375,.89165,.13435,.375,.95329,.17554,.375,1.026,.19,.375,1.09871,.17554,.41,1.20154,.07271,.41,1.16035,.13435,.41,1.09871,.17554,.41,1.026,.19,.41,.95329,.17554,.41,.89165,.13435,.41,.85046,.07271,.41,.836,0,.41,.85046,-.07271,.41,.89165,-.13435,.41,.95329,-.17554,.41,1.026,-.19,.41,1.09871,-.17554,.41,1.16035,-.13435,.41,1.20154,-.07271,.41,1.216,0],[0,1,2,2,3,4,4,5,6,6,7,8,8,9,10,10,11,12,12,13,14,14,15,0,0,2,4,4,6,8,8,10,12,12,14,0,0,4,8,8,12,0,16,17,18,18,19,20,20,21,22,22,23,24,24,25,26,26,27,28,28,29,30,30,31,16,16,18,20,20,22,24,24,26,28,28,30,16,16,20,24,24,28,16,0,15,18,0,18,17,15,14,19,15,19,18,14,13,20,14,20,19,13,12,21,13,21,20,12,11,22,12,22,21,11,10,23,11,23,22,10,9,24,10,24,23,9,8,25,9,25,24,8,7,26,8,26,25,7,6,27,7,27,26,6,5,28,6,28,27,5,4,29,5,29,28,4,3,30,4,30,29,3,2,31,3,31,30,2,1,16,2,16,31,1,0,17,1,17,16]],joint:[[-.06,1.15328,.12728,-.06,1.1923,.06888,-.06,1.206,0,-.06,1.1923,-.06888,-.06,1.15328,-.12728,-.06,1.09488,-.1663,-.06,1.026,-.18,-.06,.95712,-.1663,-.06,.89872,-.12728,-.06,.8597,-.06888,-.06,.846,0,-.06,.8597,.06888,-.06,.89872,.12728,-.06,.95712,.1663,-.06,1.026,.18,-.06,1.09488,.1663,.06,1.1923,.06888,.06,1.15328,.12728,.06,1.09488,.1663,.06,1.026,.18,.06,.95712,.1663,.06,.89872,.12728,.06,.8597,.06888,.06,.846,0,.06,.8597,-.06888,.06,.89872,-.12728,.06,.95712,-.1663,.06,1.026,-.18,.06,1.09488,-.1663,.06,1.15328,-.12728,.06,1.1923,-.06888,.06,1.206,0,0,1.22399,.19799,0,1.28469,.10715,0,1.306,0,0,1.28469,-.10715,0,1.22399,-.19799,0,1.13315,-.25869,0,1.026,-.28,0,.91885,-.25869,0,.82801,-.19799,0,.76731,-.10715,0,.746,0,0,.76731,.10715,0,.82801,.19799,0,.91885,.25869,0,1.026,.28,0,1.13315,.25869,.39,1.22925,.08419,.39,1.18156,.15556,.39,1.11019,.20325,.39,1.026,.22,.39,.94181,.20325,.39,.87044,.15556,.39,.82275,.08419,.39,.806,0,.39,.82275,-.08419,.39,.87044,-.15556,.39,.94181,-.20325,.39,1.026,-.22,.39,1.11019,-.20325,.39,1.18156,-.15556,.39,1.22925,-.08419,.39,1.246,0],[0,1,2,2,3,4,4,5,6,6,7,8,8,9,10,10,11,12,12,13,14,14,15,0,0,2,4,4,6,8,8,10,12,12,14,0,0,4,8,8,12,0,16,17,18,18,19,20,20,21,22,22,23,24,24,25,26,26,27,28,28,29,30,30,31,16,16,18,20,20,22,24,24,26,28,28,30,16,16,20,24,24,28,16,0,15,18,0,18,17,15,14,19,15,19,18,14,13,20,14,20,19,13,12,21,13,21,20,12,11,22,12,22,21,11,10,23,11,23,22,10,9,24,10,24,23,9,8,25,9,25,24,8,7,26,8,26,25,7,6,27,7,27,26,6,5,28,6,28,27,5,4,29,5,29,28,4,3,30,4,30,29,3,2,31,3,31,30,2,1,16,2,16,31,1,0,17,1,17,16,32,33,34,34,35,36,36,37,38,38,39,40,40,41,42,42,43,44,44,45,46,46,47,32,32,34,36,36,38,40,40,42,44,44,46,32,32,36,40,40,44,32,48,49,50,50,51,52,52,53,54,54,55,56,56,57,58,58,59,60,60,61,62,62,63,48,48,50,52,52,54,56,56,58,60,60,62,48,48,52,56,56,60,48,32,47,50,32,50,49,47,46,51,47,51,50,46,45,52,46,52,51,45,44,53,45,53,52,44,43,54,44,54,53,43,42,55,43,55,54,42,41,56,42,56,55,41,40,57,41,57,56,40,39,58,40,58,57,39,38,59,39,59,58,38,37,60,38,60,59,37,36,61,37,61,60,36,35,62,36,62,61,35,34,63,35,63,62,34,33,48,34,48,63,33,32,49,33,49,48]],trim:[[.18,1.20985,.18385,.18,1.1255,.24021,.46,1.12205,.23189,.46,1.20348,.17748,.18,1.026,.26,.46,1.026,.251,.18,.9265,.24021,.46,.92995,.23189,.18,.84215,.18385,.46,.84852,.17748,.18,.78579,.0995,.46,.79411,.09605,.18,.766,0,.46,.775,0,.18,.78579,-.0995,.46,.79411,-.09605,.18,.84215,-.18385,.46,.84852,-.17748,.18,.9265,-.24021,.46,.92995,-.23189,.18,1.026,-.26,.46,1.026,-.251,.18,1.1255,-.24021,.46,1.12205,-.23189,.18,1.20985,-.18385,.46,1.20348,-.17748,.18,1.26621,-.0995,.46,1.25789,-.09605,.18,1.286,0,.46,1.277,0,.18,1.26621,.0995,.46,1.25789,.09605,.46,1.10062,.18016,.46,1.16389,.13789,.46,1.026,.195,.46,.95138,.18016,.46,.88811,.13789,.46,.84584,.07462,.46,.831,0,.46,.84584,-.07462,.46,.88811,-.13789,.46,.95138,-.18016,.46,1.026,-.195,.46,1.10062,-.18016,.46,1.16389,-.13789,.46,1.20616,-.07462,.46,1.221,0,.46,1.20616,.07462,.18,1.10062,.18016,.18,1.16389,.13789,.18,1.026,.195,.18,.95138,.18016,.18,.88811,.13789,.18,.84584,.07462,.18,.831,0,.18,.84584,-.07462,.18,.88811,-.13789,.18,.95138,-.18016,.18,1.026,-.195,.18,1.10062,-.18016,.18,1.16389,-.13789,.18,1.20616,-.07462,.18,1.221,0,.18,1.20616,.07462],[0,1,2,0,2,3,1,4,5,1,5,2,4,6,7,4,7,5,6,8,9,6,9,7,8,10,11,8,11,9,10,12,13,10,13,11,12,14,15,12,15,13,14,16,17,14,17,15,16,18,19,16,19,17,18,20,21,18,21,19,20,22,23,20,23,21,22,24,25,22,25,23,24,26,27,24,27,25,26,28,29,26,29,27,28,30,31,28,31,29,30,0,3,30,3,31,3,2,32,3,32,33,2,5,34,2,34,32,5,7,35,5,35,34,7,9,36,7,36,35,9,11,37,9,37,36,11,13,38,11,38,37,13,15,39,13,39,38,15,17,40,15,40,39,17,19,41,17,41,40,19,21,42,19,42,41,21,23,43,21,43,42,23,25,44,23,44,43,25,27,45,25,45,44,27,29,46,27,46,45,29,31,47,29,47,46,31,3,33,31,33,47,33,32,48,33,48,49,32,34,50,32,50,48,34,35,51,34,51,50,35,36,52,35,52,51,36,37,53,36,53,52,37,38,54,37,54,53,38,39,55,38,55,54,39,40,56,39,56,55,40,41,57,40,57,56,41,42,58,41,58,57,42,43,59,42,59,58,43,44,60,43,60,59,44,45,61,44,61,60,45,46,62,45,62,61,46,47,63,46,63,62,47,33,49,47,49,63,49,48,1,49,1,0,48,50,4,48,4,1,50,51,6,50,6,4,51,52,8,51,8,6,52,53,10,52,10,8,53,54,12,53,12,10,54,55,14,54,14,12,55,56,16,55,16,14,56,57,18,56,18,16,57,58,20,57,20,18,58,59,22,58,22,20,59,60,24,59,24,22,60,61,26,60,26,24,61,62,28,61,28,26,62,63,30,62,30,28,63,49,0,63,0,30]]},vector:{black:[[.664,.821,-.135,.664,.776,-.09,.664,.776,.09,.664,.821,.135,.664,1.231,.135,.664,1.276,.09,.664,1.276,-.09,.664,1.231,-.135,.704,.776,-.09,.704,.821,-.135,.704,1.231,-.135,.704,1.276,-.09,.704,1.276,.09,.704,1.231,.135,.704,.821,.135,.704,.776,.09],[0,1,2,2,3,4,4,5,6,6,7,0,0,2,4,4,6,0,8,9,10,10,11,12,12,13,14,14,15,8,8,10,12,12,14,8,0,7,10,0,10,9,7,6,11,7,11,10,6,5,12,6,12,11,5,4,13,5,13,12,4,3,14,4,14,13,3,2,15,3,15,14,2,1,8,2,8,15,1,0,9,1,9,8]],dark:[[0,.804,-.26,0,.726,-.182,0,.726,.182,0,.804,.26,0,1.248,.26,0,1.326,.182,0,1.326,-.182,0,1.248,-.26,.68,.731,-.1133,.68,.8077,-.19,.68,1.2443,-.19,.68,1.321,-.1133,.68,1.321,.0833,.68,1.2443,.16,.68,.8077,.16,.68,.731,.0833,.22,1.2776,-.25,.22,.7744,-.25,.22,1.366,-.1616,.22,1.366,.1616,.22,1.2776,.25,.22,.7744,.25,.22,.686,.1616,.22,.686,-.1616],[0,1,2,2,3,4,4,5,6,6,7,0,0,2,4,4,6,0,8,9,10,10,11,12,12,13,14,14,15,8,8,10,12,12,14,8,0,7,16,0,16,17,7,6,18,7,18,16,6,5,19,6,19,18,5,4,20,5,20,19,4,3,21,4,21,20,3,2,22,3,22,21,2,1,23,2,23,22,1,0,17,1,17,23,17,16,10,17,10,9,16,18,11,16,11,10,18,19,12,18,12,11,19,20,13,19,13,12,20,21,14,20,14,13,21,22,15,21,15,14,22,23,8,22,8,15,23,17,9,23,9,8]],hot:[[.7025,.81925,-.0835,.7025,.811,-.07525,.7025,.811,-.05875,.7025,.81925,-.0505,.7025,1.23275,-.0505,.7025,1.241,-.05875,.7025,1.241,-.07525,.7025,1.23275,-.0835,.7175,.811,-.07525,.7175,.81925,-.0835,.7175,1.23275,-.0835,.7175,1.241,-.07525,.7175,1.241,-.05875,.7175,1.23275,-.0505,.7175,.81925,-.0505,.7175,.811,-.05875,.7025,.81925,.0505,.7025,.811,.05875,.7025,.811,.07525,.7025,.81925,.0835,.7025,1.23275,.0835,.7025,1.241,.07525,.7025,1.241,.05875,.7025,1.23275,.0505,.7175,.811,.05875,.7175,.81925,.0505,.7175,1.23275,.0505,.7175,1.241,.05875,.7175,1.241,.07525,.7175,1.23275,.0835,.7175,.81925,.0835,.7175,.811,.07525],[0,1,2,2,3,4,4,5,6,6,7,0,0,2,4,4,6,0,8,9,10,10,11,12,12,13,14,14,15,8,8,10,12,12,14,8,0,7,10,0,10,9,7,6,11,7,11,10,6,5,12,6,12,11,5,4,13,5,13,12,4,3,14,4,14,13,3,2,15,3,15,14,2,1,8,2,8,15,1,0,9,1,9,8,16,17,18,18,19,20,20,21,22,22,23,16,16,18,20,20,22,16,24,25,26,26,27,28,28,29,30,30,31,24,24,26,28,28,30,24,16,23,26,16,26,25,23,22,27,23,27,26,22,21,28,22,28,27,21,20,29,21,29,28,20,19,30,20,30,29,19,18,31,19,31,30,18,17,24,18,24,31,17,16,25,17,25,24]],joint:[[-.06,1.15328,.12728,-.06,1.1923,.06888,-.06,1.206,0,-.06,1.1923,-.06888,-.06,1.15328,-.12728,-.06,1.09488,-.1663,-.06,1.026,-.18,-.06,.95712,-.1663,-.06,.89872,-.12728,-.06,.8597,-.06888,-.06,.846,0,-.06,.8597,.06888,-.06,.89872,.12728,-.06,.95712,.1663,-.06,1.026,.18,-.06,1.09488,.1663,.06,1.1923,.06888,.06,1.15328,.12728,.06,1.09488,.1663,.06,1.026,.18,.06,.95712,.1663,.06,.89872,.12728,.06,.8597,.06888,.06,.846,0,.06,.8597,-.06888,.06,.89872,-.12728,.06,.95712,-.1663,.06,1.026,-.18,.06,1.09488,-.1663,.06,1.15328,-.12728,.06,1.1923,-.06888,.06,1.206,0],[0,1,2,2,3,4,4,5,6,6,7,8,8,9,10,10,11,12,12,13,14,14,15,0,0,2,4,4,6,8,8,10,12,12,14,0,0,4,8,8,12,0,16,17,18,18,19,20,20,21,22,22,23,24,24,25,26,26,27,28,28,29,30,30,31,16,16,18,20,20,22,24,24,26,28,28,30,16,16,20,24,24,28,16,0,15,18,0,18,17,15,14,19,15,19,18,14,13,20,14,20,19,13,12,21,13,21,20,12,11,22,12,22,21,11,10,23,11,23,22,10,9,24,10,24,23,9,8,25,9,25,24,8,7,26,8,26,25,7,6,27,7,27,26,6,5,28,6,28,27,5,4,29,5,29,28,4,3,30,4,30,29,3,2,31,3,31,30,2,1,16,2,16,31,1,0,17,1,17,16]]},glide:{dark:[[-.83038,-.54038,.15396,-.74361,-.57663,.14113,-.66645,-.55042,.09249,-.64408,-.4771,.03653,-.68962,-.39962,.00604,-.77639,-.36337,.01887,-.85355,-.38958,.06751,-.87592,-.4629,.12347,-.87493,-.76803,-.1778,-.9547,-.7347,-.166,-.99657,-.66347,-.19404,-.97601,-.59606,-.24549,-.90507,-.57197,-.2902,-.8253,-.6053,-.302,-.78343,-.67653,-.27396,-.80399,-.74394,-.22251,.67339,-.55661,.09931,.75445,-.57551,.14491,.83876,-.5326,.15248,.87694,-.45302,.1176,.84661,-.38339,.06069,.76555,-.36449,.01509,.68124,-.4074,.00752,.64306,-.48698,.0424,.8849,-.767,-.17433,.81037,-.74963,-.21625,.78249,-.68561,-.26857,.81759,-.61245,-.30064,.8951,-.573,-.29367,.96963,-.59037,-.25175,.99751,-.65439,-.19943,.96241,-.72755,-.16736,-1.80072,-.82584,-.31284,-1.82751,-.79817,-.36239,-1.85576,-.81843,-.41464,-1.86892,-.87476,-.43899,-1.85928,-.93416,-.42116,-1.83249,-.96183,-.37161,-1.80424,-.94157,-.31936,-1.79108,-.88524,-.29501,-1.50751,-.79817,-.53539,-1.48072,-.82584,-.48584,-1.47108,-.88524,-.46801,-1.48424,-.94157,-.49236,-1.51249,-.96183,-.54461,-1.53928,-.93416,-.59416,-1.54892,-.87476,-.61199,-1.53576,-.81843,-.58764,-1.53,-.82202,-.48202,-1.53,-.798,-.54,-1.53,-.82202,-.59798,-1.53,-.88,-.622,-1.53,-.93798,-.59798,-1.53,-.962,-.54,-1.53,-.93798,-.48202,-1.53,-.88,-.458,1.43,-.798,-.54,1.43,-.82202,-.48202,1.43,-.88,-.458,1.43,-.93798,-.48202,1.43,-.962,-.54,1.43,-.93798,-.59798,1.43,-.88,-.622,1.43,-.82202,-.59798,1.3814,-.82566,-.48566,1.40767,-.79815,-.53558,1.43531,-.81859,-.58809,1.44812,-.875,-.61243,1.4386,-.93434,-.59434,1.41233,-.96185,-.54442,1.38469,-.94141,-.49191,1.37188,-.885,-.46757,1.59767,-.79815,-.43558,1.5714,-.82566,-.38566,1.56188,-.885,-.36757,1.57469,-.94141,-.39191,1.60233,-.96185,-.44442,1.6286,-.93434,-.49434,1.63812,-.875,-.51243,1.62531,-.81859,-.48809,-.84661,.38339,.06069,-.76555,.36449,.01509,-.68124,.4074,.00752,-.64306,.48698,.0424,-.67339,.55661,.09931,-.75445,.57551,.14491,-.83876,.5326,.15248,-.87694,.45302,.1176,-.8951,.573,-.29367,-.96963,.59037,-.25175,-.99751,.65439,-.19943,-.96241,.72755,-.16736,-.8849,.767,-.17433,-.81037,.74963,-.21625,-.78249,.68561,-.26857,-.81759,.61245,-.30064,.68962,.39962,.00604,.77639,.36337,.01887,.85355,.38958,.06751,.87592,.4629,.12347,.83038,.54038,.15396,.74361,.57663,.14113,.66645,.55042,.09249,.64408,.4771,.03653,.90507,.57197,-.2902,.8253,.6053,-.302,.78343,.67653,-.27396,.80399,.74394,-.22251,.87493,.76803,-.1778,.9547,.7347,-.166,.99657,.66347,-.19404,.97601,.59606,-.24549,-1.80072,.93416,-.31284,-1.82751,.96183,-.36239,-1.85576,.94157,-.41464,-1.86892,.88524,-.43899,-1.85928,.82584,-.42116,-1.83249,.79817,-.37161,-1.80424,.81843,-.31936,-1.79108,.87476,-.29501,-1.50751,.96183,-.53539,-1.48072,.93416,-.48584,-1.47108,.87476,-.46801,-1.48424,.81843,-.49236,-1.51249,.79817,-.54461,-1.53928,.82584,-.59416,-1.54892,.88524,-.61199,-1.53576,.94157,-.58764,-1.53,.93798,-.48202,-1.53,.962,-.54,-1.53,.93798,-.59798,-1.53,.88,-.622,-1.53,.82202,-.59798,-1.53,.798,-.54,-1.53,.82202,-.48202,-1.53,.88,-.458,1.43,.962,-.54,1.43,.93798,-.48202,1.43,.88,-.458,1.43,.82202,-.48202,1.43,.798,-.54,1.43,.82202,-.59798,1.43,.88,-.622,1.43,.93798,-.59798,1.3814,.93434,-.48566,1.40767,.96185,-.53558,1.43531,.94141,-.58809,1.44812,.885,-.61243,1.4386,.82566,-.59434,1.41233,.79815,-.54442,1.38469,.81859,-.49191,1.37188,.875,-.46757,1.59767,.96185,-.43558,1.5714,.93434,-.38566,1.56188,.875,-.36757,1.57469,.81859,-.39191,1.60233,.79815,-.44442,1.6286,.82566,-.49434,1.63812,.885,-.51243,1.62531,.94141,-.48809],[0,1,2,2,3,4,4,5,6,6,7,0,0,2,4,4,6,0,8,9,10,10,11,12,12,13,14,14,15,8,8,10,12,12,14,8,0,7,10,0,10,9,7,6,11,7,11,10,6,5,12,6,12,11,5,4,13,5,13,12,4,3,14,4,14,13,3,2,15,3,15,14,2,1,8,2,8,15,1,0,9,1,9,8,16,17,18,18,19,20,20,21,22,22,23,16,16,18,20,20,22,16,24,25,26,26,27,28,28,29,30,30,31,24,24,26,28,28,30,24,16,23,26,16,26,25,23,22,27,23,27,26,22,21,28,22,28,27,21,20,29,21,29,28,20,19,30,20,30,29,19,18,31,19,31,30,18,17,24,18,24,31,17,16,25,17,25,24,32,33,34,34,35,36,36,37,38,38,39,32,32,34,36,36,38,32,40,41,42,42,43,44,44,45,46,46,47,40,40,42,44,44,46,40,32,39,42,32,42,41,39,38,43,39,43,42,38,37,44,38,44,43,37,36,45,37,45,44,36,35,46,36,46,45,35,34,47,35,47,46,34,33,40,34,40,47,33,32,41,33,41,40,48,49,50,50,51,52,52,53,54,54,55,48,48,50,52,52,54,48,56,57,58,58,59,60,60,61,62,62,63,56,56,58,60,60,62,56,48,55,58,48,58,57,55,54,59,55,59,58,54,53,60,54,60,59,53,52,61,53,61,60,52,51,62,52,62,61,51,50,63,51,63,62,50,49,56,50,56,63,49,48,57,49,57,56,64,65,66,66,67,68,68,69,70,70,71,64,64,66,68,68,70,64,72,73,74,74,75,76,76,77,78,78,79,72,72,74,76,76,78,72,64,71,74,64,74,73,71,70,75,71,75,74,70,69,76,70,76,75,69,68,77,69,77,76,68,67,78,68,78,77,67,66,79,67,79,78,66,65,72,66,72,79,65,64,73,65,73,72,80,81,82,82,83,84,84,85,86,86,87,80,80,82,84,84,86,80,88,89,90,90,91,92,92,93,94,94,95,88,88,90,92,92,94,88,80,87,90,80,90,89,87,86,91,87,91,90,86,85,92,86,92,91,85,84,93,85,93,92,84,83,94,84,94,93,83,82,95,83,95,94,82,81,88,82,88,95,81,80,89,81,89,88,96,97,98,98,99,100,100,101,102,102,103,96,96,98,100,100,102,96,104,105,106,106,107,108,108,109,110,110,111,104,104,106,108,108,110,104,96,103,106,96,106,105,103,102,107,103,107,106,102,101,108,102,108,107,101,100,109,101,109,108,100,99,110,100,110,109,99,98,111,99,111,110,98,97,104,98,104,111,97,96,105,97,105,104,112,113,114,114,115,116,116,117,118,118,119,112,112,114,116,116,118,112,120,121,122,122,123,124,124,125,126,126,127,120,120,122,124,124,126,120,112,119,122,112,122,121,119,118,123,119,123,122,118,117,124,118,124,123,117,116,125,117,125,124,116,115,126,116,126,125,115,114,127,115,127,126,114,113,120,114,120,127,113,112,121,113,121,120,128,129,130,130,131,132,132,133,134,134,135,128,128,130,132,132,134,128,136,137,138,138,139,140,140,141,142,142,143,136,136,138,140,140,142,136,128,135,138,128,138,137,135,134,139,135,139,138,134,133,140,134,140,139,133,132,141,133,141,140,132,131,142,132,142,141,131,130,143,131,143,142,130,129,136,130,136,143,129,128,137,129,137,136,144,145,146,146,147,148,148,149,150,150,151,144,144,146,148,148,150,144,152,153,154,154,155,156,156,157,158,158,159,152,152,154,156,156,158,152,144,151,154,144,154,153,151,150,155,151,155,154,150,149,156,150,156,155,149,148,157,149,157,156,148,147,158,148,158,157,147,146,159,147,159,158,146,145,152,146,152,159,145,144,153,145,153,152]],paint:[[-1.49,-.81777,-.47777,-1.49,-.792,-.54,-1.49,-.81777,-.60223,-1.49,-.88,-.628,-1.49,-.94223,-.60223,-1.49,-.968,-.54,-1.49,-.94223,-.47777,-1.49,-.88,-.452,-1.31,-.792,-.54,-1.31,-.81777,-.47777,-1.31,-.88,-.452,-1.31,-.94223,-.47777,-1.31,-.968,-.54,-1.31,-.94223,-.60223,-1.31,-.88,-.628,-1.31,-.81777,-.60223,-1.49,.94223,-.47777,-1.49,.968,-.54,-1.49,.94223,-.60223,-1.49,.88,-.628,-1.49,.81777,-.60223,-1.49,.792,-.54,-1.49,.81777,-.47777,-1.49,.88,-.452,-1.31,.968,-.54,-1.31,.94223,-.47777,-1.31,.88,-.452,-1.31,.81777,-.47777,-1.31,.792,-.54,-1.31,.81777,-.60223,-1.31,.88,-.628,-1.31,.94223,-.60223],[0,1,2,2,3,4,4,5,6,6,7,0,0,2,4,4,6,0,8,9,10,10,11,12,12,13,14,14,15,8,8,10,12,12,14,8,0,7,10,0,10,9,7,6,11,7,11,10,6,5,12,6,12,11,5,4,13,5,13,12,4,3,14,4,14,13,3,2,15,3,15,14,2,1,8,2,8,15,1,0,9,1,9,8,16,17,18,18,19,20,20,21,22,22,23,16,16,18,20,20,22,16,24,25,26,26,27,28,28,29,30,30,31,24,24,26,28,28,30,24,16,23,26,16,26,25,23,22,27,23,27,26,22,21,28,22,28,27,21,20,29,21,29,28,20,19,30,20,30,29,19,18,31,19,31,30,18,17,24,18,24,31,17,16,25,17,25,24]],trim:[[-.8146,-.5246,.14034,-.74577,-.55275,.13054,-.68527,-.53242,.09114,-.66855,-.47552,.04521,-.7054,-.4154,.01966,-.77423,-.38725,.02946,-.83473,-.40758,.06886,-.85145,-.46448,.11479,-1.004,-.93235,-.48802,-1.04755,-.91455,-.48183,-1.07086,-.87651,-.49799,-1.06028,-.84051,-.52705,-1.022,-.82765,-.55198,-.97845,-.84545,-.55817,-.95514,-.88349,-.54201,-.96572,-.91949,-.51295,.69186,-.53814,.09783,.75611,-.55161,.13412,.82263,-.51727,.13871,.85247,-.45524,.10891,.82814,-.40186,.06217,.76389,-.38839,.02588,.69737,-.42273,.02129,.66753,-.48476,.05109,1.01054,-.93163,-.48576,.96989,-.92311,-.50872,.9545,-.88934,-.53829,.97338,-.8501,-.55714,1.01546,-.82837,-.55424,1.05611,-.83689,-.53128,1.0715,-.87066,-.50171,1.05262,-.9099,-.48286,-.82814,.40186,.06217,-.76389,.38839,.02588,-.69737,.42273,.02129,-.66753,.48476,.05109,-.69186,.53814,.09783,-.75611,.55161,.13412,-.82263,.51727,.13871,-.85247,.45524,.10891,-1.01546,.82837,-.55424,-1.05611,.83689,-.53128,-1.0715,.87066,-.50171,-1.05262,.9099,-.48286,-1.01054,.93163,-.48576,-.96989,.92311,-.50872,-.9545,.88934,-.53829,-.97338,.8501,-.55714,.7054,.4154,.01966,.77423,.38725,.02946,.83473,.40758,.06886,.85145,.46448,.11479,.8146,.5246,.14034,.74577,.55275,.13054,.68527,.53242,.09114,.66855,.47552,.04521,1.022,.82765,-.55198,.97845,.84545,-.55817,.95514,.88349,-.54201,.96572,.91949,-.51295,1.004,.93235,-.48802,1.04755,.91455,-.48183,1.07086,.87651,-.49799,1.06028,.84051,-.52705],[0,1,2,2,3,4,4,5,6,6,7,0,0,2,4,4,6,0,8,9,10,10,11,12,12,13,14,14,15,8,8,10,12,12,14,8,0,7,10,0,10,9,7,6,11,7,11,10,6,5,12,6,12,11,5,4,13,5,13,12,4,3,14,4,14,13,3,2,15,3,15,14,2,1,8,2,8,15,1,0,9,1,9,8,16,17,18,18,19,20,20,21,22,22,23,16,16,18,20,20,22,16,24,25,26,26,27,28,28,29,30,30,31,24,24,26,28,28,30,24,16,23,26,16,26,25,23,22,27,23,27,26,22,21,28,22,28,27,21,20,29,21,29,28,20,19,30,20,30,29,19,18,31,19,31,30,18,17,24,18,24,31,17,16,25,17,25,24,32,33,34,34,35,36,36,37,38,38,39,32,32,34,36,36,38,32,40,41,42,42,43,44,44,45,46,46,47,40,40,42,44,44,46,40,32,39,42,32,42,41,39,38,43,39,43,42,38,37,44,38,44,43,37,36,45,37,45,44,36,35,46,36,46,45,35,34,47,35,47,46,34,33,40,34,40,47,33,32,41,33,41,40,48,49,50,50,51,52,52,53,54,54,55,48,48,50,52,52,54,48,56,57,58,58,59,60,60,61,62,62,63,56,56,58,60,60,62,56,48,55,58,48,58,57,55,54,59,55,59,58,54,53,60,54,60,59,53,52,61,53,61,60,52,51,62,52,62,61,51,50,63,51,63,62,50,49,56,50,56,63,49,48,57,49,57,56]]},rover:{black:[[-.8143,-.992,-.3213,-.88543,-.992,-.26963,-.96904,-.992,-.24246,-1.05696,-.992,-.24246,-1.14057,-.992,-.26963,-1.2117,-.992,-.3213,-1.26337,-.992,-.39243,-1.29054,-.992,-.47604,-1.29054,-.992,-.56396,-1.26337,-.992,-.64757,-1.2117,-.992,-.7187,-1.14057,-.992,-.77037,-1.05696,-.992,-.79754,-.96904,-.992,-.79754,-.88543,-.992,-.77037,-.8143,-.992,-.7187,-.76263,-.992,-.64757,-.73546,-.992,-.56396,-.73546,-.992,-.47604,-.76263,-.992,-.39243,-.88543,-.768,-.26963,-.8143,-.768,-.3213,-.76263,-.768,-.39243,-.73546,-.768,-.47604,-.73546,-.768,-.56396,-.76263,-.768,-.64757,-.8143,-.768,-.7187,-.88543,-.768,-.77037,-.96904,-.768,-.79754,-1.05696,-.768,-.79754,-1.14057,-.768,-.77037,-1.2117,-.768,-.7187,-1.26337,-.768,-.64757,-1.29054,-.768,-.56396,-1.29054,-.768,-.47604,-1.26337,-.768,-.39243,-1.2117,-.768,-.3213,-1.14057,-.768,-.26963,-1.05696,-.768,-.24246,-.96904,-.768,-.24246,1.2117,-.992,-.3213,1.14057,-.992,-.26963,1.05696,-.992,-.24246,.96904,-.992,-.24246,.88543,-.992,-.26963,.8143,-.992,-.3213,.76263,-.992,-.39243,.73546,-.992,-.47604,.73546,-.992,-.56396,.76263,-.992,-.64757,.8143,-.992,-.7187,.88543,-.992,-.77037,.96904,-.992,-.79754,1.05696,-.992,-.79754,1.14057,-.992,-.77037,1.2117,-.992,-.7187,1.26337,-.992,-.64757,1.29054,-.992,-.56396,1.29054,-.992,-.47604,1.26337,-.992,-.39243,1.14057,-.768,-.26963,1.2117,-.768,-.3213,1.26337,-.768,-.39243,1.29054,-.768,-.47604,1.29054,-.768,-.56396,1.26337,-.768,-.64757,1.2117,-.768,-.7187,1.14057,-.768,-.77037,1.05696,-.768,-.79754,.96904,-.768,-.79754,.88543,-.768,-.77037,.8143,-.768,-.7187,.76263,-.768,-.64757,.73546,-.768,-.56396,.73546,-.768,-.47604,.76263,-.768,-.39243,.8143,-.768,-.3213,.88543,-.768,-.26963,.96904,-.768,-.24246,1.05696,-.768,-.24246,-.8143,.768,-.3213,-.88543,.768,-.26963,-.96904,.768,-.24246,-1.05696,.768,-.24246,-1.14057,.768,-.26963,-1.2117,.768,-.3213,-1.26337,.768,-.39243,-1.29054,.768,-.47604,-1.29054,.768,-.56396,-1.26337,.768,-.64757,-1.2117,.768,-.7187,-1.14057,.768,-.77037,-1.05696,.768,-.79754,-.96904,.768,-.79754,-.88543,.768,-.77037,-.8143,.768,-.7187,-.76263,.768,-.64757,-.73546,.768,-.56396,-.73546,.768,-.47604,-.76263,.768,-.39243,-.88543,.992,-.26963,-.8143,.992,-.3213,-.76263,.992,-.39243,-.73546,.992,-.47604,-.73546,.992,-.56396,-.76263,.992,-.64757,-.8143,.992,-.7187,-.88543,.992,-.77037,-.96904,.992,-.79754,-1.05696,.992,-.79754,-1.14057,.992,-.77037,-1.2117,.992,-.7187,-1.26337,.992,-.64757,-1.29054,.992,-.56396,-1.29054,.992,-.47604,-1.26337,.992,-.39243,-1.2117,.992,-.3213,-1.14057,.992,-.26963,-1.05696,.992,-.24246,-.96904,.992,-.24246,1.2117,.768,-.3213,1.14057,.768,-.26963,1.05696,.768,-.24246,.96904,.768,-.24246,.88543,.768,-.26963,.8143,.768,-.3213,.76263,.768,-.39243,.73546,.768,-.47604,.73546,.768,-.56396,.76263,.768,-.64757,.8143,.768,-.7187,.88543,.768,-.77037,.96904,.768,-.79754,1.05696,.768,-.79754,1.14057,.768,-.77037,1.2117,.768,-.7187,1.26337,.768,-.64757,1.29054,.768,-.56396,1.29054,.768,-.47604,1.26337,.768,-.39243,1.14057,.992,-.26963,1.2117,.992,-.3213,1.26337,.992,-.39243,1.29054,.992,-.47604,1.29054,.992,-.56396,1.26337,.992,-.64757,1.2117,.992,-.7187,1.14057,.992,-.77037,1.05696,.992,-.79754,.96904,.992,-.79754,.88543,.992,-.77037,.8143,.992,-.7187,.76263,.992,-.64757,.73546,.992,-.56396,.73546,.992,-.47604,.76263,.992,-.39243,.8143,.992,-.3213,.88543,.992,-.26963,.96904,.992,-.24246,1.05696,.992,-.24246],[0,1,2,2,3,4,4,5,6,6,7,8,8,9,10,10,11,12,12,13,14,14,15,16,16,17,18,18,19,0,0,2,4,4,6,8,8,10,12,12,14,16,16,18,0,0,4,8,8,12,16,8,16,0,20,21,22,22,23,24,24,25,26,26,27,28,28,29,30,30,31,32,32,33,34,34,35,36,36,37,38,38,39,20,20,22,24,24,26,28,28,30,32,32,34,36,36,38,20,20,24,28,28,32,36,28,36,20,0,19,22,0,22,21,19,18,23,19,23,22,18,17,24,18,24,23,17,16,25,17,25,24,16,15,26,16,26,25,15,14,27,15,27,26,14,13,28,14,28,27,13,12,29,13,29,28,12,11,30,12,30,29,11,10,31,11,31,30,10,9,32,10,32,31,9,8,33,9,33,32,8,7,34,8,34,33,7,6,35,7,35,34,6,5,36,6,36,35,5,4,37,5,37,36,4,3,38,4,38,37,3,2,39,3,39,38,2,1,20,2,20,39,1,0,21,1,21,20,40,41,42,42,43,44,44,45,46,46,47,48,48,49,50,50,51,52,52,53,54,54,55,56,56,57,58,58,59,40,40,42,44,44,46,48,48,50,52,52,54,56,56,58,40,40,44,48,48,52,56,48,56,40,60,61,62,62,63,64,64,65,66,66,67,68,68,69,70,70,71,72,72,73,74,74,75,76,76,77,78,78,79,60,60,62,64,64,66,68,68,70,72,72,74,76,76,78,60,60,64,68,68,72,76,68,76,60,40,59,62,40,62,61,59,58,63,59,63,62,58,57,64,58,64,63,57,56,65,57,65,64,56,55,66,56,66,65,55,54,67,55,67,66,54,53,68,54,68,67,53,52,69,53,69,68,52,51,70,52,70,69,51,50,71,51,71,70,50,49,72,50,72,71,49,48,73,49,73,72,48,47,74,48,74,73,47,46,75,47,75,74,46,45,76,46,76,75,45,44,77,45,77,76,44,43,78,44,78,77,43,42,79,43,79,78,42,41,60,42,60,79,41,40,61,41,61,60,80,81,82,82,83,84,84,85,86,86,87,88,88,89,90,90,91,92,92,93,94,94,95,96,96,97,98,98,99,80,80,82,84,84,86,88,88,90,92,92,94,96,96,98,80,80,84,88,88,92,96,88,96,80,100,101,102,102,103,104,104,105,106,106,107,108,108,109,110,110,111,112,112,113,114,114,115,116,116,117,118,118,119,100,100,102,104,104,106,108,108,110,112,112,114,116,116,118,100,100,104,108,108,112,116,108,116,100,80,99,102,80,102,101,99,98,103,99,103,102,98,97,104,98,104,103,97,96,105,97,105,104,96,95,106,96,106,105,95,94,107,95,107,106,94,93,108,94,108,107,93,92,109,93,109,108,92,91,110,92,110,109,91,90,111,91,111,110,90,89,112,90,112,111,89,88,113,89,113,112,88,87,114,88,114,113,87,86,115,87,115,114,86,85,116,86,116,115,85,84,117,85,117,116,84,83,118,84,118,117,83,82,119,83,119,118,82,81,100,82,100,119,81,80,101,81,101,100,120,121,122,122,123,124,124,125,126,126,127,128,128,129,130,130,131,132,132,133,134,134,135,136,136,137,138,138,139,120,120,122,124,124,126,128,128,130,132,132,134,136,136,138,120,120,124,128,128,132,136,128,136,120,140,141,142,142,143,144,144,145,146,146,147,148,148,149,150,150,151,152,152,153,154,154,155,156,156,157,158,158,159,140,140,142,144,144,146,148,148,150,152,152,154,156,156,158,140,140,144,148,148,152,156,148,156,140,120,139,142,120,142,141,139,138,143,139,143,142,138,137,144,138,144,143,137,136,145,137,145,144,136,135,146,136,146,145,135,134,147,135,147,146,134,133,148,134,148,147,133,132,149,133,149,148,132,131,150,132,150,149,131,130,151,131,151,150,130,129,152,130,152,151,129,128,153,129,153,152,128,127,154,128,154,153,127,126,155,127,155,154,126,125,156,126,156,155,125,124,157,125,157,156,124,123,158,124,158,157,123,122,159,123,159,158,122,121,140,122,140,159,121,120,141,121,141,140]],dark:[[-.83038,-.54038,.15396,-.74361,-.57663,.14113,-.66645,-.55042,.09249,-.64408,-.4771,.03653,-.68962,-.39962,.00604,-.77639,-.36337,.01887,-.85355,-.38958,.06751,-.87592,-.4629,.12347,-.87493,-.76803,-.1778,-.9547,-.7347,-.166,-.99657,-.66347,-.19404,-.97601,-.59606,-.24549,-.90507,-.57197,-.2902,-.8253,-.6053,-.302,-.78343,-.67653,-.27396,-.80399,-.74394,-.22251,.67339,-.55661,.09931,.75445,-.57551,.14491,.83876,-.5326,.15248,.87694,-.45302,.1176,.84661,-.38339,.06069,.76555,-.36449,.01509,.68124,-.4074,.00752,.64306,-.48698,.0424,.8849,-.767,-.17433,.81037,-.74963,-.21625,.78249,-.68561,-.26857,.81759,-.61245,-.30064,.8951,-.573,-.29367,.96963,-.59037,-.25175,.99751,-.65439,-.19943,.96241,-.72755,-.16736,-.84661,.38339,.06069,-.76555,.36449,.01509,-.68124,.4074,.00752,-.64306,.48698,.0424,-.67339,.55661,.09931,-.75445,.57551,.14491,-.83876,.5326,.15248,-.87694,.45302,.1176,-.8951,.573,-.29367,-.96963,.59037,-.25175,-.99751,.65439,-.19943,-.96241,.72755,-.16736,-.8849,.767,-.17433,-.81037,.74963,-.21625,-.78249,.68561,-.26857,-.81759,.61245,-.30064,.68962,.39962,.00604,.77639,.36337,.01887,.85355,.38958,.06751,.87592,.4629,.12347,.83038,.54038,.15396,.74361,.57663,.14113,.66645,.55042,.09249,.64408,.4771,.03653,.90507,.57197,-.2902,.8253,.6053,-.302,.78343,.67653,-.27396,.80399,.74394,-.22251,.87493,.76803,-.1778,.9547,.7347,-.166,.99657,.66347,-.19404,.97601,.59606,-.24549],[0,1,2,2,3,4,4,5,6,6,7,0,0,2,4,4,6,0,8,9,10,10,11,12,12,13,14,14,15,8,8,10,12,12,14,8,0,7,10,0,10,9,7,6,11,7,11,10,6,5,12,6,12,11,5,4,13,5,13,12,4,3,14,4,14,13,3,2,15,3,15,14,2,1,8,2,8,15,1,0,9,1,9,8,16,17,18,18,19,20,20,21,22,22,23,16,16,18,20,20,22,16,24,25,26,26,27,28,28,29,30,30,31,24,24,26,28,28,30,24,16,23,26,16,26,25,23,22,27,23,27,26,22,21,28,22,28,27,21,20,29,21,29,28,20,19,30,20,30,29,19,18,31,19,31,30,18,17,24,18,24,31,17,16,25,17,25,24,32,33,34,34,35,36,36,37,38,38,39,32,32,34,36,36,38,32,40,41,42,42,43,44,44,45,46,46,47,40,40,42,44,44,46,40,32,39,42,32,42,41,39,38,43,39,43,42,38,37,44,38,44,43,37,36,45,37,45,44,36,35,46,36,46,45,35,34,47,35,47,46,34,33,40,34,40,47,33,32,41,33,41,40,48,49,50,50,51,52,52,53,54,54,55,48,48,50,52,52,54,48,56,57,58,58,59,60,60,61,62,62,63,56,56,58,60,60,62,56,48,55,58,48,58,57,55,54,59,55,59,58,54,53,60,54,60,59,53,52,61,53,61,60,52,51,62,52,62,61,51,50,63,51,63,62,50,49,56,50,56,63,49,48,57,49,57,56]],joint:[[-.95148,-1.02,-.45848,-.9735,-1.02,-.44248,-.99939,-1.02,-.43407,-1.02661,-1.02,-.43407,-1.0525,-1.02,-.44248,-1.07452,-1.02,-.45848,-1.09052,-1.02,-.4805,-1.09893,-1.02,-.50639,-1.09893,-1.02,-.53361,-1.09052,-1.02,-.5595,-1.07452,-1.02,-.58152,-1.0525,-1.02,-.59752,-1.02661,-1.02,-.60593,-.99939,-1.02,-.60593,-.9735,-1.02,-.59752,-.95148,-1.02,-.58152,-.93548,-1.02,-.5595,-.92707,-1.02,-.53361,-.92707,-1.02,-.50639,-.93548,-1.02,-.4805,-.9735,-.74,-.44248,-.95148,-.74,-.45848,-.93548,-.74,-.4805,-.92707,-.74,-.50639,-.92707,-.74,-.53361,-.93548,-.74,-.5595,-.95148,-.74,-.58152,-.9735,-.74,-.59752,-.99939,-.74,-.60593,-1.02661,-.74,-.60593,-1.0525,-.74,-.59752,-1.07452,-.74,-.58152,-1.09052,-.74,-.5595,-1.09893,-.74,-.53361,-1.09893,-.74,-.50639,-1.09052,-.74,-.4805,-1.07452,-.74,-.45848,-1.0525,-.74,-.44248,-1.02661,-.74,-.43407,-.99939,-.74,-.43407,1.07452,-1.02,-.45848,1.0525,-1.02,-.44248,1.02661,-1.02,-.43407,.99939,-1.02,-.43407,.9735,-1.02,-.44248,.95148,-1.02,-.45848,.93548,-1.02,-.4805,.92707,-1.02,-.50639,.92707,-1.02,-.53361,.93548,-1.02,-.5595,.95148,-1.02,-.58152,.9735,-1.02,-.59752,.99939,-1.02,-.60593,1.02661,-1.02,-.60593,1.0525,-1.02,-.59752,1.07452,-1.02,-.58152,1.09052,-1.02,-.5595,1.09893,-1.02,-.53361,1.09893,-1.02,-.50639,1.09052,-1.02,-.4805,1.0525,-.74,-.44248,1.07452,-.74,-.45848,1.09052,-.74,-.4805,1.09893,-.74,-.50639,1.09893,-.74,-.53361,1.09052,-.74,-.5595,1.07452,-.74,-.58152,1.0525,-.74,-.59752,1.02661,-.74,-.60593,.99939,-.74,-.60593,.9735,-.74,-.59752,.95148,-.74,-.58152,.93548,-.74,-.5595,.92707,-.74,-.53361,.92707,-.74,-.50639,.93548,-.74,-.4805,.95148,-.74,-.45848,.9735,-.74,-.44248,.99939,-.74,-.43407,1.02661,-.74,-.43407,-.95148,.74,-.45848,-.9735,.74,-.44248,-.99939,.74,-.43407,-1.02661,.74,-.43407,-1.0525,.74,-.44248,-1.07452,.74,-.45848,-1.09052,.74,-.4805,-1.09893,.74,-.50639,-1.09893,.74,-.53361,-1.09052,.74,-.5595,-1.07452,.74,-.58152,-1.0525,.74,-.59752,-1.02661,.74,-.60593,-.99939,.74,-.60593,-.9735,.74,-.59752,-.95148,.74,-.58152,-.93548,.74,-.5595,-.92707,.74,-.53361,-.92707,.74,-.50639,-.93548,.74,-.4805,-.9735,1.02,-.44248,-.95148,1.02,-.45848,-.93548,1.02,-.4805,-.92707,1.02,-.50639,-.92707,1.02,-.53361,-.93548,1.02,-.5595,-.95148,1.02,-.58152,-.9735,1.02,-.59752,-.99939,1.02,-.60593,-1.02661,1.02,-.60593,-1.0525,1.02,-.59752,-1.07452,1.02,-.58152,-1.09052,1.02,-.5595,-1.09893,1.02,-.53361,-1.09893,1.02,-.50639,-1.09052,1.02,-.4805,-1.07452,1.02,-.45848,-1.0525,1.02,-.44248,-1.02661,1.02,-.43407,-.99939,1.02,-.43407,1.07452,.74,-.45848,1.0525,.74,-.44248,1.02661,.74,-.43407,.99939,.74,-.43407,.9735,.74,-.44248,.95148,.74,-.45848,.93548,.74,-.4805,.92707,.74,-.50639,.92707,.74,-.53361,.93548,.74,-.5595,.95148,.74,-.58152,.9735,.74,-.59752,.99939,.74,-.60593,1.02661,.74,-.60593,1.0525,.74,-.59752,1.07452,.74,-.58152,1.09052,.74,-.5595,1.09893,.74,-.53361,1.09893,.74,-.50639,1.09052,.74,-.4805,1.0525,1.02,-.44248,1.07452,1.02,-.45848,1.09052,1.02,-.4805,1.09893,1.02,-.50639,1.09893,1.02,-.53361,1.09052,1.02,-.5595,1.07452,1.02,-.58152,1.0525,1.02,-.59752,1.02661,1.02,-.60593,.99939,1.02,-.60593,.9735,1.02,-.59752,.95148,1.02,-.58152,.93548,1.02,-.5595,.92707,1.02,-.53361,.92707,1.02,-.50639,.93548,1.02,-.4805,.95148,1.02,-.45848,.9735,1.02,-.44248,.99939,1.02,-.43407,1.02661,1.02,-.43407],[0,1,2,2,3,4,4,5,6,6,7,8,8,9,10,10,11,12,12,13,14,14,15,16,16,17,18,18,19,0,0,2,4,4,6,8,8,10,12,12,14,16,16,18,0,0,4,8,8,12,16,8,16,0,20,21,22,22,23,24,24,25,26,26,27,28,28,29,30,30,31,32,32,33,34,34,35,36,36,37,38,38,39,20,20,22,24,24,26,28,28,30,32,32,34,36,36,38,20,20,24,28,28,32,36,28,36,20,0,19,22,0,22,21,19,18,23,19,23,22,18,17,24,18,24,23,17,16,25,17,25,24,16,15,26,16,26,25,15,14,27,15,27,26,14,13,28,14,28,27,13,12,29,13,29,28,12,11,30,12,30,29,11,10,31,11,31,30,10,9,32,10,32,31,9,8,33,9,33,32,8,7,34,8,34,33,7,6,35,7,35,34,6,5,36,6,36,35,5,4,37,5,37,36,4,3,38,4,38,37,3,2,39,3,39,38,2,1,20,2,20,39,1,0,21,1,21,20,40,41,42,42,43,44,44,45,46,46,47,48,48,49,50,50,51,52,52,53,54,54,55,56,56,57,58,58,59,40,40,42,44,44,46,48,48,50,52,52,54,56,56,58,40,40,44,48,48,52,56,48,56,40,60,61,62,62,63,64,64,65,66,66,67,68,68,69,70,70,71,72,72,73,74,74,75,76,76,77,78,78,79,60,60,62,64,64,66,68,68,70,72,72,74,76,76,78,60,60,64,68,68,72,76,68,76,60,40,59,62,40,62,61,59,58,63,59,63,62,58,57,64,58,64,63,57,56,65,57,65,64,56,55,66,56,66,65,55,54,67,55,67,66,54,53,68,54,68,67,53,52,69,53,69,68,52,51,70,52,70,69,51,50,71,51,71,70,50,49,72,50,72,71,49,48,73,49,73,72,48,47,74,48,74,73,47,46,75,47,75,74,46,45,76,46,76,75,45,44,77,45,77,76,44,43,78,44,78,77,43,42,79,43,79,78,42,41,60,42,60,79,41,40,61,41,61,60,80,81,82,82,83,84,84,85,86,86,87,88,88,89,90,90,91,92,92,93,94,94,95,96,96,97,98,98,99,80,80,82,84,84,86,88,88,90,92,92,94,96,96,98,80,80,84,88,88,92,96,88,96,80,100,101,102,102,103,104,104,105,106,106,107,108,108,109,110,110,111,112,112,113,114,114,115,116,116,117,118,118,119,100,100,102,104,104,106,108,108,110,112,112,114,116,116,118,100,100,104,108,108,112,116,108,116,100,80,99,102,80,102,101,99,98,103,99,103,102,98,97,104,98,104,103,97,96,105,97,105,104,96,95,106,96,106,105,95,94,107,95,107,106,94,93,108,94,108,107,93,92,109,93,109,108,92,91,110,92,110,109,91,90,111,91,111,110,90,89,112,90,112,111,89,88,113,89,113,112,88,87,114,88,114,113,87,86,115,87,115,114,86,85,116,86,116,115,85,84,117,85,117,116,84,83,118,84,118,117,83,82,119,83,119,118,82,81,100,82,100,119,81,80,101,81,101,100,120,121,122,122,123,124,124,125,126,126,127,128,128,129,130,130,131,132,132,133,134,134,135,136,136,137,138,138,139,120,120,122,124,124,126,128,128,130,132,132,134,136,136,138,120,120,124,128,128,132,136,128,136,120,140,141,142,142,143,144,144,145,146,146,147,148,148,149,150,150,151,152,152,153,154,154,155,156,156,157,158,158,159,140,140,142,144,144,146,148,148,150,152,152,154,156,156,158,140,140,144,148,148,152,156,148,156,140,120,139,142,120,142,141,139,138,143,139,143,142,138,137,144,138,144,143,137,136,145,137,145,144,136,135,146,136,146,145,135,134,147,135,147,146,134,133,148,134,148,147,133,132,149,133,149,148,132,131,150,132,150,149,131,130,151,131,151,150,130,129,152,130,152,151,129,128,153,129,153,152,128,127,154,128,154,153,127,126,155,127,155,154,126,125,156,126,156,155,125,124,157,125,157,156,124,123,158,124,158,157,123,122,159,123,159,158,122,121,140,122,140,159,121,120,141,121,141,140]],trim:[[-.8146,-.5246,.14034,-.74577,-.55275,.13054,-.68527,-.53242,.09114,-.66855,-.47552,.04521,-.7054,-.4154,.01966,-.77423,-.38725,.02946,-.83473,-.40758,.06886,-.85145,-.46448,.11479,-1.004,-.93235,-.48802,-1.04755,-.91455,-.48183,-1.07086,-.87651,-.49799,-1.06028,-.84051,-.52705,-1.022,-.82765,-.55198,-.97845,-.84545,-.55817,-.95514,-.88349,-.54201,-.96572,-.91949,-.51295,-.90128,-1.002,-.40828,-.94127,-1.002,-.37922,-.98828,-1.002,-.36395,-1.03772,-1.002,-.36395,-1.08473,-1.002,-.37922,-1.12472,-1.002,-.40828,-1.15378,-1.002,-.44827,-1.16905,-1.002,-.49528,-1.16905,-1.002,-.54472,-1.15378,-1.002,-.59173,-1.12472,-1.002,-.63172,-1.08473,-1.002,-.66078,-1.03772,-1.002,-.67605,-.98828,-1.002,-.67605,-.94127,-1.002,-.66078,-.90128,-1.002,-.63172,-.87222,-1.002,-.59173,-.85695,-1.002,-.54472,-.85695,-1.002,-.49528,-.87222,-1.002,-.44827,-.94127,-.758,-.37922,-.90128,-.758,-.40828,-.87222,-.758,-.44827,-.85695,-.758,-.49528,-.85695,-.758,-.54472,-.87222,-.758,-.59173,-.90128,-.758,-.63172,-.94127,-.758,-.66078,-.98828,-.758,-.67605,-1.03772,-.758,-.67605,-1.08473,-.758,-.66078,-1.12472,-.758,-.63172,-1.15378,-.758,-.59173,-1.16905,-.758,-.54472,-1.16905,-.758,-.49528,-1.15378,-.758,-.44827,-1.12472,-.758,-.40828,-1.08473,-.758,-.37922,-1.03772,-.758,-.36395,-.98828,-.758,-.36395,.69186,-.53814,.09783,.75611,-.55161,.13412,.82263,-.51727,.13871,.85247,-.45524,.10891,.82814,-.40186,.06217,.76389,-.38839,.02588,.69737,-.42273,.02129,.66753,-.48476,.05109,1.01054,-.93163,-.48576,.96989,-.92311,-.50872,.9545,-.88934,-.53829,.97338,-.8501,-.55714,1.01546,-.82837,-.55424,1.05611,-.83689,-.53128,1.0715,-.87066,-.50171,1.05262,-.9099,-.48286,1.12472,-1.002,-.40828,1.08473,-1.002,-.37922,1.03772,-1.002,-.36395,.98828,-1.002,-.36395,.94127,-1.002,-.37922,.90128,-1.002,-.40828,.87222,-1.002,-.44827,.85695,-1.002,-.49528,.85695,-1.002,-.54472,.87222,-1.002,-.59173,.90128,-1.002,-.63172,.94127,-1.002,-.66078,.98828,-1.002,-.67605,1.03772,-1.002,-.67605,1.08473,-1.002,-.66078,1.12472,-1.002,-.63172,1.15378,-1.002,-.59173,1.16905,-1.002,-.54472,1.16905,-1.002,-.49528,1.15378,-1.002,-.44827,1.08473,-.758,-.37922,1.12472,-.758,-.40828,1.15378,-.758,-.44827,1.16905,-.758,-.49528,1.16905,-.758,-.54472,1.15378,-.758,-.59173,1.12472,-.758,-.63172,1.08473,-.758,-.66078,1.03772,-.758,-.67605,.98828,-.758,-.67605,.94127,-.758,-.66078,.90128,-.758,-.63172,.87222,-.758,-.59173,.85695,-.758,-.54472,.85695,-.758,-.49528,.87222,-.758,-.44827,.90128,-.758,-.40828,.94127,-.758,-.37922,.98828,-.758,-.36395,1.03772,-.758,-.36395,-.82814,.40186,.06217,-.76389,.38839,.02588,-.69737,.42273,.02129,-.66753,.48476,.05109,-.69186,.53814,.09783,-.75611,.55161,.13412,-.82263,.51727,.13871,-.85247,.45524,.10891,-1.01546,.82837,-.55424,-1.05611,.83689,-.53128,-1.0715,.87066,-.50171,-1.05262,.9099,-.48286,-1.01054,.93163,-.48576,-.96989,.92311,-.50872,-.9545,.88934,-.53829,-.97338,.8501,-.55714,-.90128,.758,-.40828,-.94127,.758,-.37922,-.98828,.758,-.36395,-1.03772,.758,-.36395,-1.08473,.758,-.37922,-1.12472,.758,-.40828,-1.15378,.758,-.44827,-1.16905,.758,-.49528,-1.16905,.758,-.54472,-1.15378,.758,-.59173,-1.12472,.758,-.63172,-1.08473,.758,-.66078,-1.03772,.758,-.67605,-.98828,.758,-.67605,-.94127,.758,-.66078,-.90128,.758,-.63172,-.87222,.758,-.59173,-.85695,.758,-.54472,-.85695,.758,-.49528,-.87222,.758,-.44827,-.94127,1.002,-.37922,-.90128,1.002,-.40828,-.87222,1.002,-.44827,-.85695,1.002,-.49528,-.85695,1.002,-.54472,-.87222,1.002,-.59173,-.90128,1.002,-.63172,-.94127,1.002,-.66078,-.98828,1.002,-.67605,-1.03772,1.002,-.67605,-1.08473,1.002,-.66078,-1.12472,1.002,-.63172,-1.15378,1.002,-.59173,-1.16905,1.002,-.54472,-1.16905,1.002,-.49528,-1.15378,1.002,-.44827,-1.12472,1.002,-.40828,-1.08473,1.002,-.37922,-1.03772,1.002,-.36395,-.98828,1.002,-.36395,.7054,.4154,.01966,.77423,.38725,.02946,.83473,.40758,.06886,.85145,.46448,.11479,.8146,.5246,.14034,.74577,.55275,.13054,.68527,.53242,.09114,.66855,.47552,.04521,1.022,.82765,-.55198,.97845,.84545,-.55817,.95514,.88349,-.54201,.96572,.91949,-.51295,1.004,.93235,-.48802,1.04755,.91455,-.48183,1.07086,.87651,-.49799,1.06028,.84051,-.52705,1.12472,.758,-.40828,1.08473,.758,-.37922,1.03772,.758,-.36395,.98828,.758,-.36395,.94127,.758,-.37922,.90128,.758,-.40828,.87222,.758,-.44827,.85695,.758,-.49528,.85695,.758,-.54472,.87222,.758,-.59173,.90128,.758,-.63172,.94127,.758,-.66078,.98828,.758,-.67605,1.03772,.758,-.67605,1.08473,.758,-.66078,1.12472,.758,-.63172,1.15378,.758,-.59173,1.16905,.758,-.54472,1.16905,.758,-.49528,1.15378,.758,-.44827,1.08473,1.002,-.37922,1.12472,1.002,-.40828,1.15378,1.002,-.44827,1.16905,1.002,-.49528,1.16905,1.002,-.54472,1.15378,1.002,-.59173,1.12472,1.002,-.63172,1.08473,1.002,-.66078,1.03772,1.002,-.67605,.98828,1.002,-.67605,.94127,1.002,-.66078,.90128,1.002,-.63172,.87222,1.002,-.59173,.85695,1.002,-.54472,.85695,1.002,-.49528,.87222,1.002,-.44827,.90128,1.002,-.40828,.94127,1.002,-.37922,.98828,1.002,-.36395,1.03772,1.002,-.36395],[0,1,2,2,3,4,4,5,6,6,7,0,0,2,4,4,6,0,8,9,10,10,11,12,12,13,14,14,15,8,8,10,12,12,14,8,0,7,10,0,10,9,7,6,11,7,11,10,6,5,12,6,12,11,5,4,13,5,13,12,4,3,14,4,14,13,3,2,15,3,15,14,2,1,8,2,8,15,1,0,9,1,9,8,16,17,18,18,19,20,20,21,22,22,23,24,24,25,26,26,27,28,28,29,30,30,31,32,32,33,34,34,35,16,16,18,20,20,22,24,24,26,28,28,30,32,32,34,16,16,20,24,24,28,32,24,32,16,36,37,38,38,39,40,40,41,42,42,43,44,44,45,46,46,47,48,48,49,50,50,51,52,52,53,54,54,55,36,36,38,40,40,42,44,44,46,48,48,50,52,52,54,36,36,40,44,44,48,52,44,52,36,16,35,38,16,38,37,35,34,39,35,39,38,34,33,40,34,40,39,33,32,41,33,41,40,32,31,42,32,42,41,31,30,43,31,43,42,30,29,44,30,44,43,29,28,45,29,45,44,28,27,46,28,46,45,27,26,47,27,47,46,26,25,48,26,48,47,25,24,49,25,49,48,24,23,50,24,50,49,23,22,51,23,51,50,22,21,52,22,52,51,21,20,53,21,53,52,20,19,54,20,54,53,19,18,55,19,55,54,18,17,36,18,36,55,17,16,37,17,37,36,56,57,58,58,59,60,60,61,62,62,63,56,56,58,60,60,62,56,64,65,66,66,67,68,68,69,70,70,71,64,64,66,68,68,70,64,56,63,66,56,66,65,63,62,67,63,67,66,62,61,68,62,68,67,61,60,69,61,69,68,60,59,70,60,70,69,59,58,71,59,71,70,58,57,64,58,64,71,57,56,65,57,65,64,72,73,74,74,75,76,76,77,78,78,79,80,80,81,82,82,83,84,84,85,86,86,87,88,88,89,90,90,91,72,72,74,76,76,78,80,80,82,84,84,86,88,88,90,72,72,76,80,80,84,88,80,88,72,92,93,94,94,95,96,96,97,98,98,99,100,100,101,102,102,103,104,104,105,106,106,107,108,108,109,110,110,111,92,92,94,96,96,98,100,100,102,104,104,106,108,108,110,92,92,96,100,100,104,108,100,108,92,72,91,94,72,94,93,91,90,95,91,95,94,90,89,96,90,96,95,89,88,97,89,97,96,88,87,98,88,98,97,87,86,99,87,99,98,86,85,100,86,100,99,85,84,101,85,101,100,84,83,102,84,102,101,83,82,103,83,103,102,82,81,104,82,104,103,81,80,105,81,105,104,80,79,106,80,106,105,79,78,107,79,107,106,78,77,108,78,108,107,77,76,109,77,109,108,76,75,110,76,110,109,75,74,111,75,111,110,74,73,92,74,92,111,73,72,93,73,93,92,112,113,114,114,115,116,116,117,118,118,119,112,112,114,116,116,118,112,120,121,122,122,123,124,124,125,126,126,127,120,120,122,124,124,126,120,112,119,122,112,122,121,119,118,123,119,123,122,118,117,124,118,124,123,117,116,125,117,125,124,116,115,126,116,126,125,115,114,127,115,127,126,114,113,120,114,120,127,113,112,121,113,121,120,128,129,130,130,131,132,132,133,134,134,135,136,136,137,138,138,139,140,140,141,142,142,143,144,144,145,146,146,147,128,128,130,132,132,134,136,136,138,140,140,142,144,144,146,128,128,132,136,136,140,144,136,144,128,148,149,150,150,151,152,152,153,154,154,155,156,156,157,158,158,159,160,160,161,162,162,163,164,164,165,166,166,167,148,148,150,152,152,154,156,156,158,160,160,162,164,164,166,148,148,152,156,156,160,164,156,164,148,128,147,150,128,150,149,147,146,151,147,151,150,146,145,152,146,152,151,145,144,153,145,153,152,144,143,154,144,154,153,143,142,155,143,155,154,142,141,156,142,156,155,141,140,157,141,157,156,140,139,158,140,158,157,139,138,159,139,159,158,138,137,160,138,160,159,137,136,161,137,161,160,136,135,162,136,162,161,135,134,163,135,163,162,134,133,164,134,164,163,133,132,165,133,165,164,132,131,166,132,166,165,131,130,167,131,167,166,130,129,148,130,148,167,129,128,149,129,149,148,168,169,170,170,171,172,172,173,174,174,175,168,168,170,172,172,174,168,176,177,178,178,179,180,180,181,182,182,183,176,176,178,180,180,182,176,168,175,178,168,178,177,175,174,179,175,179,178,174,173,180,174,180,179,173,172,181,173,181,180,172,171,182,172,182,181,171,170,183,171,183,182,170,169,176,170,176,183,169,168,177,169,177,176,184,185,186,186,187,188,188,189,190,190,191,192,192,193,194,194,195,196,196,197,198,198,199,200,200,201,202,202,203,184,184,186,188,188,190,192,192,194,196,196,198,200,200,202,184,184,188,192,192,196,200,192,200,184,204,205,206,206,207,208,208,209,210,210,211,212,212,213,214,214,215,216,216,217,218,218,219,220,220,221,222,222,223,204,204,206,208,208,210,212,212,214,216,216,218,220,220,222,204,204,208,212,212,216,220,212,220,204,184,203,206,184,206,205,203,202,207,203,207,206,202,201,208,202,208,207,201,200,209,201,209,208,200,199,210,200,210,209,199,198,211,199,211,210,198,197,212,198,212,211,197,196,213,197,213,212,196,195,214,196,214,213,195,194,215,195,215,214,194,193,216,194,216,215,193,192,217,193,217,216,192,191,218,192,218,217,191,190,219,191,219,218,190,189,220,190,220,219,189,188,221,189,221,220,188,187,222,188,222,221,187,186,223,187,223,222,186,185,204,186,204,223,185,184,205,185,205,204]]}}};var qt=i=>document.getElementById(i),Sf={parts:"M12 3 2 8l10 5 10-5-10-5ZM2 12l10 5 10-5M2 16l10 5 10-5",folder:"M3 5h7l2 3h9v12H3z",shuffle:"M3 6h3c6 0 6 12 12 12h3m-3-3 3 3-3 3M3 18h3q2 0 4-3m4-6q2-3 4-3h3m-3-3 3 3-3 3",save:"M4 3h13l4 4v14H3V3zm3 0v7h9V3M7 21v-7h10v7",cube:"M12 2 3 7v10l9 5 9-5V7zM3 7l9 5 9-5m-9 5v10",explode:"M9 3H3v6m12-6h6v6M3 15v6h6m6 0h6v-6M3 3l6 6m6 0 6-6M3 21l6-6m6 0 6 6",plus:"M4 12h16M12 4v16",minus:"M4 12h16",reset:"M3 11a9 9 0 1 1 2 7M3 4v7h7",close:"M5 5l14 14M5 19 19 5",next:"m9 6 6 6-6 6",check:"m5 12 5 5 9-10",Speed:"M3 18a10 10 0 1 1 18 0H3Zm9-4 5-6",Agility:"m13 2-10 12h8l-1 8 11-13h-9z",Armor:"m12 2 9 4c0 10-4 13-9 16C7 19 3 16 3 6z",Lift:"m4 11 8-7 8 7M4 18l8-7 8 7"},Qi=i=>`<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true"><path d="${Sf[i]}"/></svg>`;document.querySelectorAll("[data-icon]").forEach(i=>i.insertAdjacentHTML("afterbegin",Qi(i.dataset.icon)));var{slots:Ae,stats:bf}=ho,F0={Ember:"#ff5915",Gold:"#ffbb1f",Glacier:"#2edbfa",Cobalt:"#447aff",Orchid:"#b575ff",Mint:"#39e7a6"},Ef=Object.fromEntries(Ae.map(i=>[i.id,i.parts[0].id])),ze=Ae[0],Xn={...Ef},gi="Ember",L0=!1,fn=i=>i.parts.find(t=>t.id===Xn[i.id]),qn=new R0({alpha:!0,antialias:!0,preserveDrawingBuffer:!0}),An=new ys,ce=new oi(-2,2,2,-2,.1,100),wn=U,vl=([i,t,e])=>new wn(i,e,-t),O0={};for(let[i,t]of Object.entries(uo.colors)){let e=i==="hot"||i==="ice";O0[i]=e?new Bn({color:"#"+t}):new Es({color:"#"+t,roughness:i==="glass"?.17:.62,metalness:i==="glass"?.42:.19,flatShading:!0})}An.add(new As(14478079,9279919,1.6));function go(i,t,e,n,s){let r=new Cs(n,s);r.position.set(i,t,e),An.add(r)}go(-5,8,4,16774377,2.05);go(2,4,-5,12246527,3);go(-4,1,-2,9163775,1);var _o={},po={};function Tf(i,t){let e=new Xe,n=new Xe;for(let[s,[r,a]]of Object.entries(uo.models[t.id])){let o=new Ze;o.setAttribute("position",new Me(r,3)),o.setIndex(a),o.rotateX(-Math.PI/2),n.add(new Te(o,O0[s]))}if(e.add(n),i.paired){let s=n.clone();s.scale.z=-1,e.add(s)}return e}function Sl(i,t,e,n,s=1){ce.position.copy(t).normalize().multiplyScalar(20),ce.lookAt(0,0,0),ce.updateMatrixWorld(),i.updateMatrixWorld(!0);let r=new ln,a=new wn,o=new se;i.traverse(d=>{if(!d.isMesh)return;o.multiplyMatrices(ce.matrixWorldInverse,d.matrixWorld);let f=d.geometry.attributes.position;for(let p=0;p<f.count;p++)r.expandByPoint(a.fromBufferAttribute(f,p).applyMatrix4(o))});let c=r.getSize(new wn),l=Math.max(c.y/s,c.x/e*n,c.y*n),h=r.getCenter(new wn).applyMatrix4(ce.matrixWorld);return ce.position.add(h),Object.assign(ce,{left:-l*e/2,right:l*e/2,top:l/2,bottom:-l/2}),ce.updateProjectionMatrix(),h}qn.setSize(320,212,!1);for(let i of Ae)for(let t of i.parts){let e=_o[t.id]=Tf(i,t);An.add(e);let n=i.paired&&e.children[1];n&&e.remove(n),Sl(e,new wn(-.62,i.id==="rotor"?.67:.39,i.paired?-1:1),320/212,1.09),qn.render(An,ce),po[t.id]=qn.domElement.toDataURL(),An.remove(e),n&&e.add(n)}var U0=new Xe;An.add(U0);var xo=qt("viewport");xo.append(qn.domElement);qn.setPixelRatio(Math.min(devicePixelRatio,2));var ke=new D0(ce,qn.domElement);ke.enablePan=!1;ke.minZoom=.45;ke.maxZoom=4;ke.zoomSpeed=.72;var wf={Orbit:new wn(-.57,.322,1),Side:new wn(0,0,1),Front:new wn(-1,0,0),Top:new wn(0,1,1e-4)},bl="Orbit",mo=!0,B0=()=>{mo=!0};ke.addEventListener("change",B0);ke.addEventListener("start",()=>{bl!=="Orbit"&&El("Orbit")});function El(i){bl=i;for(let t of qt("views").children)t.classList.toggle("current",t.dataset.view===i)}function z0(i=ce.position.clone().sub(ke.target)){let{clientWidth:t,clientHeight:e}=xo;qn.setSize(t,e,!1);let n=Math.max(1.12,Math.min(1.32,1.1+Math.max(0,t/e-1)*.18)),s=Sl(U0,i,t/e,n,Math.max(.48,1-250/e)),r=Math.max(ce.top*2,3.8),a=Math.min(.04,20/e);ce.top=r*(.5-a),ce.bottom=-r*(.5+a),ce.updateProjectionMatrix(),ke.target.copy(s),ke.update(),B0()}function k0(i){El(i),ce.zoom=1,z0(wf[i])}function Tl(i){ce.zoom=qi.clamp(ce.zoom*i,ke.minZoom,ke.maxZoom),ce.updateProjectionMatrix(),B0()}qt("plus").onclick=()=>Tl(1.18);qt("minus").onclick=()=>Tl(1/1.18);qt("reset").onclick=()=>k0("Orbit");for(let i of qt("views").children)i.onclick=()=>k0(i.dataset.view);var Bs=new Xe;An.add(Bs);var zs=new Rs(34,44,9944015,9944015);zs.material.transparent=!0;zs.material.opacity=.13;zs.material.depthWrite=!1;Bs.add(zs);var N0=document.createElement("canvas");N0.width=N0.height=256;var yo=N0.getContext("2d"),V0=yo.createRadialGradient(128,128,1,128,128,128);V0.addColorStop(0,"#04080ee6");V0.addColorStop(.5,"#04080e88");V0.addColorStop(1,"#04080e00");yo.fillStyle=V0;yo.fillRect(0,0,256,256);var vo=new Te(new ri(8,3.8),new Bn({map:new Ms(N0),transparent:!0,depthWrite:!1}));vo.rotation.x=-Math.PI/2;vo.position.y=.012;Bs.add(vo);An.fog=new xs(2239801,29,40);function wl(i){for(let t of Ae){let e=_o[Xn[t.id]],[n,s,r]=t.explode;e.position.copy(vl(t.mount)).addScaledVector(vl([n,0,r]),i),t.paired&&(e.children[0].position.z=-s*i,e.children[1].position.z=s*i)}Bs.position.y=(Xn.gear==="glide"?-1.35:-1.53)-.82*i}var mi=0;function H0(){U0.clear();for(let i of Ae)U0.add(_o[Xn[i.id]]);O0.paint.color.set(F0[gi]),wl(mi),z0()}function Al(){let i=Number(L0);mi!==i&&(mi=qi.lerp(mi,i,.2),Math.abs(i-mi)<.002&&(mi=i),wl(mi),z0()),mo&&(Bs.visible=ce.position.y>ke.target.y+.2,zs.material.opacity=.14*Math.min(1,(ce.position.y-ke.target.y)/4),qn.render(An,ce),mo=!1),requestAnimationFrame(Al)}qt("explode").onclick=()=>{L0=!L0,qt("explode").setAttribute("aria-pressed",L0)};function Af(i=fn(ze)){qt("stats").innerHTML=bf.map((t,e)=>{let n=Ae.reduce((r,a)=>r+fn(a).stats[e],0),s=i.stats[e]-fn(ze).stats[e];return`<div class="stat">${Qi(t)}${t}
        <span class="delta ${s<0?"negative":""}">${s?(s>0?"+":"")+s:""}</span>
        <span class="num">${n}</span></div><div class="track"><b style="width:${n}%"></b></div>`}).join("")}function fo(i){qt("ability").innerHTML=i.ability?Qi("Agility")+i.ability:"",qt("desc").textContent=i.description,Af(i)}function _i(){qt("maker").textContent=fn(Ae[0]).brand+"  /  "+ho.interface+" series",document.querySelector(".rack small").textContent=Ae.length+" / "+Ae.length,qt("title").textContent=fn(Ae[0]).name,qt("category").innerHTML=ze.name+`<small>${ze.parts.length} options</small>`,qt("slots").replaceChildren();for(let i of Ae){let t=fn(i),e=document.createElement("button");e.className="slot"+(i===ze?" selected":""),e.setAttribute("aria-pressed",i===ze),e.innerHTML=`<img alt="" src="${po[t.id]}"><span><span class="sub">${i.name}</span><strong>${t.name}</strong></span>${Qi("next")}`,e.onclick=()=>{ze=i,_i()},qt("slots").append(e)}qt("choices").replaceChildren();for(let i of ze.parts){let t=i===fn(ze),e=document.createElement("button");e.className="option"+(t?" selected":""),e.setAttribute("aria-pressed",t),e.innerHTML=`<img alt="" src="${po[i.id]}"><span><span class="sub">${i.brand}</span><strong>${i.name}</strong></span><i>${t?Qi("check"):""}</i>`,e.onmouseenter=e.onfocus=()=>fo(i),e.onmouseleave=e.onblur=()=>fo(fn(ze)),e.onclick=()=>{Xn[ze.id]=i.id,H0(),_i()},qt("choices").append(e)}fo(fn(ze)),document.querySelectorAll("#paint button").forEach(i=>{i.classList.toggle("selected",i.title===gi),i.setAttribute("aria-pressed",i.title===gi)})}for(let[i,t]of Object.entries(F0)){let e=document.createElement("button");e.style.setProperty("--swatch",t),e.title=i,e.setAttribute("aria-label",i+" accent"),e.onclick=()=>{gi=i,O0.paint.color.set(t),B0(),_i()},qt("paint").append(e)}qt("random").onclick=()=>{let i=t=>t[Math.floor(Math.random()*t.length)];for(let t of Ae)Xn[t.id]=i(t.parts).id;gi=i(Object.keys(F0)),H0(),_i()};var Cl="rotorlab:M1:1",Cn=[],Ml;function G0(i){clearTimeout(Ml),qt("notice").textContent=i,Ml=setTimeout(()=>qt("notice").textContent="",2700)}try{Cn=JSON.parse(localStorage.getItem(Cl)||"[]").filter(i=>i&&i.build&&Object.hasOwn(F0,i.paint)&&Ae.every(t=>t.parts.some(e=>i.build[t.id]===e.id)))}catch{G0("Browser storage unavailable or unreadable.")}qt("count").textContent=Cn.length;function Rl(i){try{localStorage.setItem(Cl,JSON.stringify(i))}catch{return G0("Could not save. Check browser storage."),!1}return Cn=i,qt("count").textContent=Cn.length,!0}var Ki=qt("modal"),ji=qt("content");qt("close").onclick=()=>Ki.close();qt("assembly").onclick=()=>{ze=Ae[0],_i(),k0("Orbit")};qt("save").onclick=()=>{ji.innerHTML='<h2>Save build</h2><form><label>Build name<input required maxlength="36" autocomplete="off"></label><button class="primary">Save build</button></form>';let i=ji.querySelector("input");i.value=fn(Ae[0]).name+" "+String(Cn.length+1).padStart(2,"0"),ji.querySelector("form").onsubmit=t=>{t.preventDefault();let e=i.value.trim();if(!e){i.focus();return}Rl([{name:e,build:{...Xn},paint:gi},...Cn])&&(Ki.close(),G0("Saved to My builds"))},Ki.showModal(),i.select()};function Il(){ji.innerHTML="<h2>My builds</h2>",Cn.length||(ji.innerHTML+="<p>Save a build to keep its parts and accent color in this browser.</p>"),Cn.forEach((i,t)=>{let e=document.createElement("div");e.className="row",e.innerHTML='<div><strong></strong><small></small></div><button class="primary">Load</button><button title="Delete" aria-label="Delete">'+Qi("close")+"</button>",e.querySelector("strong").textContent=i.name,e.querySelector("small").textContent=i.build.core+" / "+i.paint,e.querySelector(".primary").onclick=()=>{Xn={...i.build},gi=i.paint,H0(),_i(),Ki.close(),G0("Build loaded")},e.lastChild.onclick=()=>{confirm("Delete "+i.name+"?")&&Rl(Cn.filter((n,s)=>s!==t))&&Il()},ji.append(e)}),Ki.open||Ki.showModal()}qt("library").onclick=Il;H0();k0("Orbit");_i();new ResizeObserver(()=>z0()).observe(xo);Al();})();
