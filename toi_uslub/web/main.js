import * as T from './lib/three.module.js';import{GLTFLoader}from'./lib/jsm/GLTFLoader.js';import{draw}from'./char.js';
const W=1920,H=1080,FPS=25,cv=document.getElementById('c');
const R=new T.WebGLRenderer({canvas:cv,antialias:true,preserveDrawingBuffer:true});R.setSize(W,H);R.shadowMap.enabled=true;R.shadowMap.type=T.PCFSoftShadowMap;
const ld=new GLTFLoader(),cache={};
const names='school-desk-and-chair metal-school-locker desk-globe round-classroom-wall-clock wooden-bookshelf brick-apartment-building art-deco-apartment-building townhouse-row corner-cafe-building brick-bakery-shop city-block-corner-building park-bench victorian-street-lamp cartoon-round-oak-tree cartoon-taxi orange-tabby-cat 1980s-boxy-sedan city-commuter-bicycle'.split(' ');
await Promise.all(names.map(async n=>{cache[n]=(await ld.loadAsync(`m/${n}.glb`)).scene}));
function put(sc,n,h,x,y,z,ry=0,tint){const o=cache[n].clone(true),b=new T.Box3().setFromObject(o),s=b.getSize(new T.Vector3()),c=b.getCenter(new T.Vector3()),k=h/s.y;
  o.position.set(-c.x,-b.min.y,-c.z);const g=new T.Group();g.add(o);g.scale.setScalar(k);g.position.set(x,y,z);g.rotation.y=ry;
  o.traverse(m=>{if(m.isMesh){m.castShadow=m.receiveShadow=true;m.material=m.material.clone();m.material.metalness=0;m.material.metalnessMap=null;m.material.roughness=.85;m.material.roughnessMap=null;if(tint)m.material.color.set(tint)}});sc.add(g);return g}
const mat=(c,o={})=>new T.MeshStandardMaterial({color:c,roughness:.9,...o});
function box(sc,w,h,d,x,y,z,m){const b=new T.Mesh(new T.BoxGeometry(w,h,d),m.isMaterial?m:mat(m));b.position.set(x,y,z);b.castShadow=b.receiveShadow=true;sc.add(b);return b}
function tex(w,h,f,rx=1,ry=1){const c=document.createElement('canvas');c.width=w;c.height=h;f(c.getContext('2d'),w,h);const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.wrapS=t.wrapT=T.RepeatWrapping;t.repeat.set(rx,ry);t.anisotropy=8;return t}
function light(sc,sky,gr,hi,sunC,si,px,py,pz,ext){sc.add(new T.HemisphereLight(sky,gr,hi));const s=new T.DirectionalLight(sunC,si);s.position.set(px,py,pz);s.castShadow=true;s.shadow.mapSize.set(2048,2048);Object.assign(s.shadow.camera,{left:-ext,right:ext,top:ext,bottom:-ext,near:.5,far:70});s.shadow.bias=-.0006;s.shadow.normalBias=.03;s.shadow.radius=4;sc.add(s);sc.add(s.target);return s}
const BLOB=tex(128,128,g=>{const r=g.createRadialGradient(64,64,4,64,64,64);r.addColorStop(0,'rgba(50,10,60,.6)');r.addColorStop(1,'rgba(50,10,60,0)');g.fillStyle=r;g.fillRect(0,0,128,128)});
class Actor{constructor(sc,n,x,z,h=1.5,px=9){this.n=n;this.c=document.createElement('canvas');this.c.width=this.c.height=110*px;this.t=new T.CanvasTexture(this.c);this.t.colorSpace=T.SRGBColorSpace;this.t.anisotropy=8;this.t.generateMipmaps=true;this.t.minFilter=T.LinearMipmapLinearFilter;
  const s=h*1.1;this.m=new T.Mesh(new T.PlaneGeometry(s,s),new T.MeshBasicMaterial({map:this.t,transparent:true,alphaTest:.02}));this.m.customDepthMaterial=new T.MeshDepthMaterial({depthPacking:T.RGBADepthPacking,map:this.t,alphaTest:.5});this.m.material.shadowSide=T.DoubleSide;this.m.castShadow=true;this.s=s;this.g=new T.Group();this.m.position.y=s/2-s*4/110;this.g.add(this.m);const bl=new T.Mesh(new T.PlaneGeometry(h*.62,h*.24),new T.MeshBasicMaterial({map:BLOB,transparent:true,depthWrite:false}));bl.rotation.x=-Math.PI/2;bl.position.y=.012;this.g.add(bl);this.g.position.set(x,0,z);sc.add(this.g)}
  pose(p){draw(this.c,this.n,p);this.t.needsUpdate=true}}
