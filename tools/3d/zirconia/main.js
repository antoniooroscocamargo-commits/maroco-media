import * as THREE from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import {toCreasedNormals} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import {Delaunay} from 'd3-delaunay';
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
// A
const A=mk();const aC=add(A.s,mol,zir(),0,-.7,0);const ball=add(A.s,new THREE.SphereGeometry(.62,64,40),M(0xdfe6ee,.08,{metalness:1}));
const fl=add(A.s,new THREE.CylinderGeometry(2.1,2.2,.25,90),M(0x12336e,.3,{metalness:.4}),0,-1.83,0);
const spk=[...Array(46)].map(()=>({a:R()*6.28,v:1.2+R()*2.6,u:.6+R()*2.4,m:add(A.s,new THREE.SphereGeometry(.028,8,6),new THREE.MeshBasicMaterial({color:0xffc83d}),0,0,0,false)}));
const HITS=[.95,1.95,2.75];
function sA(t){aC.rotation.y=.5+t*.35;const top=.42;let y,h=0;const fall=x=>top+.62+x*x*7;
 if(t<HITS[0])y=top+.62+1.75*(HITS[0]-t)**2;else{y=4;for(let i=0;i<3;i++){const a=HITS[i],b=HITS[i+1]??a+1.4;if(t>=a&&t<b){const T2=b-a,q=t-a;y=top+.62+7*q*(T2-q)*1.1;h=a}}}
 ball.position.set(.0,y,.12);const q=t-h;const im=h?Math.exp(-q*14):0;aC.position.y=-.7-.05*im;
 spk.forEach(p=>{p.m.visible=h>0&&q<.5;p.m.position.set(Math.cos(p.a)*p.v*q,top+p.u*q-5*q*q,.12+Math.sin(p.a)*p.v*q);p.m.scale.setScalar(cl(1-q*2,.01))});
 const z=mix(11.6,9.6,ss(0,3,t));A.cam.position.set(Math.sin(t*9)*im*.12,2.7,z);A.cam.lookAt(0,-.05,0);return A}
// B
const B=mk({env:.4});const chalk=M(0xf4f2ea,.95);const dG=new THREE.Group();B.s.add(dG);
{const sh=new THREE.Shape();sh.absarc(0,0,4.6,0,Math.PI*2,false);const holes=[[0,0,1.55],[-2.9,1.2,1.1],[2.8,1.5,1.15],[-1.7,-2.9,1.2],[1.9,-2.8,1.1],[0,3.2,1.1]];
 for(const[x,y,r]of holes){const p=new THREE.Path();p.absarc(x,y,r,0,Math.PI*2,true);sh.holes.push(p)}
 const e=new THREE.ExtrudeGeometry(sh,{depth:1.3,bevelEnabled:true,bevelSize:.05,bevelThickness:.05,bevelSegments:3,curveSegments:80});e.rotateX(-Math.PI/2);add(dG,e,chalk,0,-1.1,0);
 add(dG,new THREE.TorusGeometry(4.85,.22,20,120).rotateX(Math.PI/2),steel,0,-.4,0);
 holes.forEach(([x,y,r],i)=>{const q=add(dG,mol,chalk,x,-.35,-y);q.scale.setScalar(i?.62:.92);q.rotation.y=i;for(const a of[.4,2.6,4.6]){const c=add(dG,new THREE.CylinderGeometry(.09,.09,r*.7,12).rotateZ(Math.PI/2),chalk,x+Math.cos(a)*r*.75,-.55,-y+Math.sin(a)*r*.75);c.rotation.y=-a}})}
