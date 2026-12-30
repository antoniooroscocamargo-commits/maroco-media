import * as THREE from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import f1 from './f1.jpg';import f2 from './f2.jpg';import f3 from './f3.jpg';import mc from './mach.png';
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
// A
const A=mk({env:.55,ki:2});const am=glowMat({w:.22});const aP=plate(A.s,2.7);aP.position.y=-2.2;const aC=crown(aP,am,0,0,1.25);const acl=new THREE.Plane(new THREE.Vector3(0,-1,0),0);am.clippingPlanes=[acl];const aL=new Laser(A.s,70);
function sA(t){const k=.12+.88*Math.pow(ss(-.4,2.35,t),1);const top=mix(.1,3.05,k)*1.25;const L=-2.2+top;acl.constant=L;am.u.uL.value=L;am.u.uK.value=1-ss(2.3,2.9,t);const rot=.5+t*.45;aC.rotation.y=rot;
 const pos=q=>{const a=q*13;const yl=cl(top/1.25-1.7,-1,.72);const[x,z]=cont(yl,a);const c=Math.cos(rot),s=Math.sin(rot);return[(x*c+z*s)*1.25,L,(-x*s+z*c)*1.25]};aL.set(t,pos,[.4,9,-1.5],t<2.45?1:0);
 A.cam.position.set(0,3.1,mix(11.6,9.9,ss(0,3,t)));A.cam.lookAt(0,.05,0);return A}
// B polvo macro
const B=mk({env:.7,ki:2.6});const sph=new THREE.SphereGeometry(1,18,13);const pmat=new THREE.MeshStandardMaterial({color:0xb9c0c8,metalness:1,roughness:.3});const dm4=new THREE.Object3D();
const inst=(s,n,m=pmat)=>{const q=new THREE.InstancedMesh(sph,m,n);q.castShadow=q.receiveShadow=true;q.frustumCulled=false;s.add(q);return q};
const bn=1100,bI=inst(B.s,bn),bd=[...Array(bn)].map((_,i)=>{const r=.16+R()*.2;const h=R();return{x:(R()-.5)*11,z:(R()-.5)*14-1,y:-1.2+r*.6+h*.35,r,f:i>820,o:R()}});add(B.s,new THREE.PlaneGeometry(40,40).rotateX(-Math.PI/2),new THREE.MeshStandardMaterial({map:ptx,color:0x59626e,metalness:.6,roughness:.6}),0,-1.25,0);
function sB(t){bd.forEach((d,i)=>{let y=d.y;if(d.f){const q=t-d.o*2.6;y=q<0?9:Math.max(d.y+.25,6-4.9*q*q)}dm4.position.set(d.x,y,d.z);dm4.scale.setScalar(d.r);dm4.updateMatrix();bI.setMatrixAt(i,dm4.matrix)});bI.instanceMatrix.needsUpdate=true;const a=-.4+t*.12;B.cam.position.set(Math.sin(a)*8.5,mix(4.4,2.7,ss(0,4,t)),Math.cos(a)*8.5);B.cam.lookAt(0,-.2,0);return B}
// C/D cama
const C=mk({env:.5,ki:2.2});const bc=document.createElement('canvas');bc.width=bc.height=1024;const bx=bc.getContext('2d');const btx=new THREE.CanvasTexture(bc);btx.colorSpace=THREE.SRGBColorSpace;btx.anisotropy=8;const BR=4.4;
{const g2=new THREE.CircleGeometry(BR,120).rotateX(-Math.PI/2);add(C.s,g2,new THREE.MeshStandardMaterial({map:btx,roughness:.62,metalness:.25}),0,0,0);const sh=new THREE.Shape();sh.moveTo(-9,-9);sh.lineTo(9,-9);sh.lineTo(9,9);sh.lineTo(-9,9);const h=new THREE.Path();h.absarc(0,0,BR,0,Math.PI*2,true);sh.holes.push(h);const e=new THREE.ExtrudeGeometry(sh,{depth:.4,bevelEnabled:false,curveSegments:100}).rotateX(-Math.PI/2);add(C.s,e,M(0x3a4656,.35,{metalness:.9}),0,-.42,0);add(C.s,new THREE.TorusGeometry(BR+.05,.05,10,140).rotateX(Math.PI/2),M(0xffc83d,.25,{metalness:1}),0,.0,0)}
const blade=new THREE.Group();C.s.add(blade);add(blade,new RoundedBoxGeometry(.9,1.1,10.6,4,.12),M(0x1d2a40,.3,{metalness:.8}),0,.95,0);add(blade,new THREE.BoxGeometry(.16,.5,10.2),M(0xffc83d,.3,{metalness:.6}),0,.27,0);
const wv=inst(C.s,420),wd=[...Array(420)].map(()=>({x:R()**1.6*.75,z:(R()-.5)*9.6,r:.05+R()*.08,h:R()}));
const cen=[[0,0]];for(let i=0;i<6;i++)cen.push([Math.cos(i*1.0472+.3)*2.7,Math.sin(i*1.0472+.3)*2.7]);
const pl=[];cen.forEach(([x,z],c)=>{const n=150;for(let i=0;i<=n;i++){const a=i/n*6.283,[X,Z]=cont(.0,a);const s=(i&1?.98:.70)*.98;pl.push([x+X*s,z+Z*s,c])}});
const toC=(x,z)=>[512+x/BR*512,512+z/BR*512];
function bedPaint(k,sweep){bx.globalAlpha=1;bx.drawImage(pn,0,0);const n=Math.floor(k*(pl.length-1));if(k>0){bx.save();if(sweep!==undefined){bx.beginPath();bx.rect(toC(sweep,0)[0],0,1024,1024);bx.clip()}
 const seg=(a,b,st,w)=>{bx.strokeStyle=st;bx.lineWidth=w;bx.lineJoin='round';bx.beginPath();for(let i=Math.max(1,a);i<=b;i++){if(pl[i][2]!==pl[i-1][2])continue;bx.moveTo(...toC(pl[i-1][0],pl[i-1][1]));bx.lineTo(...toC(pl[i][0],pl[i][1]))}bx.stroke()};
 seg(1,n,'#4d555f',13);seg(1,n,'#dfe5ec',7);if(sweep===undefined){for(let q=0;q<7;q++)seg(n-90+q*13,n,['#7a3a20','#a8431a','#d9541a','#ff7420','#ff9a38','#ffc460','#fff0b8'][q],9)}bx.restore()}btx.needsUpdate=true}
