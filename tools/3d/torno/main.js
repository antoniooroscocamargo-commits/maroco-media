import * as THREE from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import d1 from './d1.png';import d2 from './d2.png';import base from './base.jpg';import CL from './cl.js';
import T from './t.json';
const W=1080,H=1920;let sd=7;const R=()=>{sd=(sd*16807)%2147483647;return sd/2147483647};
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),ss=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)},mix=(a,b,k)=>a+(b-a)*k;
const cv=document.getElementById('c'),g=cv.getContext('2d');cv.width=W;cv.height=H;
const rd=new THREE.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:true});rd.setSize(W,H,false);rd.setPixelRatio(1);
rd.toneMapping=THREE.ACESFilmicToneMapping;rd.shadowMap.enabled=true;rd.shadowMap.type=THREE.PCFSoftShadowMap;
const env=new THREE.PMREMGenerator(rd).fromScene(new RoomEnvironment(),.04).texture;
function mk(o={}){const s=new THREE.Scene();s.environment=env;s.environmentIntensity=o.env??.5;
 const k=new THREE.DirectionalLight(o.key??0xfff1dc,o.ki??2.4);k.position.set(-4,8,7);k.castShadow=true;k.shadow.mapSize.set(1024,1024);const c=k.shadow.camera;c.left=c.bottom=-8;c.right=c.top=8;k.shadow.bias=-.0008;k.shadow.normalBias=.03;s.add(k);
 const r=new THREE.DirectionalLight(o.rim??0x35a7ff,o.ri??3);r.position.set(6,3,-6);s.add(r);
 const cam=new THREE.PerspectiveCamera(32,W/H,.1,100);return{s,cam}}
const M=(c,ro=.4,o={})=>new THREE.MeshPhysicalMaterial({color:c,roughness:ro,...o});
const add=(p,geo,m,x=0,y=0,z=0,sh=true)=>{const q=new THREE.Mesh(geo,m);q.position.set(x,y,z);q.castShadow=q.receiveShadow=sh;p.add(q);return q};
function molar(){const N=180,K=110,P=[],I=[];
 const hgt=(x,z)=>{let h=0;for(const[a,b,q]of[[-.48,.44,.40],[.46,.45,.37],[-.46,-.44,.38],[.47,-.43,.35]])h+=q*Math.exp(-((x-a)**2+(z-b)**2)/.17);
  h-=.13*Math.exp(-((z+.02*Math.sin(x*5))**2)/.006)*Math.exp(-(x*x)/.45);h-=.11*Math.exp(-((x-.03*Math.sin(z*6))**2)/.006)*Math.exp(-(z*z)/.5);h-=.12*Math.exp(-(x*x+z*z)/.12);return h};
 for(let j=0;j<=K;j++){const u=j/K;let r,y;
  if(u<.5){const q=u/.5;r=.80+.2*Math.sin(q*Math.PI*.5);y=-1+1.25*q}else{const q=(u-.5)/.5,a=q*Math.PI/2;const r0=.80+.2*Math.sin(Math.PI*.5);r=r0*Math.pow(Math.cos(a),.62);y=.25+.3*Math.pow(Math.sin(a),.75)}
  for(let i=0;i<N;i++){const t=i/N*2*Math.PI,c=Math.cos(t),s=Math.sin(t);let o=Math.pow(Math.abs(c)**3+Math.abs(s)**3,-1/3);
   const w=ss(.1,.55,u);o*=1-.07*w*Math.exp(-(((t-Math.PI/2)/.16)**2))-.06*w*Math.exp(-(((t-1.5*Math.PI)/.16)**2));
   const x=r*o*c*1.02,z=r*o*s*.93;P.push(x,y+hgt(x,z)*ss(.3,.75,u),z)}}
 for(let j=0;j<K;j++)for(let i=0;i<N;i++){const a=j*N+i,b=j*N+(i+1)%N,c=a+N,d=b+N;I.push(a,c,b,b,c,d)}
 const ge=new THREE.BufferGeometry();ge.setAttribute('position',new THREE.Float32BufferAttribute(P,3));ge.setIndex(I);ge.computeVertexNormals();return ge}
const mol=molar();
const zir=()=>M(0xf3eee2,.2,{clearcoat:.8,clearcoatRoughness:.12});
const steel=M(0xc9d2dc,.18,{metalness:1});