const bur=new THREE.Group();B.s.add(bur);add(bur,new THREE.CylinderGeometry(.17,.17,1.5,24),steel,0,1.0,0);add(bur,new THREE.SphereGeometry(.17,24,16),steel,0,.25,0);add(bur,new THREE.CylinderGeometry(.32,.32,2,30),steel,0,2.6,0);add(bur,new THREE.CylinderGeometry(.75,.6,1.6,40),M(0x27344a,.3,{metalness:.8}),0,4.2,0);
for(let i=0;i<14;i++){const q=add(bur,new THREE.BoxGeometry(.38,.035,.07),M(0xffc83d,.3,{metalness:1}),0,.35+i*.09,0);q.rotation.y=i*.55}
const dust=[...Array(150)].map(()=>({o:R(),a:R()*6.28,v:.5+R()*1.7,u:1+R()*2.2,m:add(B.s,new THREE.SphereGeometry(.03+R()*.035,6,5),new THREE.MeshStandardMaterial({color:0xffffff,emissive:0x777777}),0,0,0,false)}));
const bp=t=>{const a=t*1.9;return[Math.cos(a)*1.22,-.55+.35*Math.sin(t*5)*.4+.25,Math.sin(a)*1.18]};
function sB(t){dG.rotation.y=0;const p=bp(t);bur.position.set(...p);bur.rotation.y=t*40;
 dust.forEach(d=>{const q=((t/.8+d.o)%1)*.8;const o=bp(t-q);d.m.position.set(o[0]+Math.cos(d.a)*d.v*q,o[1]+.35+d.u*q-3.4*q*q,o[2]+Math.sin(d.a)*d.v*q)});
 const a=-.35+t*.12;B.cam.position.set(Math.sin(a)*9.5,mix(8.6,6.6,ss(0,4,t)),Math.cos(a)*9.5);B.cam.lookAt(0,-.1,0);return B}
// C1 granos
const C=mk({key:0xffd2a0,ki:1.6,rim:0xff5a10,ri:4,env:.3});const gm=M(0xf2e6d2,.5,{emissive:0xff4a00,emissiveIntensity:0});const gr=[];
for(let i=-3;i<=3;i++)for(let j=-3;j<=3;j++)for(let k=-2;k<=2;k++){const x=i+(j&1)*.5+(k&1)*.5,y=j*.87+(k&1)*.29,z=k*.82;if(x*x+y*y*.8+z*z<8.2)gr.push(add(C.s,new THREE.SphereGeometry(.5*(.88+R()*.2),30,20),gm,x+R()*.1,y+R()*.1,z+R()*.1))}
gr.forEach(q=>q.userData=q.position.clone());
function sC(t,d){const k=ss(.6,d*.95,t);gr.forEach((q,i)=>{const b=q.userData;const s=mix(1.24,.74,k);q.position.set(b.x*s+Math.sin(t*5+i)*.03*(1-k),b.y*s+Math.cos(t*4+i*2)*.03*(1-k),b.z*s)});
 gm.emissiveIntensity=mix(.05,.95,ss(.2,d*.8,t));const a=t*.3;C.cam.position.set(Math.sin(a)*17,2,Math.cos(a)*17);C.cam.lookAt(0,.1,0);return C}