const cL=new Laser(C.s,60);
function camBed(a,h,r,ly=0){C.cam.position.set(Math.sin(a)*r,h,Math.cos(a)*r);C.cam.lookAt(0,ly,0)}
function sC(t,d){const x=mix(-7.2,7.6,ss(.35,d*.86,t));blade.visible=wv.visible=true;blade.position.x=x;bedPaint(1,cl(x,-BR,BR));wd.forEach((w,i)=>{dm4.position.set(x+.15+w.x,.05+w.h*.34*(1-w.x/.8),w.z);dm4.scale.setScalar(w.r);dm4.updateMatrix();wv.setMatrixAt(i,dm4.matrix)});wv.instanceMatrix.needsUpdate=true;cL.set(t,()=>[0,0,0],[0,9,0],0);cL.k.forEach(k=>k.m.visible=false);camBed(-.28+t*.06,10.5,13.5,-.2);return C}
function sD(t,d){blade.visible=wv.visible=false;const k=q=>cl(.03+.97*q/(d*1.02),0,1);bedPaint(k(t));cL.set(t,q=>{const p=pl[Math.floor(k(Math.max(0,q))*(pl.length-1))];return[p[0],.03,p[1]]},[0,13,0],1,1.1);camBed(.15+t*.09,mix(9.6,7.6,ss(0,d,t)),mix(11.8,9.6,ss(0,d,t)));return C}
// F macro fusion
const F=mk({env:.5,ki:1.7});const fI=inst(F.s,1500),fd=[];for(let i=0;i<1500;i++){const r=.13+R()*.13;fd.push({x:(R()-.5)*13,z:(R()-.5)*13,y:-r*.4+R()*.16,r,a:R()*6.28})}
add(F.s,new THREE.PlaneGeometry(40,40).rotateX(-Math.PI/2),new THREE.MeshStandardMaterial({color:0x2a313b,metalness:.5,roughness:.7}),0,-.25,0);
const tm=glowMat({w:1.5,ax:0,r:.3});const tcl=new THREE.Plane(new THREE.Vector3(-1,0,0),0);tm.clippingPlanes=[tcl];
{const g3=new THREE.PlaneGeometry(14,1.7,420,40).rotateX(-Math.PI/2),p=g3.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i),z=p.getZ(i)/.85;p.setY(i,-.12+.42*Math.sqrt(Math.max(0,1-z*z))+.028*Math.sin(x*11+z*z*7)*(1-z*z))}g3.computeVertexNormals();for(const z of[0,1.45,2.9])add(F.s,g3,z?(()=>{const q=tm.clone();q.onBeforeCompile=()=>{};q.clippingPlanes=[];return q})():tm,0,0,z)}
const fL=new Laser(F.s,80);
function sF(t,d){const tx=q=>mix(-4.6,3.4,q/d);const x=tx(t);tcl.constant=x;tm.u.uL.value=x;fd.forEach((p,i)=>{const z=p.z;let s=p.r,X=p.x,Y=p.y;const on=(z>.72&&z<3.75)||(Math.abs(z)<=.78&&p.x<x-.05);if(on)s=.0001;else if(Math.abs(z)<1.1&&Math.abs(p.x-x)<.8){const k=1-Math.abs(p.x-x)/.8;X+=.05*Math.sin(t*60+p.a)*k;Y+=.12*k*Math.abs(Math.sin(t*40+p.a))}dm4.position.set(X,Y,z);dm4.scale.setScalar(s);dm4.updateMatrix();fI.setMatrixAt(i,dm4.matrix)});fI.instanceMatrix.needsUpdate=true;fL.set(t,q=>[tx(q),.3,0],[1.5,12,-3],1,1.9);F.cam.position.set(x*.35-1.2,5.6,8.8);F.cam.lookAt(x*.35,-.1,.2);return F}
// E corte
const E=mk({env:.5,ki:2});const em=glowMat({w:.16});const ecl=new THREE.Plane(new THREE.Vector3(0,-1,0),0);em.clippingPlanes=[ecl];const eP=new THREE.Group();E.s.add(eP);add(eP,new RoundedBoxGeometry(5.9,.45,5,4,.06),M(0xaab2bc,.33,{metalness:1}),0,-.23,-1.4);add(eP,new THREE.CylinderGeometry(.55,.55,6,40),M(0x6a7686,.3,{metalness:1}),0,-3.4,-1.4);
for(const x of[-1.45,1.45])crown(eP,em,x,.15,1.12,0);
const pbm=new THREE.MeshStandardMaterial({map:ptx,color:0xb8c0cc,roughness:.75,metalness:.25});const pb=add(E.s,new THREE.BoxGeometry(5.9,1,3.9),pbm,0,0,-1.95);
for(const s of[-1,1])add(E.s,new RoundedBoxGeometry(.5,6.4,4.4,4,.08),M(0x27344a,.35,{metalness:.8}),s*3.22,-3.12,-1.75);
const eb=new THREE.Group();E.s.add(eb);add(eb,new RoundedBoxGeometry(.8,.9,4.2,4,.1),M(0x1d2a40,.3,{metalness:.8}),0,.75,-1.9);add(eb,new THREE.BoxGeometry(.14,.4,4.1),M(0xffc83d,.3,{metalness:.6}),0,.2,-1.9);const eL=new Laser(E.s,60);
function sE(t,d){const n=7,u=cl(t/d)*n,i=Math.floor(Math.min(u,n-.001)),f=u-i;const st=mix(.7,3.35,(i+ss(0,.16,f))/n);eP.position.y=-st;ecl.constant=.0;em.u.uL.value=0;pb.scale.y=st;pb.position.y=-st/2;const sw=ss(.1,.42,f);const las=f>.42;em.u.uK.value=las?1:Math.exp(-f*9);
 eb.position.x=(i&1?-1:1)*mix(-4.1,4.1,sw);const q=(f-.42)/.58;const pos=tt=>{const ff=cl((cl(tt/d)*n-i-.42)/.58,0,.999);const c=Math.floor(ff*2),a=(ff*2-c)*12.57;const yl=cl(st/1.12-1.7,-1,.7);const[x,z]=cont(yl,a);return[[-1.45,1.45][c]+x*1.12,.03,.15+z*1.12]};eL.set(t,pos,[0,10,-1],las?1:0);
 const a=.34-.1*t/d;E.cam.position.set(Math.sin(a)*21,8,Math.cos(a)*21);E.cam.lookAt(0,-1.3,-.5);return E}