// ---------- KO'CHA
const S=new T.Scene();S.background=tex(16,512,(g,w,h)=>{const l=g.createLinearGradient(0,0,0,h);l.addColorStop(0,'#3aa0f5');l.addColorStop(.75,'#c8ecff');g.fillStyle=l;g.fillRect(0,0,w,h)});
light(S,'#d6ecff','#c9a184',2.1,'#fff0cf',2.7,7,13,11,20);
const pave=tex(256,256,(g)=>{g.fillStyle='#e3cdb4';g.fillRect(0,0,256,256);for(let i=0;i<4;i++)for(let j=0;j<4;j++){g.fillStyle=['#e8d4bd','#ddc5aa','#e4ceb4'][(i*2+j*3)%3];g.fillRect(i*64+2,j*64+2,60,60)}},16,3);
const flr=(sc,w,d,x,z,y,m)=>{const p=new T.Mesh(new T.PlaneGeometry(w,d),m);p.rotation.x=-Math.PI/2;p.position.set(x,y,z);p.receiveShadow=true;sc.add(p)};
flr(S,64,12,0,3,0,mat('#fff',{map:pave}));flr(S,64,7,0,-6.5,-.12,mat('#5d6178'));flr(S,64,8,0,-13.6,0,mat('#fff',{map:pave}));
box(S,64,.14,.25,0,-.06,-3.1,'#f4ead8');box(S,64,.14,.25,0,-.06,-9.9,'#f4ead8');for(let i=-16;i<17;i++)box(S,1.1,.01,.14,i*2,-.115,-6.5,'#fff');
let bx=-21;for(const[n,h,w]of[['townhouse-row',6.4,8.6],['brick-bakery-shop',6.4,5.4],['art-deco-apartment-building',11,6.2],['corner-cafe-building',7,6.4],['brick-apartment-building',10,7.6],['townhouse-row',6.4,8.6]]){put(S,n,h,bx+w/2,0,-15.2);bx+=w+.1}
for(let i=0;i<7;i++)put(S,'city-block-corner-building',15+i%3*3,-27+i*9,0,-29,0,['#ffd9c2','#cfe3ff','#ffe9b8'][i%3]);
for(const x of[-12,-4.6,6.4,14])put(S,'cartoon-round-oak-tree',3.8,x,0,-10.8,x);
put(S,'victorian-street-lamp',3.3,-4.1,0,-2.5);put(S,'victorian-street-lamp',3.3,5.2,0,-2.5);put(S,'park-bench',.95,3.1,0,-1.9);put(S,'city-commuter-bicycle',1.05,-3.1,0,-2.1);const cat=put(S,'orange-tabby-cat',.5,2.9,.46,-1.75);
const taxi=put(S,'cartoon-taxi',1.75,0,-.12,-5,Math.PI/2),car=put(S,'1980s-boxy-sedan',1.45,0,-.12,-8.1,-Math.PI/2,'#ff6a5e');
const sH=new Actor(S,'hero',0,0,1.5,14),sG=new Actor(S,'girl',1.4,-.25,1.42);
// ---------- SINF
const C=new T.Scene();C.background=new T.Color('#9fdcff');light(C,'#fff3e0','#c98a6a',1.9,'#ffe6b8',2.5,9,7.5,4,9);
const wood=tex(512,512,g=>{for(let i=0;i<8;i++){g.fillStyle=['#d8925a','#cf8650','#df9b63'][i%3];g.fillRect(0,i*64,512,64);g.fillStyle='rgba(90,35,20,.4)';g.fillRect(0,i*64,512,3);g.fillRect((i*197)%512,i*64,3,64)}},3,3);
{const ce=new T.Mesh(new T.PlaneGeometry(12,10),new T.MeshBasicMaterial({color:'#ffe9c9'}));ce.rotation.x=Math.PI/2;ce.position.set(0,3.8,0);C.add(ce)}
flr(C,12,11,0,0,0,mat('#fff',{map:wood}));
const wall='#ffc765',low='#1f9c8c';box(C,12,2.6,.2,0,2.5,-4.6,wall);box(C,12,1.2,.22,0,.6,-4.6,low);box(C,12,.09,.3,0,1.22,-4.55,'#fff2da');
box(C,.2,3.8,10,-6,1.9,0,wall);box(C,.22,1.2,10,-6,.6,0,low);
for(let i=0;i<4;i++)box(C,.2,3.8,.5,6,1.9,-4.4+i*2.6,wall);box(C,.2,1.2,10,6,.6,0,low);box(C,.2,.7,10,6,3.5,0,wall);
box(C,5.2,2,.08,0,2.25,-4.46,'#b06a37');box(C,4.95,1.78,.1,0,2.25,-4.45,mat('#fff',{map:tex(1024,368,g=>{g.fillStyle='#1d6b4f';g.fillRect(0,0,1024,368);g.strokeStyle=g.fillStyle='#eafff2';g.lineWidth=5;g.font='bold 74px sans-serif';g.fillText('2 × (9 − 4) = ?',70,130);g.beginPath();g.moveTo(720,300);g.lineTo(930,300);g.lineTo(720,90);g.closePath();g.stroke();g.beginPath();g.arc(180,265,52,0,7);g.stroke();g.strokeRect(300,215,100,100)})}));
put(C,'round-classroom-wall-clock',.62,3.4,2.75,-4.42);put(C,'wooden-bookshelf',2.1,-5.0,0,-4.15);
['#ef5a4c','#ffb52e','#36b37e','#3f8ef0','#9a5fd6'].forEach((c,i)=>{const l=put(C,'metal-school-locker',1.85,-5.55,0,-2.7+i*.72,Math.PI/2,c);l.traverse(m=>{if(m.isMesh)m.material.map=null})});
box(C,1.9,.08,.75,-1.9,.86,-3.2,'#b8713c');box(C,1.75,.8,.08,-1.9,.44,-2.9,'#cf8650');put(C,'desk-globe',.62,-2.5,.9,-3.2);
const seats=[[-3.1,-.9,'kidA'],[-1,-.9,'kidB'],[1.1,-.9,'kidC'],[3.2,-.9,'kidA'],[-3.1,1.2,'kidC'],[-1,1.2,'hero'],[1.1,1.2,'girl'],[3.2,1.2,'kidB']];
const act=seats.map(([x,z,n])=>{put(C,'school-desk-and-chair',.86,x,0,z-.2,0);return new Actor(C,n,x,z-.33,1.42,n==='hero'||n==='girl'?14:9)});
const cH=act[5],cG=act[6];
const tch=new Actor(C,'teacher',-.35,-3.5,1.72,10);
// ---------- KADRLAR
const cam=new T.PerspectiveCamera(35,W/H,.1,120),L=(a,b,t)=>a+(b-a)*t,ez=t=>t*t*(3-2*t),cl=t=>Math.max(0,Math.min(1,t));
const shot=(p0,p1,t0,t1,f,t)=>{t=ez(cl(t));cam.fov=f;cam.position.set(...p0.map((v,i)=>L(v,p1[i],t)));cam.lookAt(...t0.map((v,i)=>L(v,t1[i],t)));cam.updateProjectionMatrix()};
const face=(a)=>{a.g.rotation.y=Math.atan2(cam.position.x-a.g.position.x,cam.position.z-a.g.position.z)*.85};
const talk=t=>({mouth:'talk',open:.25+.75*Math.abs(Math.sin(t*13)*Math.sin(t*5.3+1))});
const out=document.createElement('canvas');out.width=W;out.height=H;const og=out.getContext('2d');
window.renderFrame=f=>{const t=f/FPS;let sc;
  taxi.position.x=-15+t*7.5;car.position.x=11-t*4;
  if(t<2.4){sc=S;const u=t/2.4;sH.g.visible=sG.g.visible=true;sH.g.position.set(L(-1.9,-.25,u),0,.4);sG.g.position.set(L(-.6,1.05,u),0,.1);shot([1.6,1.75,8.4],[.4,1.25,5.6],[.2,1.7,-2],[.35,1.05,0],35,u);
    const w=t*8.5;sH.pose({walk:w,lh:[-13+Math.sin(w)*7,28],rh:[13+Math.sin(w)*-7,28],look:[.7,.1],mouth:'smile',tilt:Math.sin(w)*.03});sG.pose({walk:w+1.2,lh:[-15,27+Math.sin(w)*3],rh:[18,52+Math.sin(t*9)*3],rt:'open',look:[-.7,0],...talk(t),sway:Math.sin(w)});}
  else if(t<4){sc=S;const u=(t-2.4)/1.6,q=cl((t-2.75)*8);sH.g.position.set(-.25,0,.4);sG.g.visible=false;shot([-.1,1.15,3.7],[-.2,1.13,2.7],[-.2,1.02,0],[-.22,1.05,0],32,u);
    sH.pose(q<.5?{look:[.6,0],mouth:'smile'}:{eye:1.35,browY:3.2,mouth:'o',look:[.15,.1],lh:[-19,63],rh:[19,63],front:1,lt:'open',rt:'open',bob:Math.max(0,3-(t-2.8)*12),tilt:Math.sin(t*38)*.012});}
  else if(t<6.4){sc=C;const u=(t-4)/2.4;shot([3.4,2.35,6.4],[1.5,2.05,4.9],[-.3,1.1,-2],[.1,1.15,-2.4],40,u);
    tch.pose({lh:[-26,66+Math.sin(t*6)*2],lt:'point',rh:[17,34+Math.sin(t*9)*3],rt:'open',look:[-.3,-.2],...talk(t),brow:.4});
    act.forEach((a,i)=>a.pose({look:[Math.sin(i*2.1+t)*.7,.1],mouth:['smile','flat','o','smile','flat','smirk','smile','flat'][i],blink:((t*1.0+i*.37)%2.1)<.1,lh:[-12,40],rh:i===5||i===2?[29,69+Math.sin(t*10)*3]:[12,40],rt:i===5||i===2?'open':0,sway:Math.sin(t*3),bob:Math.sin(t*3+i)*.6}))}
  else{sc=C;const u=(t-6.4)/1.6;shot([.15,1.4,5.0],[.05,1.32,4.3],[.05,1.02,.4],[.05,1.05,.4],34,u);
    act.forEach((a,i)=>a.pose({look:[Math.sin(i)*.6,0],lh:[-12,40],rh:[12,40],mouth:'flat'}));tch.pose({lh:[-17,30],rh:[17,30],look:[0,0],mouth:'flat'});
    cG.pose({lh:[-19,56],lt:'point',rh:[12,38],look:[-1,.05],...talk(t),brow:.2,tilt:.1,sway:Math.sin(t*4)*.6});cH.pose({look:[t<7.1?1:.1,0],mouth:t<7.1?'flat':'smirk',eye:t<7.1?1:.72,browR:t<7.1?0:3,lh:[-12,38],rh:[12,38],tilt:-.05,blink:t>7&&t<7.12})}
  for(const a of sc===S?[sH,sG]:[...act,tch])face(a);
  R.render(sc,cam);og.filter='saturate(1.22) contrast(1.05)';og.drawImage(cv,0,0);og.filter='none';const v=og.createRadialGradient(W/2,H/2,H*.55,W/2,H/2,W*.62);v.addColorStop(0,'rgba(40,0,70,0)');v.addColorStop(1,'rgba(40,0,70,.28)');og.fillStyle=v;og.fillRect(0,0,W,H)};
window.grab=q=>out.toDataURL('image/jpeg',q);window.ready=1;
