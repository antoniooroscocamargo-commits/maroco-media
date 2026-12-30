import * as THREE from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import frascos from './frascos.jpg';import placa from './placa.jpg';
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


// granos grandes que envejecen
const G0=mk({env:.75,ki:2.4});const gN=[];const noiseGeo=(sd,am)=>{const g=new THREE.SphereGeometry(1,72,48),p=g.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i),z=p.getZ(i);const n=Math.sin(x*2.3+sd)*Math.cos(y*2.7+sd*2)+.6*Math.sin(z*4.1+sd*3+x*2)+.3*Math.sin(y*8+sd+z*6);const s=1+am*n;p.setXYZ(i,x*s,y*s,z*s)}g.computeVertexNormals();return g};
const nM=()=>new THREE.MeshPhysicalMaterial({color:0xd4dae1,metalness:1,roughness:.2});
[[0,.1,.3,1.5],[-2.15,-.95,-.4,1.02],[2.05,-1.0,-.2,1.08],[-1.75,1.75,-1.1,.95],[1.85,1.7,-1.0,1.0],[.05,-2.2,.1,.95],[0,2.75,-1.9,.95],[-3.2,.7,-2.3,1],[3.2,.5,-2.3,1],[-1.9,-3.0,-1.2,.9],[2.0,-3.1,-1.2,.95]].forEach(([x,y,z,r],i)=>{const o=new THREE.Group();o.position.set(x,y,z);G0.s.add(o);const a=nM(),b=new THREE.MeshPhysicalMaterial({color:0x7a5c48,metalness:.75,roughness:.62});const c=add(o,new THREE.SphereGeometry(r,64,44),a);const d=add(o,noiseGeo(i*3.7+1,.075),b);const sat=[...Array(9)].map((_,k)=>{const u=R()*6.28,v=Math.acos(2*R()-1),q=.14+R()*.26;const dir=[Math.sin(v)*Math.cos(u),Math.cos(v),Math.abs(Math.sin(v)*Math.sin(u))*.8+.25];const m=add(o,new THREE.SphereGeometry(1,22,16),b);m.position.set(dir[0]*r*.98,dir[1]*r*.98,dir[2]*r*.95);m.userData={q:q*r,k:R()};return m});gN.push({o,c,d,r,a,b,sat,x,y,z,i})});
const oxM=M(0x2f9bff,.2,{clearcoat:1,emissive:0x0a3a8a,emissiveIntensity:.5});const oxs=[...Array(26)].map((_,i)=>{const g=new THREE.Group();G0.s.add(g);add(g,new THREE.SphereGeometry(.15,20,14),oxM,-.11,0,0,false);add(g,new THREE.SphereGeometry(.15,20,14),oxM,.11,0,0,false);const u=R()*6.28,t=gN[i%7],v=(R()-.5)*2;return{g,t,u,v,d:R()*1.5,s:5+R()*3}});
function aged(t,k,ox,cam){gN.forEach(n=>{const q=cl(k*1.35-n.i*.03);n.c.visible=q<.999;n.d.visible=q>.02;n.d.scale.setScalar(n.r*mix(.9,1.02,ss(0,.7,q)));n.c.scale.setScalar(mix(1,.86,ss(.25,1,q)));n.b.color.setRGB(mix(.66,.24,q),mix(.69,.13,q),mix(.74,.075,q));n.b.roughness=mix(.2,.55,q);n.b.metalness=mix(1,.8,q);n.a.color.setRGB(mix(.68,.4,q),mix(.71,.33,q),mix(.76,.28,q));n.a.roughness=mix(.2,.55,q);n.sat.forEach(s=>s.scale.setScalar(Math.max(.0001,s.userData.q*ss(s.userData.k*.6,s.userData.k*.6+.4,q))));n.o.rotation.y=.25*Math.sin(t*.7+n.i);n.o.rotation.x=.12*Math.sin(t*.9+n.i*2)});
 oxs.forEach(o=>{o.g.visible=ox;if(!ox)return;const f=cl((t-o.d)/1.5);const e=1-(1-f)**2;const r=mix(o.s+o.t.r,o.t.r*1.03,e);const c=Math.sqrt(1-o.v*o.v*.7);o.g.position.set(o.t.x+Math.cos(o.u)*r*c,o.t.y+Math.sin(o.u)*r*c,o.t.z+r*.55);o.g.rotation.z=t*2*(1-e)+o.u;o.g.scale.setScalar(f>=1?Math.max(.0001,1-ss(o.d+1.5,o.d+2.2,t)*.35):1)});
 G0.cam.position.set(...cam);G0.cam.lookAt(0,-.2,-.6);return G0}