rd.localClippingEnabled=true;
const glowMat=(o={})=>{const m=new THREE.MeshPhysicalMaterial({color:o.c??0xc4c8ce,metalness:1,roughness:o.r??.36,side:2});const u={uL:{value:0},uW:{value:o.w??.28},uA:{value:o.ax??1},uK:{value:1}};
 m.onBeforeCompile=s=>{Object.assign(s.uniforms,u);s.vertexShader='varying vec3 vWp;\n'+s.vertexShader.replace('#include <project_vertex>','#include <project_vertex>\nvWp=(modelMatrix*vec4(transformed,1.)).xyz;');
 s.fragmentShader='varying vec3 vWp;uniform float uL,uW,uA,uK;\n'+s.fragmentShader.replace('#include <emissivemap_fragment>','#include <emissivemap_fragment>\nfloat dd=uL-(uA>.5?vWp.y:vWp.x);float gg=exp(-max(dd,0.)/uW)*uK;totalEmissiveRadiance+=vec3(4.,1.1,.16)*gg*gg+vec3(1.4,.25,.02)*gg;')};m.u=u;return m};
const beamM=new THREE.MeshBasicMaterial({color:0xff7a3a,transparent:true,opacity:.85,blending:THREE.AdditiveBlending,depthWrite:false}),beamG=new THREE.MeshBasicMaterial({color:0xff3a10,transparent:true,opacity:.22,blending:THREE.AdditiveBlending,depthWrite:false});
const gc=document.createElement('canvas');gc.width=gc.height=256;{const x=gc.getContext('2d'),q=x.createRadialGradient(128,128,0,128,128,128);q.addColorStop(0,'rgba(255,255,240,1)');q.addColorStop(.12,'rgba(255,220,140,1)');q.addColorStop(.35,'rgba(255,110,20,.45)');q.addColorStop(1,'rgba(255,60,0,0)');x.fillStyle=q;x.fillRect(0,0,256,256)}const gt=new THREE.CanvasTexture(gc);
class Laser{constructor(s,n=50){this.b=add(s,new THREE.CylinderGeometry(.022,.022,1,10),beamM,0,0,0,false);this.h=add(s,new THREE.CylinderGeometry(.09,.09,1,14),beamG,0,0,0,false);this.sp=new THREE.Sprite(new THREE.SpriteMaterial({map:gt,blending:THREE.AdditiveBlending,depthWrite:false,depthTest:false,transparent:true}));s.add(this.sp);this.l=new THREE.PointLight(0xff8a30,40,7);s.add(this.l);
  this.k=[...Array(n)].map(()=>({o:R(),a:R()*6.28,v:1+R()*2.6,u:1.6+R()*3.2,m:add(s,new THREE.SphereGeometry(.026,6,5),new THREE.MeshBasicMaterial({color:R()<.5?0xffd36b:0xff8a2a}),0,0,0,false)}))}
 set(t,pos,src=[0,11,-1],on=1,sc=1){const p=new THREE.Vector3(...pos(t)),q=new THREE.Vector3(...src),d=q.clone().sub(p);for(const m of[this.b,this.h]){m.visible=!!on;m.position.copy(p).addScaledVector(d,.5);m.scale.set(sc,d.length(),sc);m.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),d.clone().normalize())}
  this.sp.visible=!!on;this.sp.position.copy(p).addScaledVector(d.normalize(),.06);this.sp.scale.setScalar((1.5+.35*Math.sin(t*90))*sc);this.l.position.copy(p).y+=.35;this.l.intensity=on?26*sc:0;
  for(const k of this.k){const P=.45,c=(t/P+k.o),q2=(c%1)*P;const o=pos(t-q2);k.m.visible=!!on;k.m.position.set(o[0]+Math.cos(k.a)*k.v*q2*sc,o[1]+(k.u*q2-6*q2*q2)*sc,o[2]+Math.sin(k.a)*k.v*q2*sc);k.m.scale.setScalar((1-q2/P)*sc*1.2+.01)}}}