// C2 encoge
const D=mk();const dm=zir();const dC=add(D.s,mol,dm);const gh=add(D.s,mol,new THREE.MeshPhysicalMaterial({color:0x7fd4ff,transparent:true,opacity:.2,roughness:.1,depthWrite:false}),0,0,0,false);
const gw=new THREE.Mesh(mol,new THREE.ShaderMaterial({transparent:true,depthWrite:false,vertexShader:'varying vec3 n,v;void main(){vec4 p=modelViewMatrix*vec4(position,1.);n=normalMatrix*normal;v=-p.xyz;gl_Position=projectionMatrix*p;}',fragmentShader:'varying vec3 n,v;void main(){float f=pow(1.-abs(dot(normalize(n),normalize(v))),2.2);gl_FragColor=vec4(.45,.85,1.,f*.95);}'}));D.s.add(gw);gh.visible=false;
let shr=0;function sD(t,d){shr=ss(.5,d*.72,t);dC.scale.setScalar(mix(1.25,1.25*.78,shr));dC.position.y=-.35-1.25*(1-mix(1,.78,shr));gw.scale.setScalar(1.255);gw.position.y=-.35;dm.emissive.set(0xff5010);dm.emissiveIntensity=.55*(1-ss(.6,d*.85,t));dC.rotation.y=gw.rotation.y=.4+t*.3;D.cam.position.set(0,2.6,9.4);D.cam.lookAt(0,-.15,0);return D}
// zoom al interior
const E=mk();const eC=add(E.s,mol,zir());function sE(t,d){eC.rotation.y=.9+t*.25;const k=Math.pow(cl(t/d),2.6);E.cam.position.set(0,mix(2.2,.35,k),mix(8.4,1.5,k));E.cam.lookAt(0,mix(-.1,.1,k),0);return E}
// mosaico
const F=mk({env:.35,ki:2.6});F.s.background=null;const fc=new THREE.Color();const X=7.5,Y=10;const pts=[];
{const st=1.02;for(let y=-Y;y<=Y;y+=st*.87)for(let x=-X;x<=X;x+=st)pts.push([x+(Math.round(y/(st*.87))&1)*.5*st+(R()-.5)*.62,y+(R()-.5)*.6])}
const vor=Delaunay.from(pts).voronoi([-X-1,-Y-1,X+1,Y+1]);
const key=p=>p[0].toFixed(3)+','+p[1].toFixed(3),V={},adj={};
for(let i=0;i<pts.length;i++){const c=vor.cellPolygon(i);if(!c)continue;for(let j=0;j<c.length-1;j++){const a=key(c[j]),b=key(c[j+1]);V[a]=c[j];V[b]=c[j+1];(adj[a]??=new Set).add(b);(adj[b]??=new Set).add(a)}}
const near=(x,y)=>Object.keys(V).reduce((m,k)=>Math.hypot(V[k][0]-x,V[k][1]-y)<Math.hypot(V[m][0]-x,V[m][1]-y)?k:m);
const st0=near(-6.5,.2),en=near(.45,0);const dist={[st0]:0},prev={},Q=new Set(Object.keys(V));
while(Q.size){let u=null;for(const k of Q)if(dist[k]!==undefined&&(u===null||dist[k]<dist[u]))u=k;if(u===null||u===en)break;Q.delete(u);for(const w of adj[u]){const l=dist[u]+Math.hypot(V[u][0]-V[w][0],V[u][1]-V[w][1])*(1+Math.abs(V[w][1]-.1)*.6);if(dist[w]===undefined||l<dist[w]){dist[w]=l;prev[w]=u}}}
const path=[];for(let k=en;k;k=prev[k])path.unshift(V[k]);
const py=x=>{for(let i=0;i<path.length-1;i++){const[a,b]=[path[i],path[i+1]];if((a[0]<=x&&x<=b[0])||(b[0]<=x&&x<=a[0]))return mix(a[1],b[1],(x-a[0])/((b[0]-a[0])||1))}return path.at(-1)[1]};
const tip=path.at(-1);const cells=[];
for(let i=0;i<pts.length;i++){const c=vor.cellPolygon(i);if(!c)continue;let cx=0,cy=0;const n=c.length-1;for(let j=0;j<n;j++){cx+=c[j][0]/n;cy+=c[j][1]/n}
 const s=new THREE.Shape(c.slice(0,n).map(p=>new THREE.Vector2((p[0]-cx)*.9,(p[1]-cy)*.9)));const e=new THREE.ExtrudeGeometry(s,{depth:.7,bevelEnabled:true,bevelSize:.045,bevelThickness:.07,bevelSegments:3});
 const base=new THREE.Color().setHSL(.56+R()*.07,.85,.20+R()*.17);const m=add(F.s,e,M(base,.28,{clearcoat:.5}),cx,cy,0);const dz=R()*.22;cells.push({m,cx,cy,base,dz,up:cy>py(cl(cx,-6.4,tip[0])),d:Math.min(...path.filter(p=>p[0]>-2.6).map(p=>Math.hypot(p[0]-cx,p[1]-cy)))})}