function sH(t,d){return aged(t,ss(1.05,d*.92,t),false,[Math.sin(t*.35-.3)*2.2,.7,mix(16.5,14.6,ss(0,d,t))])}
function sOx(t,d){return aged(t,ss(.25,d*.75,t),true,[1.4-t*.35,.9,mix(15.6,13.4,ss(0,d,t))])}
// F macro fusion
const F=mk({env:.5,ki:1.7});const fI=inst(F.s,1500),fd=[];for(let i=0;i<1500;i++){const r=.13+R()*.13;fd.push({x:(R()-.5)*13,z:(R()-.5)*13,y:-r*.4+R()*.16,r,a:R()*6.28})}
add(F.s,new THREE.PlaneGeometry(40,40).rotateX(-Math.PI/2),new THREE.MeshStandardMaterial({color:0x2a313b,metalness:.5,roughness:.7}),0,-.25,0);
const tm=glowMat({w:1.5,ax:0,r:.3});const tcl=new THREE.Plane(new THREE.Vector3(-1,0,0),0);tm.clippingPlanes=[tcl];
{const g3=new THREE.PlaneGeometry(14,1.7,420,40).rotateX(-Math.PI/2),p=g3.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i),z=p.getZ(i)/.85;p.setY(i,-.12+.42*Math.sqrt(Math.max(0,1-z*z))+.028*Math.sin(x*11+z*z*7)*(1-z*z))}g3.computeVertexNormals();for(const z of[0,1.45,2.9])add(F.s,g3,z?(()=>{const q=tm.clone();q.onBeforeCompile=()=>{};q.clippingPlanes=[];return q})():tm,0,0,z)}
const fL=new Laser(F.s,80);
function sF(t,d){const tx=q=>mix(-4.6,3.4,q/d);const x=tx(t);tcl.constant=x;tm.u.uL.value=x;fd.forEach((p,i)=>{const z=p.z;let s=p.r,X=p.x,Y=p.y;const on=(z>.72&&z<3.75)||(Math.abs(z)<=.78&&p.x<x-.05);if(on)s=.0001;else if(Math.abs(z)<1.1&&Math.abs(p.x-x)<.8){const k=1-Math.abs(p.x-x)/.8;X+=.05*Math.sin(t*60+p.a)*k;Y+=.12*k*Math.abs(Math.sin(t*40+p.a))}dm4.position.set(X,Y,z);dm4.scale.setScalar(s);dm4.updateMatrix();fI.setMatrixAt(i,dm4.matrix)});fI.instanceMatrix.needsUpdate=true;fL.set(t,q=>[tx(q),.3,0],[1.5,12,-3],1,1.9);F.cam.position.set(x*.35-1.2,5.6,8.8);F.cam.lookAt(x*.35,-.1,.2);return F}