const mp=mol.attributes.position.array,NN=180;
function cont(y,th){const i=((Math.round(th/6.2832*NN)%NN)+NN)%NN;let r=[mp[i*3],mp[i*3+2]];for(let j=0;j<110;j++){const a=(j*NN+i)*3,b=((j+1)*NN+i)*3;if((mp[a+1]-y)*(mp[b+1]-y)<=0){const f=(y-mp[a+1])/((mp[b+1]-mp[a+1])||1);return[mix(mp[a],mp[b],f),mix(mp[a+2],mp[b+2],f)]}}return r}
const supG=(()=>{const g=new THREE.CylinderGeometry(.035,.05,.7,6);return g})();
function crown(p,m,x,z,s,ry=0){const o=new THREE.Group();o.position.set(x,0,z);o.scale.setScalar(s);o.rotation.y=ry;p.add(o);const c=add(o,mol,m,0,1.7,0);for(let i=0;i<30;i++){const a=i/30*6.283,[X,Z]=cont(-.98,a);add(o,supG,m,X*.96,.35,Z*.96)}for(let i=-2;i<=2;i++)for(let j=-2;j<=2;j++)if(i*i+j*j<5)add(o,supG,m,i*.28,.35,j*.28);return o}
const plate=(p,r=4.4)=>{const g=new THREE.Group();p.add(g);add(g,new THREE.CylinderGeometry(r,r,.55,120),M(0xaab2bc,.33,{metalness:1}),0,-.275,0);return g};
// ruido de polvo
const pn=document.createElement('canvas');pn.width=pn.height=1024;{const x=pn.getContext('2d');const d=x.createImageData(1024,1024);for(let i=0;i<d.data.length;i+=4){const v=112+R()*70+(R()<.04?55:0);d.data[i]=v;d.data[i+1]=v+3;d.data[i+2]=v+8;d.data[i+3]=255}x.putImageData(d,0,0)}
const ptx=new THREE.CanvasTexture(pn);ptx.colorSpace=THREE.SRGBColorSpace;ptx.wrapS=ptx.wrapT=THREE.RepeatWrapping;
const sph=new THREE.SphereGeometry(1,18,13);const pmat=new THREE.MeshStandardMaterial({color:0xb9c0c8,metalness:1,roughness:.3});const dm4=new THREE.Object3D();
const inst=(s,n,m=pmat)=>{const q=new THREE.InstancedMesh(sph,m,n);q.castShadow=q.receiveShadow=true;q.frustumCulled=false;s.add(q);return q};

const tex=u=>{const t=new THREE.Texture();t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;const i=new Image();i.src=u;t.image=i;t.p=i.decode().then(()=>t.needsUpdate=true);return t};
const D1=tex(d1),D1b=tex(d1),D2=tex(d2);
// A pieza que se despega
const A=mk({env:.55,ki:2});const am=glowMat({w:.2});const acl=new THREE.Plane(new THREE.Vector3(0,-1,0),0);am.clippingPlanes=[acl];
const aP=new THREE.Group();A.s.add(aP);aP.position.y=-2.2;add(aP,new THREE.CylinderGeometry(3.3,3.3,.6,120),M(0x8d95a6,.4,{metalness:1}),0,-.3,0);
{const c=add(aP,new THREE.CircleGeometry(3.28,120).rotateX(-Math.PI/2),new THREE.MeshStandardMaterial({map:D1,roughness:.55,metalness:.35,color:0xffffff}),0,.012,0)}
const stubs=[];for(let i=0;i<26;i++){const a=i/26*6.283,[x,z]=cont(-.98,a);stubs.push(add(aP,new THREE.CylinderGeometry(.045,.055,.16+R()*.14,7),steel,x*1.2,.09,z*1.2))}
const pv=new THREE.Group();aP.add(pv);pv.position.set(-1.1,0,0);const aC=crown(pv,am,1.1,0,1.25,.5);const aL=new Laser(A.s,70);
const deb=[...Array(60)].map(()=>({x:R()*2.3-.2,z:(R()-.5)*2,vx:(R()-.2)*3,vy:1+R()*3.4,vz:(R()-.5)*3,m:add(A.s,new THREE.BoxGeometry(.05,.05+R()*.12,.05),steel,0,0,0,false)}));
const BRK=1.45;window.BRK=BRK;
function sA(t,d){const k=mix(.5,.86,cl(t/BRK));const top=mix(.1,3.05,k)*1.25,L=-2.2+top;const br=t>BRK,q=Math.max(0,t-BRK);acl.constant=br?99:L;am.u.uL.value=L;am.u.uK.value=br?Math.exp(-q*3):1;
 if(br){acl.constant=99}const e=1-Math.exp(-q*3.2);const wob=br?.03*Math.sin(q*30)*Math.exp(-q*4):0;pv.rotation.z=.36*e+wob;pv.position.y=.3*e;pv.position.x=-1.1+.25*e;
 const pos=u=>{const a=u*13,yl=cl(top/1.25-1.7,-1,.72);const[x,z]=cont(yl,a),c=Math.cos(.5),s=Math.sin(.5);return[(x*c+z*s)*1.25,L,(-x*s+z*c)*1.25]};aL.set(t,pos,[.5,9,-1.5],br?0:1);
 deb.forEach(p=>{p.m.visible=br&&q<1.2;p.m.position.set(p.x+p.vx*q,Math.max(-2.15,-2.1+p.vy*q-5*q*q),p.z+p.vz*q);p.m.rotation.set(q*9,q*7,p.x*9)});
 const sh=br?Math.exp(-q*9)*.14:0;A.cam.position.set(Math.sin(t*70)*sh,3.3,mix(12.3,11,ss(0,d,t)));A.cam.lookAt(Math.sin(t*63)*sh,.0,0);return A}