add(F.s,new THREE.PlaneGeometry(40,40),new THREE.MeshBasicMaterial({color:0x04102e}),0,0,-.12,false);
const cg=new THREE.BufferGeometry();cg.setAttribute('position',new THREE.BufferAttribute(new Float32Array(path.length*6*30),3));const cm=new THREE.MeshBasicMaterial({color:0xff2a2a,side:2});const cr=new THREE.Mesh(cg,cm);cr.frustumCulled=false;F.s.add(cr);
const gold=new THREE.Color(0xffb52e),tc=new THREE.Color();
let sq=0,tk=0;
function sF(t,q){ // q: tiempos globales
 const cp=ss(q.a6+.25,q.a6+2.6,t),tx=mix(-7,tip[0],cp);tk=ss(q.a7,q.a7+1.1,t);sq=ss(q.a8+.2,q.a8+1.5,t);
 const open=.24*(1-.5*sq);const gap=x=>open*Math.sqrt(cl((tx-x)/3,0,1.6));
 for(const c of cells){const z=1-.0;const k=cl(1.55-c.d)*tk*(c.cx<tip[0]+1.5?1:0);const K=cl(k*1.6);const s=1+.085*K;
  const dy=(c.up?1:-1)*gap(c.cx)*(Math.abs(c.cy)<9?1:1);c.m.position.set(c.cx,c.cy+dy,c.dz+K*.14+.05*Math.sin(t*1.5+c.cx*2+c.cy));
  c.m.scale.set(s,s,1);c.m.rotation.z=K*.09*(c.up?1:-1);c.m.material.color.copy(c.base).lerp(gold,K*.95);c.m.material.emissive.copy(gold);c.m.material.emissiveIntensity=K*.16*(1+.5*Math.sin(t*6))}
 const pa=cg.attributes.position;let n=0;for(let i=0;i<path.length-1;i++){let a=path[i],b=path[i+1];const lo=Math.min(a[0],b[0]);if(lo>tx)continue;if(b[0]>tx){const f=cl((tx-a[0])/((b[0]-a[0])||1));b=[mix(a[0],b[0],f),mix(a[1],b[1],f)]}
  const wa=gap(a[0])+.1,wb=gap(b[0])+.1;for(const[x,y]of[[a[0],a[1]-wa],[b[0],b[1]-wb],[b[0],b[1]+wb],[a[0],a[1]-wa],[b[0],b[1]+wb],[a[0],a[1]+wa]])pa.setXYZ(n++,x,y,.02)}
 cg.setDrawRange(0,n);pa.needsUpdate=true;cr.visible=cp>0;cm.color.set(0xff2a2a).multiplyScalar(mix(1.5,.45,sq));
 const z0=ss(q.a5,q.a6+.6,t),z1=ss(q.a6+1.2,q.a7+.6,t);const z=mix(mix(26,20,z0),14.5,z1);const x=mix(0,-.55,z1);
 F.cam.position.set(x+mix(-2.4,-.7,z1)+.3*Math.sin(t*.6),mix(-3.4,-1.6,z1),z);F.cam.lookAt(x,mix(0,.35,z1),0);return F}