// salpicaduras grandes
const spM=()=>new THREE.MeshStandardMaterial({color:0x6b4a38,roughness:.55,metalness:.7,emissive:0xff6a10});const drops=[...Array(34)].map((_,i)=>({t0:.15+i*.1+R()*.08,a:R()*6.28,v:.8+R()*2.1,u:3+R()*2,r:.13+R()*.2,m:add(F.s,noiseGeo(i*2.1,.12),spM(),0,-9,0)}));const sF0=sF;
function sSp(t,d){sF0(t,d*1.12);const tx=q=>mix(-4.6,3.4,q/(d*1.12));drops.forEach(p=>{const q=t-p.t0;p.m.visible=q>0;if(q<=0)return;const T0=(p.u+Math.sqrt(p.u*p.u+4*4.9*.1))/9.8;const f=Math.min(q,T0);let z=Math.sin(p.a)*p.v*f*1.5;p.m.position.set(tx(p.t0)+Math.cos(p.a)*p.v*f,.3+p.u*f-4.9*f*f,z);if(q>=T0)p.m.position.y=.12;p.m.scale.setScalar(p.r);p.m.rotation.set(f*6+p.a,f*5,0);p.m.material.emissiveIntensity=3.2*Math.exp(-q*1.5)});F.cam.position.set(tx(t)*.3-.8,6.6,11.2);F.cam.lookAt(tx(t)*.3,.2,.2);return F}
// cortes
function Cut(h,bad){const S=mk({env:.5,ki:2.1}),X=2.75,Dz=3.4,o={S};const N=140;const xs=[...Array(N+1)].map((_,i)=>-X+2*X*i/N);
 const ext=(f0,f1,m,a=-X,b=X,z=-Dz,dep=Dz)=>{const s=new THREE.Shape(),q=xs.filter(x=>x>=a-1e-6&&x<=b+1e-6);s.moveTo(q[0],f0(q[0]));q.forEach(x=>s.lineTo(x,f0(x)));q.slice().reverse().forEach(x=>s.lineTo(x,f1(x)));return add(S.s,new THREE.ExtrudeGeometry(s,{depth:dep,bevelEnabled:false}),m,0,0,z)};
 o.g=new THREE.Group();S.s.add(o.g);
 ext(h,()=>-2.5,M(bad?0x3d4a66:0x466a9c,.42,{metalness:.55,clearcoat:.4}));
 const tp=[];for(let i=0;i<=N;i+=2)tp.push(new THREE.Vector3(xs[i],h(xs[i])+.01,.03));add(S.s,new THREE.TubeGeometry(new THREE.CatmullRomCurve3(tp),240,.035,8),new THREE.MeshBasicMaterial({color:bad?0xff4a3d:0x35b8ff}),0,0,0,false);
 o.cx=new THREE.Plane(new THREE.Vector3(-1,0,0),0);
 const pm=new THREE.MeshStandardMaterial({map:ptx.clone(),color:0xaeb7c4,roughness:.8,metalness:.2,clippingPlanes:[o.cx]});pm.map.repeat.set(.3,.3);pm.map.needsUpdate=true;ext(()=>-.01,x=>h(x),pm);
 const n=1500;o.I=inst(S.s,n);o.d=[];let gd=0;while(o.d.length<n&&gd++<9e4){const r=.05+R()*.045,x=(R()-.5)*2*(X-.06),top=R()<.42;const y=top?-.02:h(x)+r*.7+R()*Math.max(0,-h(x)-r*1.4);if(y<h(x))continue;o.d.push({x,y,z:top?-R()*Dz:.0,r})}
 o.gm=glowMat({w:.55,ax:0,r:.32});o.lx=new THREE.Plane(new THREE.Vector3(-1,0,0),0);o.gm.clippingPlanes=[o.lx];o.gm.side=2;const MD=bad?-.42:-.5;const fb=x=>Math.max(h(x)-.02,MD),SP=bad===true?.05:-X+.04;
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

const Fl=Cut(()=>-.42,false),Bd=Cut(()=>-.44,2);
// capa con grumos
const lum=[...Array(17)].map((_,i)=>{const x=-2.45+i*.305+(R()-.5)*.1,fr=i%2===0;return{x,m:add(Bd.S.s,noiseGeo(i*1.9+5,.15),new THREE.MeshStandardMaterial({color:0x7a5442,roughness:.6,metalness:.6})),y:-.2+R()*.27,z:fr?.02:-.4-R()*2.4,r:.13+R()*.13}});
const pores=[...Array(15)].map((_,i)=>{const x=-2.35+i*.335+(R()-.5)*.12;const m=add(Bd.S.s,new THREE.CircleGeometry(1,22),new THREE.MeshBasicMaterial({color:0x050a18}),x,-.1-R()*.23,.085,false);m.scale.set(.05+R()*.075,.04+R()*.05,1);const t=add(Bd.S.s,new THREE.CircleGeometry(1,20).rotateX(-Math.PI/2),new THREE.MeshBasicMaterial({color:0x101a30}),x+.1,.058,-.5-R()*2,false);t.scale.set(.06+R()*.11,1,.05+R()*.08);return{x,m,t}});
function sBad(t,d){const f=u=>(u-d*.42)/(d*.4);const l=f(t),sw=l<0?ss(.05,d*.38,t):null;Bd.set(t,{sw,lz:l<=0?null:cl(l,.001,1),lzf:f});const sx=sw===null?9:mix(-3.35,3.45,sw),lx=l<=0?-9:l>=1?99:mix(-2.75,2.75,l);lum.forEach(p=>{p.m.visible=p.x<sx-.1&&p.x>lx;p.m.position.set(p.x,p.y,p.z);p.m.scale.setScalar(p.r)});pores.forEach(p=>{p.m.visible=p.t.visible=p.x<lx-.12});Bd.cam(.2-.06*t/d,mix(16.4,13.6,ss(d*.3,d,t)),4.4,-.2);return Bd.S}
function sGood(t,d){const f=u=>(u-d*.36)/(d*.3);const l=f(t),k=cl((t-d*.68)/(d*.3));Fl.set(t,{sw:l<0?ss(.02,d*.34,t):null,lz:l<=0?null:cl(l,.001,1),lzf:f,ck:k});Fl.cam(.2-.06*t/d,mix(16,17,ss(d*.5,d,t)),4.4,mix(-.1,.75,ss(d*.45,d*.85,t)));return Fl.S}
// tamiz y reposicion
const Z=mk({env:.6,ki:2.3});const sv=new THREE.Group();Z.s.add(sv);add(sv,new THREE.CylinderGeometry(2.45,2.45,1.0,90,1,true),M(0xc3ccd6,.22,{metalness:1,side:2}),0,.5,0);add(sv,new THREE.TorusGeometry(2.45,.09,14,100).rotateX(Math.PI/2),M(0xffc83d,.25,{metalness:1}),0,1,0);add(sv,new THREE.TorusGeometry(2.45,.09,14,100).rotateX(Math.PI/2),M(0xffc83d,.25,{metalness:1}),0,0,0);
{const wm=M(0xd6dde5,.3,{metalness:1});for(let i=-9;i<=9;i++){const u=i*.25,l=2*Math.sqrt(2.42**2-u*u);const a=add(sv,new THREE.CylinderGeometry(.022,.022,l,6).rotateX(Math.PI/2),wm,u,.05,0);add(sv,new THREE.CylinderGeometry(.022,.022,l,6).rotateZ(Math.PI/2),wm,0,.05,u)}}
const zl=[...Array(26)].map((_,i)=>{const a=R()*6.28,r=Math.sqrt(R())*2.05;return{x:Math.cos(a)*r,z:Math.sin(a)*r,r:.17+R()*.14,p:R()*6,m:add(sv,noiseGeo(i*2.9+3,.16),new THREE.MeshStandardMaterial({color:0x8a5a42,roughness:.6,metalness:.6}))}});
const zn=1500,zI=inst(Z.s,zn),zd=[...Array(zn)].map(()=>{const a=R()*6.283,r=Math.sqrt(R())*2.2;return{x:Math.cos(a)*r,z:Math.sin(a)*r,o:R(),r:.05+R()*.035,pr:Math.pow(R(),.75)}});
const pan=add(Z.s,new THREE.CylinderGeometry(2.75,2.55,.8,90,1,true),M(0x2b3a55,.35,{metalness:.8,side:2}),0,-3.0,0);add(Z.s,new THREE.CylinderGeometry(2.55,2.55,.1,90),M(0x2b3a55,.4,{metalness:.8}),0,-3.4,0);
function pile(i,p,h,t,y0){const a=i*2.39996,r=2.45*Math.sqrt(p.pr);return[Math.cos(a)*r,y0+h*(1-r*r/8.5)-p.o*.12,Math.sin(a)*r]}
const put=(I,i,x,y,z,s)=>{dm4.position.set(x,y,z);dm4.scale.setScalar(Math.max(s,.0001));dm4.updateMatrix();I.setMatrixAt(i,dm4.matrix)};
const jar=new THREE.Group();Z.s.add(jar);{const wh=M(0xf4f6f9,.35,{clearcoat:.4});add(jar,new RoundedBoxGeometry(1.75,2.9,1.45,6,.16),wh,0,-1.75,0);add(jar,new THREE.CylinderGeometry(.5,.72,.5,50),wh,0,-.15,0);add(jar,new THREE.CylinderGeometry(.46,.46,.02,40),new THREE.MeshBasicMaterial({color:0x223}),0,.11,0);const c=document.createElement('canvas');c.width=512;c.height=512;const x=c.getContext('2d');x.fillStyle='#0b2a6b';x.fillRect(0,0,512,512);x.fillStyle='#FFC83D';x.fillRect(0,0,512,16);x.fillRect(0,496,512,16);x.textAlign='center';x.fillStyle='#fff';x.font='800 92px Montserrat';jar.lbl=()=>{x.font='800 92px Montserrat';x.fillStyle='#fff';x.fillText('POLVO',256,170);x.fillStyle='#FFC83D';x.font='800 118px Montserrat';x.fillText('Cro-Co',256,300);x.fillStyle='#fff';x.font='600 54px Montserrat';x.fillText('15–45 µm',256,405);tx.needsUpdate=true};const tx=new THREE.CanvasTexture(c);tx.colorSpace=THREE.SRGBColorSpace;const lb=add(jar,new THREE.PlaneGeometry(1.45,1.45),new THREE.MeshBasicMaterial({map:tx}),0,-1.75,.735,false)}
const strN=520,sI=inst(Z.s,strN),sd2=[...Array(strN)].map(()=>({o:R(),a:R()*6.28,q:Math.sqrt(R())*.24,r:.05+R()*.035}));
function sTz(t,d){jar.visible=sI.visible=false;sv.visible=true;const vb=.07*Math.sin(t*46);sv.position.set(vb,1.0,.05*Math.cos(t*41));zl.forEach(p=>{const j=Math.abs(Math.sin(t*13+p.p))*.2;p.m.position.set(p.x+vb*.5,.05+p.r+j,p.z);p.m.scale.setScalar(p.r);p.m.rotation.set(t*3+p.p,p.p+t*2,0)});const h=mix(.15,.55,cl(t/d));zd.forEach((p,i)=>{if(i<620){const u=((t/.62+p.o)%1)*.62;const y=1.0-8*u*u-.4*u;put(zI,i,p.x+vb*.4,y,p.z,y<-3.05?0:p.r)}else{const q=pile(i,p,h,t,-3.3);put(zI,i,...q,p.r*1.3)}});zI.instanceMatrix.needsUpdate=true;const a=.3-.12*t;Z.cam.position.set(Math.sin(a)*15.5,5.6,Math.cos(a)*15.5);Z.cam.lookAt(0,-.9,0);return Z}
function sRp(t,d){sv.visible=false;jar.visible=sI.visible=true;const k=ss(0,.45,t);jar.position.set(mix(2.2,.35,k),mix(3.0,1.15,k),0);jar.rotation.z=mix(.2,1.9,k);const mx=jar.position.x-Math.sin(jar.rotation.z)*.15,my=jar.position.y+Math.cos(jar.rotation.z)*.15;const h=mix(.5,1.25,ss(.4,d,t));zd.forEach((p,i)=>{const q=pile(i,p,h,t,-3.3);put(zI,i,...q,p.r*1.35)});zI.instanceMatrix.needsUpdate=true;sd2.forEach((p,i)=>{const P=.95,u=((t/P+p.o)%1)*P,born=t-u;const x=mx-.75*u+Math.cos(p.a)*p.q,y=my-.2*u-6.2*u*u,z=Math.sin(p.a)*p.q;put(sI,i,x,y,z,born<.36||y<-3.1+h*.8?0:p.r)});sI.instanceMatrix.needsUpdate=true;const a=.16-.1*t;Z.cam.position.set(Math.sin(a)*17,3.6,Math.cos(a)*17);Z.cam.lookAt(0,-.2,0);return Z}
const IM={};const li=(u,f)=>{const i=new Image();i.src=u;return i.decode().then(()=>f(i))};
function win(i,p,z0=1,z1=1.05){const x=50,y=560,w=980,h=870;g.save();rr(x,y,w,h,44);g.save();g.clip();const s=Math.max(w/i.width,h/i.height)*mix(z0,z1,p);const W2=i.width*s,H2=i.height*s;g.drawImage(i,x+(w-W2)/2,y+(h-H2)*.35,W2,H2);g.restore();g.lineWidth=6;g.strokeStyle='#FFC83D';g.stroke();g.restore()}
// 2D
const BG={azul:['#1f6fd8','#0a2c74','#040c26'],horno:['#d4581a','#5a1c14','#12060e'],puerta:['#2c62b8','#122a63','#050c24'],boca:['#8a2436','#3c0f2a','#0d0618']};
const bk=[...Array(34)].map(()=>[R()*W,R()*H,3+R()*16,R()*6.28,R()]);
function bg(k,t){const c=BG[k],q=g.createRadialGradient(W/2,980,40,W/2,980,1250);q.addColorStop(0,c[0]);q.addColorStop(.42,c[1]);q.addColorStop(1,c[2]);g.fillStyle=q;g.fillRect(0,0,W,H);for(const[x,y,r,p,z]of bk){g.fillStyle=`rgba(255,255,255,${.03+.07*z})`;g.beginPath();g.arc(x+Math.sin(t*.5+p)*30,(y-t*25*(.4+z)+H*9)%H,r,0,7);g.fill()}}
function rr(x,y,w,h,r){g.beginPath();g.roundRect(x,y,w,h,r)}
function pill(x,y,big,small,k,col='#FFC83D'){if(k<=0)return;g.save();g.translate(x,y);const s=.7+.3*k;g.scale(s,s);g.globalAlpha=cl(k);g.font='800 66px Montserrat';const w1=g.measureText(big).width;g.font='600 34px Montserrat';const w=Math.max(w1,small?g.measureText(small).width:0)+72,h=small?150:108;g.fillStyle='rgba(4,14,40,.88)';rr(-w/2,-h/2,w,h,28);g.fill();g.lineWidth=5;g.strokeStyle=col;g.stroke();g.textAlign='center';g.fillStyle=col;g.font='800 66px Montserrat';g.fillText(big,0,small?6:23);if(small){g.fillStyle='#fff';g.font='600 34px Montserrat';g.fillText(small,0,52)}g.restore()}
const caps=[];T.slice(0,9).forEach((l,li)=>{const ws=l.c.split(' ');const tot=ws.reduce((a,w)=>a+w.length+1.5+(/[.,:?]$/.test(w)?2.5:0),0);let t=l.a,cur=[];const G2=[];ws.forEach((w,i)=>{const d=(w.length+1.5+(/[.,:?]$/.test(w)?2.5:0))/tot*(l.b-l.a);cur.push({w,a:t,b:t+d});t+=d;const n=cur.map(x=>x.w).join(' ').length,nx=ws[i+1];if(!nx||(/[.,:]$/.test(w)&&n>9)||n+(nx?.length??0)>27){G2.push(cur);cur=[]}});if(G2.length>1&&G2.at(-1).length===1&&G2.at(-2).length>2)G2.at(-1).unshift(G2.at(-2).pop());G2.forEach((c,i)=>caps.push({ws:c,a:c[0].a,b:G2[i+1]?G2[i+1][0].a:(T[li+1]?.a??99)-.03}))});
caps[0].a=0;
function cap(t){const c=caps.find(c=>t>=c.a&&t<c.b);if(!c)return;g.font='800 84px Montserrat';g.textAlign='left';g.lineJoin='round';const sp=g.measureText(' ').width;const lines=[[]];let w=0;for(const x of c.ws){const m=g.measureText(x.w).width;if(w+m>890){lines.push([]);w=0}lines.at(-1).push([x,m]);w+=m+sp}
 lines.forEach((l,i)=>{let x=W/2-(l.reduce((a,b)=>a+b[1]+sp,0)-sp)/2;const y=385+i*102;for(const[q,m]of l){if(t>=q.a-.04||c===caps[0]){const k=c===caps[0]?1:ss(q.a-.04,q.a+.1,t);g.globalAlpha=k;g.strokeStyle='rgba(3,8,28,.85)';g.lineWidth=18;const yy=y+(1-k)*22;g.strokeText(q.w,x,yy);g.fillStyle=t<q.b&&t>=q.a-.04?'#FFC83D':'#fff';g.fillText(q.w,x,yy);g.globalAlpha=1}x+=m+sp}})}
function arrow(x,y,dir,k){g.save();g.translate(x,y);g.scale(1,dir);g.globalAlpha=k;g.fillStyle='#FFC83D';g.strokeStyle='rgba(4,14,40,.9)';g.lineWidth=12;g.beginPath();g.moveTo(-26,-150);g.lineTo(26,-150);g.lineTo(26,-60);g.lineTo(70,-60);g.lineTo(0,20);g.lineTo(-70,-60);g.lineTo(-26,-60);g.closePath();g.stroke();g.fill();g.restore()}



const a=i=>T[i].a-.1;const END=T[9].a-.1;window.END=END;const cuts=[1,2,3,4,5,6,7,8].map(a);
window.draw=t=>{let S=null,b='azul',f=null;const D=i=>a(i+1)-a(i);
 if(t<a(1))S=sH(t,a(1));else if(t<a(2)){S=sSp(t-a(1),D(1));b='horno'}else if(t<a(3))S=sOx(t-a(2),D(2));else if(t<a(4))S=sBad(t-a(3),D(3));else if(t<a(5))S=sTz(t-a(4),D(4));else if(t<a(6))S=sRp(t-a(5),D(5));else if(t<a(7))S=sGood(t-a(6),D(6));
 else if(t<a(8))f=()=>win(IM.f,(t-a(7))/D(7),1,1.1);else f=()=>win(IM.p,(t-a(8))/D(8),1,1.1);
 bg(b,t);if(S){rd.render(S.s,S.cam);g.drawImage(rd.domElement,0,0)}else f();
 const gg=g.createLinearGradient(0,0,0,640);gg.addColorStop(0,'rgba(3,8,28,.74)');gg.addColorStop(.7,'rgba(3,8,28,.3)');gg.addColorStop(1,'rgba(3,8,28,0)');g.fillStyle=gg;g.fillRect(0,0,W,640);
 const RED='#FF6A5A',CY='#7FD4FF',P=(i,j,x,y,c,o=.4)=>{if(t>=a(i)&&t<a(j))pill(W/2,1480,x,y,ss(a(i)+o,a(i)+o+.3,t),c)};
 if(t<a(1)){if(t<1.75)pill(W/2,1480,'Polvo nuevo','',1,CY);else pill(W/2,1480,'Polvo muy usado','',ss(1.75,2,t),RED)}
 P(1,2,'Salpicaduras','gotas de metal que caen al polvo','#FF9A3D',.5);P(2,3,'Grumos y oxígeno','se acumulan con cada uso',RED,.6);P(3,4,'Capa dispareja','puede dejar poros en la pieza',RED,.8);P(4,5,'Tamizar','retira los grumos','#FFC83D',.2);P(5,6,'Reponer','con polvo nuevo','#FFC83D',.25);P(6,7,'Capa pareja','grano uniforme, capa uniforme',CY,.3);P(7,8,'Polvo Cro-Co','15–45 µm · 5 kg y 10 kg','#FFC83D',.2);P(8,9,'Compatible','con impresoras SLM dentales','#FFC83D',.2);
 if(t<a(7)){g.font='600 27px Montserrat';g.textAlign='center';g.fillStyle='rgba(255,255,255,.72)';g.fillText('Esquema ilustrativo, no está a escala',W/2,1600)}
 cap(t);const c=cuts.filter(x=>x<=t).at(-1);if(c!==undefined&&t-c<.2){g.fillStyle=`rgba(255,255,255,${.6*(1-(t-c)/.2)**2})`;g.fillRect(0,0,W,H)}
 return cv.toDataURL('image/jpeg',.92)};
window.ready=Promise.all([document.fonts.load('800 60px Montserrat'),document.fonts.load('600 30px Montserrat'),li(frascos,i=>IM.f=i),li(placa,i=>IM.p=i)]).then(()=>{jar.lbl();return 1});