// la pieza rota necesita cerrarse completa: el corte viaja con ella
// cortes
function Cut(h,bad){const S=mk({env:.5,ki:2.1}),X=2.75,Dz=3.4,o={S};const N=140;const xs=[...Array(N+1)].map((_,i)=>-X+2*X*i/N);
 const ext=(f0,f1,m,a=-X,b=X,z=-Dz,dep=Dz)=>{const s=new THREE.Shape(),q=xs.filter(x=>x>=a-1e-6&&x<=b+1e-6);s.moveTo(q[0],f0(q[0]));q.forEach(x=>s.lineTo(x,f0(x)));q.slice().reverse().forEach(x=>s.lineTo(x,f1(x)));return add(S.s,new THREE.ExtrudeGeometry(s,{depth:dep,bevelEnabled:false}),m,0,0,z)};
 o.g=new THREE.Group();S.s.add(o.g);
 ext(h,()=>-2.5,M(bad?0x3d4a66:0x466a9c,.42,{metalness:.55,clearcoat:.4}));
 const tp=[];for(let i=0;i<=N;i+=2)tp.push(new THREE.Vector3(xs[i],h(xs[i])+.01,.03));add(S.s,new THREE.TubeGeometry(new THREE.CatmullRomCurve3(tp),240,.035,8),new THREE.MeshBasicMaterial({color:bad?0xff4a3d:0x35b8ff}),0,0,0,false);
 o.cx=new THREE.Plane(new THREE.Vector3(-1,0,0),0);
 const pm=new THREE.MeshStandardMaterial({map:ptx.clone(),color:0xaeb7c4,roughness:.8,metalness:.2,clippingPlanes:[o.cx]});pm.map.repeat.set(.3,.3);pm.map.needsUpdate=true;ext(()=>-.01,x=>h(x),pm);
 const n=1500;o.I=inst(S.s,n);o.d=[];let gd=0;while(o.d.length<n&&gd++<9e4){const r=.05+R()*.045,x=(R()-.5)*2*(X-.06),top=R()<.42;const y=top?-.02:h(x)+r*.7+R()*Math.max(0,-h(x)-r*1.4);if(y<h(x))continue;o.d.push({x,y,z:top?-R()*Dz:.0,r})}
 o.gm=glowMat({w:.55,ax:0,r:.32});o.lx=new THREE.Plane(new THREE.Vector3(-1,0,0),0);o.gm.clippingPlanes=[o.lx];o.gm.side=2;const MD=bad?-.42:-.5;const fb=x=>Math.max(h(x)-.02,MD),SP=bad?.05:-X+.04;
 o.s1=ext(()=>.05,fb,o.gm,-X,SP,-Dz+.4,Dz-.33);o.s2=ext(()=>.05,fb,o.gm,SP,X,-Dz+.4,Dz-.33);
 o.t=new THREE.Group();o.t.position.set(SP+.1,0,0);S.s.add(o.t);S.s.remove(o.s2);o.s2.position.x=-SP-.1;o.t.add(o.s2);
 o.km=glowMat({w:.16});o.kp=new THREE.Plane(new THREE.Vector3(0,-1,0),0);o.km.clippingPlanes=[o.kp];o.c=crown(o.t,o.km,1.35-(SP+.1),-1.25,1.0,.1);o.c.position.y=.05;if(!bad){o.c2=crown(S.s,o.km,-1.4,-1.25,1.0,.1);o.c2.position.y=.05}
 o.b=new THREE.Group();S.s.add(o.b);add(o.b,new RoundedBoxGeometry(.7,.9,4,4,.1),M(0x1d2a40,.3,{metalness:.8}),0,.8,-1.7);add(o.b,new THREE.BoxGeometry(.14,.42,3.9),M(0xffc83d,.3,{metalness:.6}),0,.22,-1.7);
 o.L=new Laser(S.s,60);
 o.set=(t,{sw=null,lz=null,lzf,ck=0,tilt=0})=>{const sx=sw===null?9:mix(-X-.6,X+.7,sw);o.b.visible=sw!==null&&sw<1;o.b.position.x=sx;o.cx.constant=sx;const lx=lz===null?-9:lz>=1?99:mix(-X,X,lz);o.lx.constant=lx;o.gm.u.uL.value=lz>=1?99:lx;o.gm.u.uK.value=lz>=1?0:1;o.s1.visible=o.s2.visible=lz!==null;
  o.d.forEach((p,i)=>{const hid=p.x>sx-.05||(p.y>MD-.03&&p.x<lx);dm4.position.set(p.x,p.y,p.z+.01);dm4.scale.setScalar(hid?.0001:p.r);dm4.updateMatrix();o.I.setMatrixAt(i,dm4.matrix)});o.I.instanceMatrix.needsUpdate=true;
  const on=lz!==null&&lz>0&&lz<1;o.c.visible=ck>0;if(o.c2)o.c2.visible=ck>0;const top=.05+mix(0,2.9,ck);o.kp.constant=ck>=1?99:top;o.km.u.uL.value=top;o.km.u.uK.value=ck>=1?0:1;
  if(on)o.L.set(t,u=>[mix(-X,X,cl(lzf(u))),.05,-.25],[.4,10,-1.5],1,1.2);else if(ck>0&&ck<1)o.L.set(t,u=>{const a=u*14,yl=cl(top-1.75,-1,.7),[x,z]=cont(yl,a);return[1.35+x+.05,top,-1.25+z]},[1,11,-1.5],1);else o.L.set(t,()=>[0,0,0],[0,9,0],0);if(!on&&!(ck>0&&ck<1))o.L.k.forEach(k=>k.m.visible=false);
  o.t.rotation.z=tilt;o.t.position.y=tilt*.5};
 o.cam=(a,r,y,ly)=>{S.cam.position.set(Math.sin(a)*r,y,Math.cos(a)*r);S.cam.lookAt(0,ly,-.6)};return o}