// puerta
const G=mk({env:.35});const wood=(h,l)=>{const c=document.createElement('canvas');c.width=512;c.height=1024;const x=c.getContext('2d');x.fillStyle=`hsl(${h},52%,${l}%)`;x.fillRect(0,0,512,1024);for(let i=0;i<260;i++){x.strokeStyle=`hsla(${h-4},55%,${l-14+R()*18}%,.35)`;x.lineWidth=1+R()*3;const a=R()*512,b=R()*30;x.beginPath();for(let y=0;y<=1024;y+=32)x.lineTo(a+Math.sin(y*.006+b)*9,y);x.stroke()}const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;return t};
const wd=new THREE.MeshPhysicalMaterial({map:wood(28,46),roughness:.5}),wf=new THREE.MeshPhysicalMaterial({map:wood(22,24),roughness:.55});
const BX=(p,a,b,c,m,x,y,z)=>add(p,new RoundedBoxGeometry(a,b,c,4,.05),m,x,y,z);
BX(G.s,.5,6.7,.7,wf,-1.87,0,0);BX(G.s,.5,6.7,.7,wf,1.87,0,0);BX(G.s,4.24,.5,.7,wf,0,3.32,0);BX(G.s,6,.2,3,M(0x14315f,.5),0,-3.22,0);
add(G.s,new THREE.PlaneGeometry(3.4,6.4),new THREE.MeshBasicMaterial({color:0x061534}),0,0,-.5,false);
const hg=new THREE.Group();hg.position.set(-1.56,0,0);G.s.add(hg);const dr=new THREE.Group();hg.add(dr);BX(dr,2.9,6.05,.28,wd,1.47,-.03,0);for(const[y,h]of[[1.45,2.4],[-1.5,2.4]]){BX(dr,2.1,h,.1,wf,1.47,y,.12);BX(dr,1.9,h-.2,.1,wd,1.47,y,.16)}add(dr,new THREE.SphereGeometry(.15,30,20),M(0xffc83d,.15,{metalness:1}),2.68,-.05,.32);
let dk=0;function sG(t,d){const cls=ss(.1,d*.42,t);dk=ss(d*.42,d*.72,t);hg.rotation.y=-1.05*(1-cls)-.0;dr.scale.x=1+.085*dk;const j=ss(d*.74,d*.76,t)*Math.exp(-Math.max(0,t-d*.76)*3.2);G.s.rotation.z=0;hg.position.x=-1.56+.035*Math.sin(t*55)*j;hg.position.z=.03*Math.sin(t*47)*j;wd.emissive.set(0xff7a00);wd.emissiveIntensity=.1*dk;
 const a=.32-.1*t/d;G.cam.position.set(Math.sin(a)*14,.6,Math.cos(a)*14);G.cam.lookAt(0,.05,0);return G}
// boca
const J=mk({env:.45});const iv=M(0xe2c793,.32,{clearcoat:.6}),pk=M(0xd0525c,.35,{clearcoat:.6});const up=new THREE.Group(),lo=new THREE.Group();J.s.add(up,lo);
function gum(p){const s=new THREE.Shape();const w=7;s.moveTo(-w,-4);s.lineTo(-w,-.75);for(let x=-w;x<=w;x+=.08){const u=((x+1.12*51)%2.24)/2.24*2-1;s.lineTo(x,-.86+.42*Math.pow(Math.abs(u),4)+0)}s.lineTo(w,-4);const e=new THREE.ExtrudeGeometry(s,{depth:1.75,bevelEnabled:true,bevelSize:.12,bevelThickness:.2,bevelSegments:5});add(p,toCreasedNormals(e,.7),pk,0,0,-.95)}
for(const p of[up,lo]){for(let i=-2;i<=2;i++){const q=add(p,mol,p===up&&i===0?(p.zm=M(0xffffff,.14,{clearcoat:1,clearcoatRoughness:.08})):iv,i*2.24,0,0);q.scale.set(1.06,1,1)}gum(p)}
up.rotation.z=Math.PI;const halo_=0;const halo=new THREE.Mesh(new THREE.RingGeometry(1.25,1.31,80),new THREE.MeshBasicMaterial({color:0xffc83d,transparent:true,side:2}));J.s.add(halo);
function sJ(t){const c=Math.pow(Math.abs(Math.sin(t*Math.PI*.85)),1.4);const o=.75*c;up.position.set(.18*Math.sin(t*5.3)*(c<.3?1:0)*.6,.98+o,0);lo.position.set(0,-.98-o*.35,0);const im=1-ss(0,.25,c);halo.position.set(0,1.05+o,1.35);halo.scale.setScalar(1+.18*im);halo.visible=false;up.zm.emissive=new THREE.Color(0x9fd8ff);up.zm.emissiveIntensity=.1+.25*im;
 const a=-.3+t*.09;J.cam.position.set(Math.sin(a)*12.6,1.0,Math.cos(a)*12.6);J.cam.lookAt(0,.75,0);return J}