// G aparece
const G=mk({env:.7,ki:2.4});const gmt=glowMat({w:.01});gmt.u.uL.value=99;gmt.u.uK.value=0;const gP=plate(G.s);cen.forEach(([x,z],i)=>crown(gP,gmt,x,z,.88,i));
const gn=2600,gI=inst(G.s,gn),gd=[...Array(gn)].map(()=>{const a=R()*6.283,r=Math.sqrt(R())*4.35,y=R()<.55?2.35+R()*.25:R()*2.4,e=y>2.3?r:4.0+R()*.35;return{x:Math.cos(a)*e,z:Math.sin(a)*e,y,r:.09+R()*.08,d:R()*.6+(2.6-y)*.35,vx:(R()-.5)*3,vz:(R()-.5)*3,vy:1.5+R()*3}});
const gCyl=add(G.s,new THREE.CylinderGeometry(4.3,4.3,1,100),pbm,0,0,0);
function sG(t,d){const k=ss(.5,d*.62,t);const h=2.4*(1-k);gCyl.visible=h>.03;gCyl.scale.y=Math.max(h,.01);gCyl.position.y=h/2;gd.forEach((p,i)=>{const q=t-.45-p.d*1.5;let x=p.x,y=Math.min(p.y,99),z=p.z,s=p.r;if(q>0){x+=(p.vx+p.x*.9)*q;z+=(p.vz+p.z*.9)*q;y+=p.vy*q-1.2*q*q;s*=cl(1-q/1.3,.0001)}dm4.position.set(x,y,z);dm4.scale.setScalar(s);dm4.updateMatrix();gI.setMatrixAt(i,dm4.matrix)});gI.instanceMatrix.needsUpdate=true;gI.visible=t<d*.95;
 const a=t*.22;G.cam.position.set(Math.sin(a)*13.4,mix(8.6,6.8,ss(0,d,t)),Math.cos(a)*13.4);G.cam.lookAt(0,.6,0);return G}