const hb=x=>-.3-.55*ss(-1.2,2.4,x)-.09*Math.sin(x*5.1)+.16*Math.exp(-(((x+1.75)/.14)**2))+.13*Math.exp(-(((x+.75)/.1)**2))+.07*Math.sin(x*13)*.6;
const U=Cut(hb,true),Fl=Cut(()=>-.42,false);
function sU2(t,d){U.set(t,{sw:ss(.35,d*.72,t)});U.cam(.22-.05*t/d,mix(17.5,15.5,ss(0,d,t)),4.6,-.1);return U.S}
function sU3(t,d){const f=u=>u/(d*.8);const l=cl(f(t));U.set(t,{lz:Math.max(.001,l),lzf:f});U.cam(.14-.05*t/d,mix(14.6,13.2,ss(0,d,t)),3.4,-.25);return U.S}
function sU4(t,d){const q=Math.max(0,t-.35);const e=1-Math.exp(-q*2.6);U.set(t,{lz:1,ck:1,tilt:.38*e+.02*Math.sin(q*28)*Math.exp(-q*4)*(q>0)});U.cam(.1,16.6,4.2,.7);return U.S}
function sFl(t,d){const f=u=>(u-d*.33)/(d*.27);const l=f(t);const k=cl((t-d*.62)/(d*.3));Fl.set(t,{sw:l<0?ss(.05,d*.3,t):null,lz:l<=0?null:cl(l,.001,1),lzf:f,ck:k});Fl.cam(.2-.06*t/d,mix(16,17,ss(d*.5,d,t)),4.4,mix(-.1,.75,ss(d*.45,d*.8,t)));return Fl.S}
// torno
const TL=mk({env:.6,ki:2.2});const spn=new THREE.Group();TL.s.add(spn);
const cm=M(0xb9c1cb,.25,{metalness:1});add(spn,new THREE.CylinderGeometry(2.75,2.75,2.2,90).rotateX(Math.PI/2),cm,0,0,-2.0);add(spn,new THREE.CylinderGeometry(2.0,2.4,1.2,70).rotateX(Math.PI/2),M(0x5b6675,.35,{metalness:1}),0,0,-3.6);
for(let i=0;i<3;i++){const a=i*2.094+.4;const j=add(spn,new RoundedBoxGeometry(1.0,.9,1.35,4,.08),M(0x707b8b,.3,{metalness:1}),Math.cos(a)*2.55,Math.sin(a)*2.55,-.55);j.rotation.z=a;const h=add(spn,new THREE.CylinderGeometry(.2,.2,.08,24),M(0x10151d,.6),Math.cos(a+1.05)*2.77,Math.sin(a+1.05)*2.77,-2);h.rotation.z=a+1.05-Math.PI/2}
add(spn,new THREE.CylinderGeometry(2.3,2.3,.7,140).rotateX(Math.PI/2),M(0x9aa3b4,.3,{metalness:1}),0,0,-.36);
const cln=add(TL.s,new THREE.CircleGeometry(2.29,140),new THREE.MeshStandardMaterial({map:D2,roughness:.32,metalness:.55,color:0xffffff}),0,0,0);
D1b.repeat.set(1,1);const dty=add(spn,new THREE.CircleGeometry(1,140),new THREE.MeshStandardMaterial({map:D1b,roughness:.6,metalness:.3}),0,0,.05);const dt2=add(spn,new THREE.CylinderGeometry(1,1,.05,120,1,true).rotateX(Math.PI/2),M(0xff9a4a,.4,{metalness:.8,emissive:0xff6a10,emissiveIntensity:.5}),0,0,.025);
const tool=new THREE.Group();TL.s.add(tool);add(tool,new RoundedBoxGeometry(3.4,.55,.55,4,.06),M(0x2b3648,.35,{metalness:.9}),1.95,0,.5);const ins=add(tool,new THREE.CylinderGeometry(.3,.26,.16,3),M(0xffc83d,.25,{metalness:1}),.3,.3,.3);ins.rotation.y=Math.PI;add(tool,new RoundedBoxGeometry(1.7,1.7,1.7,4,.1),M(0x4b586b,.35,{metalness:.95}),3.6,-.1,.7);for(const[x,y]of[[3.1,.4],[4.1,.4]])add(tool,new THREE.CylinderGeometry(.17,.17,.5,6),steel,x,1.0,.7);
const chips=[...Array(46)].map(()=>{const m=add(TL.s,new THREE.TorusGeometry(.09+R()*.13,.022,6,18,2.5+R()*3),steel,0,0,0,false);return{m,o:R(),vx:(R()-.35)*2.6,vy:.5+R()*2.6,vz:1+R()*2.6,r:R()*9}});const tl=new THREE.PointLight(0xffb060,8,4);TL.s.add(tl);
function sT(t,d5,dt){const k=cl((t-.25)/(d5*1.04));const r=mix(2.29,.03,k);const cut=k>0&&k<1;spn.rotation.z=t*11;cln.rotation.z=.12*Math.sin(t*9)+t*.6;dty.visible=dt2.visible=k<.985;dty.scale.set(r,r,1);dt2.scale.set(r,r,1);const q=r/2.29;D1b.repeat.set(q,q);D1b.offset.set(.5-q/2,.5-q/2);
 const out=ss(d5*1.1,d5*1.1+.6,t);tool.position.set(r+.0+out*4.5,0,.08+out*.6);tl.position.set(r,0,.7);tl.intensity=cut?7:0;const P=.9;chips.forEach(c=>{const tt=t/P+c.o,u=(tt%1)*P,t0=t-u,k0=(t0-.25)/(d5*1.04);c.m.visible=k0>0&&k0<1;const r0=mix(2.29,.03,cl(k0));c.m.position.set(r0+c.vx*u,.1+c.vy*u-3.4*u*u,.35+c.vz*u);c.m.rotation.set(c.r+u*9,c.r*2+u*7,u*5)});
 const a=mix(.62,.18,ss(0,dt,t));const R0=mix(16.5,15,ss(0,dt,t));TL.cam.position.set(Math.sin(a)*R0,2.6,Math.cos(a)*R0);TL.cam.lookAt(mix(.35,0,ss(d5*.8,dt,t)),0,-.4);return TL}