// 2D
const BG={azul:['#1f6fd8','#0a2c74','#040c26'],horno:['#d4581a','#5a1c14','#12060e'],puerta:['#2c62b8','#122a63','#050c24'],boca:['#8a2436','#3c0f2a','#0d0618']};
const bk=[...Array(34)].map(()=>[R()*W,R()*H,3+R()*16,R()*6.28,R()]);
function bg(k,t){const c=BG[k],q=g.createRadialGradient(W/2,980,40,W/2,980,1250);q.addColorStop(0,c[0]);q.addColorStop(.42,c[1]);q.addColorStop(1,c[2]);g.fillStyle=q;g.fillRect(0,0,W,H);for(const[x,y,r,p,z]of bk){g.fillStyle=`rgba(255,255,255,${.03+.07*z})`;g.beginPath();g.arc(x+Math.sin(t*.5+p)*30,(y-t*25*(.4+z)+H*9)%H,r,0,7);g.fill()}}
function rr(x,y,w,h,r){g.beginPath();g.roundRect(x,y,w,h,r)}
function pill(x,y,big,small,k,col='#FFC83D'){if(k<=0)return;g.save();g.translate(x,y);const s=.7+.3*k;g.scale(s,s);g.globalAlpha=cl(k);g.font='800 66px Montserrat';const w1=g.measureText(big).width;g.font='600 34px Montserrat';const w=Math.max(w1,small?g.measureText(small).width:0)+72,h=small?150:108;g.fillStyle='rgba(4,14,40,.88)';rr(-w/2,-h/2,w,h,28);g.fill();g.lineWidth=5;g.strokeStyle=col;g.stroke();g.textAlign='center';g.fillStyle=col;g.font='800 66px Montserrat';g.fillText(big,0,small?6:23);if(small){g.fillStyle='#fff';g.font='600 34px Montserrat';g.fillText(small,0,52)}g.restore()}
const caps=[];T.slice(0,12).forEach((l,li)=>{const ws=l.c.split(' ');const tot=ws.reduce((a,w)=>a+w.length+1.5+(/[.,:?]$/.test(w)?2.5:0),0);let t=l.a,cur=[];const G2=[];ws.forEach((w,i)=>{const d=(w.length+1.5+(/[.,:?]$/.test(w)?2.5:0))/tot*(l.b-l.a);cur.push({w,a:t,b:t+d});t+=d;const n=cur.map(x=>x.w).join(' ').length,nx=ws[i+1];if(!nx||(/[.,:]$/.test(w)&&n>9)||n+(nx?.length??0)>27){G2.push(cur);cur=[]}});G2.forEach((c,i)=>caps.push({ws:c,a:c[0].a,b:G2[i+1]?G2[i+1][0].a:(T[li+1]?.a??99)-.03}))});
caps[0].a=0;
function cap(t){const c=caps.find(c=>t>=c.a&&t<c.b);if(!c)return;g.font='800 84px Montserrat';g.textAlign='left';g.lineJoin='round';const sp=g.measureText(' ').width;const lines=[[]];let w=0;for(const x of c.ws){const m=g.measureText(x.w).width;if(w+m>890){lines.push([]);w=0}lines.at(-1).push([x,m]);w+=m+sp}
 lines.forEach((l,i)=>{let x=W/2-(l.reduce((a,b)=>a+b[1]+sp,0)-sp)/2;const y=385+i*102;for(const[q,m]of l){if(t>=q.a-.04||c===caps[0]){const k=c===caps[0]?1:ss(q.a-.04,q.a+.1,t);g.globalAlpha=k;g.strokeStyle='rgba(3,8,28,.85)';g.lineWidth=18;const yy=y+(1-k)*22;g.strokeText(q.w,x,yy);g.fillStyle=t<q.b&&t>=q.a-.04?'#FFC83D':'#fff';g.fillText(q.w,x,yy);g.globalAlpha=1}x+=m+sp}})}