const IM={};const li=(k,u)=>{const i=new Image();i.src=u;return i.decode().then(()=>IM[k]=i)};
function foto(k,p,z0=1,z1=1.12,fy=.5){const i=IM[k],s=Math.max(W/i.width,H/i.height)*mix(z0,z1,p),w=i.width*s,h=i.height*s;g.drawImage(i,(W-w)/2,(H-h)*fy,w,h)}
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

const a=i=>T[i].a-.1;const END=T[10].a-.1;window.END=END;window.A=T.map((_,i)=>a(i));const f8=a(8)+(T[8].b-T[8].a)*.36,f9=a(8)+(T[8].b-T[8].a)*.7;const cuts=[1,2,3,4,5,6,8,9].map(a).concat([f8,f9]).sort((x,y)=>x-y);window.F8=[f8,f9];
window.draw=t=>{let S=null,b='azul';
 if(t<a(1))S=sA(t);else if(t<a(2))S=sB(t-a(1));else if(t<a(3))S=sC(t-a(2),a(3)-a(2));else if(t<a(4))S=sD(t-a(3),a(4)-a(3));else if(t<a(5)){S=sF(t-a(4),a(5)-a(4));b='horno'}else if(t<a(6))S=sE(t-a(5),a(6)-a(5));else if(t<a(8))S=sG(t-a(6),a(7)-a(6)+.4);
 bg(b,t);if(S){rd.render(S.s,S.cam);g.drawImage(rd.domElement,0,0)}
 if(t>=a(8)&&t<a(9)){if(t<f8)foto('f2',(t-a(8))/2,1,1.14,.5);else if(t<f9)foto('f1',(t-f8)/2,1,1.13,.5);else foto('f3',(t-f9)/2,1.02,1.15,.5)}
 if(t>=a(9)){const q=t-a(9),k=ss(0,.5,q),i=IM.mc,w=900*(.86+.14*k)*(1+q*.012),h=w*i.height/i.width;const gr=g.createRadialGradient(W/2,1010,50,W/2,1010,620);gr.addColorStop(0,'rgba(120,190,255,.55)');gr.addColorStop(1,'rgba(120,190,255,0)');g.fillStyle=gr;g.fillRect(0,300,W,1300);g.globalAlpha=k;g.drawImage(i,(W-w)/2+20,930-h/2,w,h);g.globalAlpha=1}
 const gg=g.createLinearGradient(0,0,0,640);gg.addColorStop(0,'rgba(3,8,28,.74)');gg.addColorStop(.7,'rgba(3,8,28,.35)');gg.addColorStop(1,'rgba(3,8,28,0)');g.fillStyle=gg;g.fillRect(0,0,W,640);
 const P=(i,j,x,y,c,o=.6)=>{if(t>=a(i)&&t<a(j))pill(W/2,1480,x,y,ss(a(i)+o,a(i)+o+.3,t),c)};
 P(1,2,'15–45 µm','tamaño de partícula');P(2,3,'20–60 µm','espesor de capa');P(4,5,'Fusión láser','el polvo se vuelve metal sólido','#FF9A3D',.4);P(5,6,'Capa sobre capa','la plataforma baja en cada pasada');
 if(t>=a(7)&&t<a(8)){const d=T[7].b-T[7].a;['Encerado','Revestimiento','Colado'].forEach((x,i)=>{const s=T[7].a+d*[.0,.33,.68][i],k=ss(s,s+.22,t);if(k<=0)return;const y=1290+i*135;g.save();g.globalAlpha=k;g.font='800 62px Montserrat';const w=g.measureText(x).width+80;g.fillStyle='rgba(4,14,40,.88)';rr(W/2-w/2,y-54,w,108,26);g.fill();g.lineWidth=5;g.strokeStyle='#FF5A4A';g.stroke();g.textAlign='center';g.fillStyle='#fff';g.fillText(x,W/2,y+22);const m=ss(s+.2,s+.5,t);g.lineWidth=11;g.lineCap='round';g.beginPath();if(m>0){g.moveTo(W/2-w/2+18,y+4);g.lineTo(W/2-w/2+18+(w-36)*m,y+4)}g.stroke();g.restore()})}
 P(8,9,'Trabajo real','impreso por MAROCO','#FFC83D',.15);P(9,10,'MCUBE','impresora 3D SLM de escritorio','#7FD4FF',.5);
 cap(t);const c=cuts.filter(x=>x<=t).at(-1);if(c!==undefined&&t-c<.2){g.fillStyle=`rgba(255,255,255,${.7*(1-(t-c)/.2)**2})`;g.fillRect(0,0,W,H)}
 return cv.toDataURL('image/jpeg',.92)};
window.ready=Promise.all([document.fonts.load('800 60px Montserrat'),document.fonts.load('600 30px Montserrat'),li('f1',f1),li('f2',f2),li('f3',f3),li('mc',mc)]).then(()=>1);