const IM={base:null,d1:null,d2:null},FR={a:[],b:[]};const li=(u,f)=>{const i=new Image();i.src=u;return i.decode().then(()=>f(i))};
function win(i,p,z0=1,z1=1.05){const x=50,y=560,w=980,h=870;g.save();rr(x,y,w,h,44);g.save();g.clip();const s=Math.max(w/i.width,h/i.height)*mix(z0,z1,p);const W2=i.width*s,H2=i.height*s;g.drawImage(i,x+(w-W2)/2,y+(h-H2)*.35,W2,H2);g.restore();g.lineWidth=6;g.strokeStyle='#FFC83D';g.stroke();g.restore()}
function duo(t){const k=mix(-1,1,.5-.5*Math.cos(cl(t/1.5)*Math.PI))*1;const cx=540,cy=1010,r=440;const x=cx-r+2*r*ss(.15,1.3,t);const dr=(i)=>{g.beginPath();g.arc(cx,cy,r,0,7);g.clip();g.drawImage(i,cx-r,cy-r,2*r,2*r)};g.save();dr(IM.d1);g.restore();g.save();g.beginPath();g.rect(0,0,x,H);g.clip();dr(IM.d2);g.restore();if(t<1.35){const q=g.createLinearGradient(x-40,0,x+40,0);q.addColorStop(0,'rgba(255,200,61,0)');q.addColorStop(.5,'rgba(255,236,180,.95)');q.addColorStop(1,'rgba(255,200,61,0)');g.fillStyle=q;g.fillRect(x-40,cy-r-40,80,2*r+80)}}
// 2D
const BG={azul:['#1f6fd8','#0a2c74','#040c26'],horno:['#d4581a','#5a1c14','#12060e'],puerta:['#2c62b8','#122a63','#050c24'],boca:['#8a2436','#3c0f2a','#0d0618']};
const bk=[...Array(34)].map(()=>[R()*W,R()*H,3+R()*16,R()*6.28,R()]);
function bg(k,t){const c=BG[k],q=g.createRadialGradient(W/2,980,40,W/2,980,1250);q.addColorStop(0,c[0]);q.addColorStop(.42,c[1]);q.addColorStop(1,c[2]);g.fillStyle=q;g.fillRect(0,0,W,H);for(const[x,y,r,p,z]of bk){g.fillStyle=`rgba(255,255,255,${.03+.07*z})`;g.beginPath();g.arc(x+Math.sin(t*.5+p)*30,(y-t*25*(.4+z)+H*9)%H,r,0,7);g.fill()}}
function rr(x,y,w,h,r){g.beginPath();g.roundRect(x,y,w,h,r)}
function pill(x,y,big,small,k,col='#FFC83D'){if(k<=0)return;g.save();g.translate(x,y);const s=.7+.3*k;g.scale(s,s);g.globalAlpha=cl(k);g.font='800 66px Montserrat';const w1=g.measureText(big).width;g.font='600 34px Montserrat';const w=Math.max(w1,small?g.measureText(small).width:0)+72,h=small?150:108;g.fillStyle='rgba(4,14,40,.88)';rr(-w/2,-h/2,w,h,28);g.fill();g.lineWidth=5;g.strokeStyle=col;g.stroke();g.textAlign='center';g.fillStyle=col;g.font='800 66px Montserrat';g.fillText(big,0,small?6:23);if(small){g.fillStyle='#fff';g.font='600 34px Montserrat';g.fillText(small,0,52)}g.restore()}
const caps=[];T.slice(0,10).forEach((l,li)=>{const ws=l.c.split(' ');const tot=ws.reduce((a,w)=>a+w.length+1.5+(/[.,:?]$/.test(w)?2.5:0),0);let t=l.a,cur=[];const G2=[];ws.forEach((w,i)=>{const d=(w.length+1.5+(/[.,:?]$/.test(w)?2.5:0))/tot*(l.b-l.a);cur.push({w,a:t,b:t+d});t+=d;const n=cur.map(x=>x.w).join(' ').length,nx=ws[i+1];if(!nx||(/[.,:]$/.test(w)&&n>9)||n+(nx?.length??0)>27){G2.push(cur);cur=[]}});if(G2.length>1&&G2.at(-1).length===1&&G2.at(-2).length>2)G2.at(-1).unshift(G2.at(-2).pop());G2.forEach((c,i)=>caps.push({ws:c,a:c[0].a,b:G2[i+1]?G2[i+1][0].a:(T[li+1]?.a??99)-.03}))});
caps[0].a=0;
function cap(t){const c=caps.find(c=>t>=c.a&&t<c.b);if(!c)return;g.font='800 84px Montserrat';g.textAlign='left';g.lineJoin='round';const sp=g.measureText(' ').width;const lines=[[]];let w=0;for(const x of c.ws){const m=g.measureText(x.w).width;if(w+m>890){lines.push([]);w=0}lines.at(-1).push([x,m]);w+=m+sp}
 lines.forEach((l,i)=>{let x=W/2-(l.reduce((a,b)=>a+b[1]+sp,0)-sp)/2;const y=385+i*102;for(const[q,m]of l){if(t>=q.a-.04||c===caps[0]){const k=c===caps[0]?1:ss(q.a-.04,q.a+.1,t);g.globalAlpha=k;g.strokeStyle='rgba(3,8,28,.85)';g.lineWidth=18;const yy=y+(1-k)*22;g.strokeText(q.w,x,yy);g.fillStyle=t<q.b&&t>=q.a-.04?'#FFC83D':'#fff';g.fillText(q.w,x,yy);g.globalAlpha=1}x+=m+sp}})}