function arrow(x,y,dir,k){g.save();g.translate(x,y);g.scale(1,dir);g.globalAlpha=k;g.fillStyle='#FFC83D';g.strokeStyle='rgba(4,14,40,.9)';g.lineWidth=12;g.beginPath();g.moveTo(-26,-150);g.lineTo(26,-150);g.lineTo(26,-60);g.lineTo(70,-60);g.lineTo(0,20);g.lineTo(-70,-60);g.lineTo(-26,-60);g.closePath();g.stroke();g.fill();g.restore()}
const a=i=>T[i].a-.1;const END=T[12].a-.1;window.END=END;const cut11=T[11].a+(T[11].b-T[11].a)*.45;
const cuts=[a(1),a(2),a(3),a(4),a(5),a(9),a(10),a(11),cut11];
window.draw=t=>{let S,b='azul';
 if(t<a(1))S=sA(t);else if(t<a(2))S=sB(t-a(1));else if(t<a(3)){S=sC(t-a(2),a(3)-a(2));b='horno'}else if(t<a(4))S=sD(t-a(3),a(4)-a(3));else if(t<a(5))S=sE(t-a(4),a(5)-a(4));else if(t<a(9))S=sF(t,{a5:a(5),a6:a(6),a7:a(7),a8:a(8)});else if(t<a(10)){S=sG(t-a(9),a(10)-a(9));b='puerta'}else if(t<a(11)){S=sJ(t-a(10));b='boca'}else if(t<cut11)S=sB(t-a(11)+1.5);else{S=sJ(t-a(10));b='boca'}
 bg(b,t);rd.render(S.s,S.cam);g.drawImage(rd.domElement,0,0);
 const gg=g.createLinearGradient(0,0,0,640);gg.addColorStop(0,'rgba(3,8,28,.72)');gg.addColorStop(1,'rgba(3,8,28,0)');g.fillStyle=gg;g.fillRect(0,0,W,640);
 if(t>=a(1)&&t<a(2))pill(W/2,1480,'Presinterizada','así se fresa el disco',ss(a(1)+.7,a(1)+1,t));
 if(t>=a(2)&&t<a(3)){const q=t-a(2);pill(W/2,1480,'≈ '+Math.round(mix(20,1500,ss(.3,2.6,q))/10)*10+' °C','sinterizado',ss(.2,.5,q),'#FF9A3D')}
 if(t>=a(3)&&t<a(4))pill(W/2,1480,'−20 a 25 %','contracción lineal',ss(a(3)+1.1,a(3)+1.4,t));
 if(t>=a(7)&&t<a(8))pill(W/2,1480,'≈ +4 % de volumen','tetragonal → monoclínica',ss(a(7)+.25,a(7)+.55,t));
 if(t>=a(8)&&t<a(9)){const k=ss(a(8)+.1,a(8)+.4,t),m=Math.sin(t*7)*14;arrow(470,790+m,1,k);arrow(470,1190-m,-1,k);pill(W/2,1480,'Fisura frenada','',ss(a(8)+1.5,a(8)+1.8,t))}
 if(t>=a(10)&&t<a(11))pill(W/2,1480,'Corona de zirconia','en una muela',ss(a(10)+.5,a(10)+.8,t),'#7FD4FF');
 cap(t);
 const c=cuts.filter(x=>x<=t).at(-1);if(c!==undefined&&t-c<.22){g.fillStyle=`rgba(255,255,255,${.75*(1-(t-c)/.22)**2})`;g.fillRect(0,0,W,H)}
 return cv.toDataURL('image/jpeg',.92)};
window.ready=Promise.all([document.fonts.load('800 60px Montserrat'),document.fonts.load('600 30px Montserrat')]).then(()=>1);