function arrow(x,y,dir,k){g.save();g.translate(x,y);g.scale(1,dir);g.globalAlpha=k;g.fillStyle='#FFC83D';g.strokeStyle='rgba(4,14,40,.9)';g.lineWidth=12;g.beginPath();g.moveTo(-26,-150);g.lineTo(26,-150);g.lineTo(26,-60);g.lineTo(70,-60);g.lineTo(0,20);g.lineTo(-70,-60);g.lineTo(-26,-60);g.closePath();g.stroke();g.fill();g.restore()}


const a=i=>T[i].a-.1;const END=T[10].a-.1;window.END=END;const c8=(a(8)+a(9))/2;const cuts=[1,2,3,4,5,7,8,9].map(a).concat([c8]).sort((x,y)=>x-y);
window.draw=t=>{let S=null,b='azul',f=null;const nota=()=>{g.font='600 27px Montserrat';g.textAlign='center';g.fillStyle='rgba(255,255,255,.72)';g.fillText('Esquema ilustrativo, no está a escala',W/2,1600)};
 if(t<a(1))S=sA(t,a(1));else if(t<a(2))f=()=>win(IM.base,(t-a(1))/3,1,1.1);else if(t<a(3))S=sU2(t-a(2),a(3)-a(2));else if(t<a(4))S=sU3(t-a(3),a(4)-a(3));else if(t<a(5))S=sU4(t-a(4),a(5)-a(4));else if(t<a(7))S=sT(t-a(5),a(6)-a(5),a(7)-a(5));else if(t<a(8))S=sFl(t-a(7),a(8)-a(7));
 else if(t<c8)f=()=>win(FR.a[Math.min(FR.a.length-1,Math.floor((t-a(8))*30))],0);else if(t<a(9))f=()=>win(FR.b[Math.min(FR.b.length-1,Math.floor((t-c8)*30))],0);else f=()=>duo(t-a(9));
 bg(b,t);if(S){rd.render(S.s,S.cam);g.drawImage(rd.domElement,0,0)}else f();
 const gg=g.createLinearGradient(0,0,0,640);gg.addColorStop(0,'rgba(3,8,28,.74)');gg.addColorStop(.7,'rgba(3,8,28,.3)');gg.addColorStop(1,'rgba(3,8,28,0)');g.fillStyle=gg;g.fillRect(0,0,W,640);
 const RED='#FF6A5A',P=(i,j,x,y,c,o=.4)=>{if(t>=a(i)&&t<(j<0?c8:a(j)))pill(W/2,1480,x,y,ss(a(i)+o,a(i)+o+.3,t),c)};
 if(t<a(1)&&t>BRK)pill(W/2,1480,'Impresión fallida','',ss(BRK+.1,BRK+.35,t),RED);
 P(1,2,'Base sin rectificar','restos de impresiones anteriores',RED,.3);P(2,3,'Capa dispareja','gruesa en un lado, delgada en el otro',RED,1.2);P(3,4,'Polvo sin fundir','justo encima de la base',RED,1.3);P(4,5,'Sin agarre','',RED,.45);
 P(5,6,'Rectificado','el torno retira restos y desniveles','#FFC83D',.4);P(6,7,'Base lisa y pareja','','#7FD4FF',.2);P(7,8,'Capa uniforme','la pieza se une bien a la base','#7FD4FF',.5);P(8,9,'Torno para tus bases','rectifica bases de impresión en metal','#FFC83D',.2);
 if((t>=a(2)&&t<a(5))||(t>=a(7)&&t<a(8)))nota();
 cap(t);const c=cuts.filter(x=>x<=t).at(-1);if(c!==undefined&&t-c<.2){g.fillStyle=`rgba(255,255,255,${.6*(1-(t-c)/.2)**2})`;g.fillRect(0,0,W,H)}
 return cv.toDataURL('image/jpeg',.92)};
window.ready=Promise.all([D1.p,D1b.p,D2.p,document.fonts.load('800 60px Montserrat'),document.fonts.load('600 30px Montserrat'),li(d1,i=>IM.d1=i),li(d2,i=>IM.d2=i),li(base,i=>IM.base=i),...CL.map(([k,u],n)=>li(u,i=>FR[k][k==='a'?n:n-CL.filter(q=>q[0]==='a').length]=i))]).then(()=>1);
