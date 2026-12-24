// O'zimizning personajlar: 2D canvas kartalar. Birliklar: bo'y ~100, y yuqoriga.
const INK='#2a1530';
export const CAST={
  hero:{skin:'#ffe0c2',hair:'#2b1c24',style:'doppi',top:'#ef4136',top2:'#fff3e0',pants:'#25506b',shoe:'#fff',cut:'zip'},
  girl:{skin:'#ffd3ad',hair:'#5a2a1c',style:'braids',top:'#8a4fd0',top2:'#ffd34d',pants:'#3b2a63',shoe:'#ff7bac',cut:'dress'},
  teacher:{skin:'#ffd9bd',hair:'#8d8794',style:'bald',top:'#2f8f6b',top2:'#fff',pants:'#54463f',shoe:'#3a2723',cut:'vest',glasses:1,stache:1},
  kidA:{skin:'#e9b68c',hair:'#1f1722',style:'curly',top:'#ffb52e',top2:'#fff',pants:'#2f5d8a',shoe:'#fff',cut:'tee'},
  kidB:{skin:'#ffe3cc',hair:'#d9772b',style:'bob',top:'#35b4c4',top2:'#fff',pants:'#444',shoe:'#fff',cut:'tee',glasses:1},
  kidC:{skin:'#f7cda6',hair:'#3a2320',style:'short',top:'#66b447',top2:'#fff',pants:'#444',shoe:'#fff',cut:'tee'},
};
function path(g,f,fill,lw=1.5){g.beginPath();f(g);if(fill){g.fillStyle=fill;g.fill()}if(lw){g.lineWidth=lw;g.strokeStyle=INK;g.stroke()}}
function limb(g,pts,w,col){g.lineCap='round';g.lineJoin='round';for(const[k,c]of[[w+3,INK],[w,col]]){g.beginPath();g.moveTo(...pts[0]);g.quadraticCurveTo(...pts[1],...pts[2]);g.lineWidth=k;g.strokeStyle=c;g.stroke()}}
function elbow(a,b,l,s){const dx=b[0]-a[0],dy=b[1]-a[1],d=Math.hypot(dx,dy)||1,h=Math.sqrt(Math.max(0,l*l-d*d/4))*1.3;return[(a[0]+b[0])/2-dy/d*h*s,(a[1]+b[1])/2+dx/d*h*s]}
function hand(g,x,y,skin,type,s){g.save();g.translate(x,y);g.scale(s,1);
  if(type==='open'){for(const a of[-.75,-.25,.25,.75]){const c=[Math.sin(a)*7.6,Math.cos(a)*7.6];limb(g,[[0,0],[c[0]/2,c[1]/2],c],2.5,skin)}limb(g,[[0,0],[3,0],[6.6,1]],2.5,skin)}
  if(type==='point'){limb(g,[[0,0],[2,4],[3,9.5]],2.7,skin)}
  path(g,g=>g.ellipse(0,0,4.6,4.4,0,0,7),skin);
  if(type!=='open')path(g,g=>{g.moveTo(-2.2,-1.2);g.lineTo(-.6,-1.4);g.moveTo(-2.2,1);g.lineTo(-.6,.9)},null,1);
  g.restore()}
export function draw(cv,name,p={}){
  const c=CAST[name],g=cv.getContext('2d'),k=cv.width/110;g.setTransform(1,0,0,1,0,0);g.clearRect(0,0,cv.width,cv.height);
  g.setTransform(k,0,0,-k,cv.width/2,cv.height-4*k);g.lineCap=g.lineJoin='round';
  const w=p.walk??null,bob=(p.bob||0)+(w!=null?Math.abs(Math.sin(w))*1.8:0),tilt=p.tilt||0,L=p.look||[0,0];
  // oyoqlar
  for(const s of[-1,1]){const sw=w!=null?Math.sin(w)*s:0,fx=s*6+sw*8,fy=w!=null?Math.max(0,Math.cos(w)*s)*5+2:2;
    limb(g,[[s*5,28+bob],[s*6+sw*4+1.5,15+bob],[fx,fy+2]],7,c.pants);
    path(g,g=>{g.ellipse(fx+(w!=null?2:s*1.5),fy,6,3.2,0,0,7)},c.shoe)}
  g.save();g.translate(0,bob);
  const sh=[[-11,48],[11,48]],lh=p.lh||[-17,27],rh=p.rh||[17,27];
  const sleeve=c.top;const arm=(i,h,t)=>{limb(g,[sh[i],elbow(sh[i],h,12.5,i?1:-1),h],7,sleeve);const a=sh[i],e=elbow(a,h,12.5,i?1:-1);hand(g,h[0],h[1],c.skin,t,i?1:-1)};
  
  // tana
  const body=g=>{if(c.cut==='dress'){g.moveTo(-10,53);g.quadraticCurveTo(-14,40,-18,21);g.quadraticCurveTo(0,17,18,21);g.quadraticCurveTo(14,40,10,53);g.closePath()}else{g.moveTo(-9,54);g.quadraticCurveTo(-15,52,-14.5,42);g.lineTo(-13.5,25);g.quadraticCurveTo(0,21.5,13.5,25);g.lineTo(14.5,42);g.quadraticCurveTo(15,52,9,54);g.closePath()}};
  path(g,body,c.top,0);g.save();g.beginPath();body(g);g.clip();
  g.fillStyle='rgba(60,10,70,.2)';g.fillRect(7,15,20,45);
  if(c.cut==='zip'){g.fillStyle=c.top2;g.fillRect(-20,37,40,5);path(g,g=>{g.moveTo(0,56);g.lineTo(0,20)},null,1.2);path(g,g=>{g.moveTo(-11,27);g.lineTo(-6,33);g.moveTo(11,27);g.lineTo(6,33)},null,1.2);g.fillStyle=c.top2;g.fillRect(-20,20,40,4.2)}
  if(c.cut==='dress'){g.fillStyle=c.top2;g.fillRect(-20,33,40,3);for(let i=-2;i<3;i++){g.beginPath();g.arc(i*6.5,26,1.4,0,7);g.fill()}}
  if(c.cut==='vest'){path(g,g=>{g.moveTo(-6,56);g.lineTo(0,40);g.lineTo(6,56)},'#fff',1.2);path(g,g=>{g.moveTo(-2,52);g.lineTo(2,52);g.lineTo(1.4,42);g.lineTo(0,39);g.lineTo(-1.4,42);g.closePath()},'#d8402f',1);path(g,g=>{g.moveTo(0,39);g.lineTo(0,20)},null,1);}
  if(c.cut==='tee'){g.fillStyle=c.top2;g.fillRect(-20,33,40,3.4);g.fillRect(-20,28,40,1.6)}
  g.restore();path(g,body,null);
  if(!p.front){arm(0,lh,p.lt);arm(1,rh,p.rt)}
  // bosh
  g.save();g.translate(0,53);g.rotate(tilt);g.translate(0,20);const tx=L[0]*3;
  const head=g=>{g.moveTo(0,19);g.bezierCurveTo(17,19,22,10,21,-2);g.bezierCurveTo(20,-15,11,-19,0,-19);g.bezierCurveTo(-11,-19,-20,-15,-21,-2);g.bezierCurveTo(-22,10,-17,19,0,19)};
  const H=c.hair;
  if(c.style==='braids')for(const s of[-1,1]){for(let i=0;i<5;i++)path(g,g=>g.ellipse(s*(21+Math.sin(i*.8)*2.5+(p.sway||0)*i*.5),-6-i*6,4.6-i*.3,4,0,0,7),H);path(g,g=>g.ellipse(s*(23+(p.sway||0)*2.4),-33,2.6,3.4,0,0,7),c.top2)}
  if(c.style==='bob')path(g,g=>{g.moveTo(-23,8);g.quadraticCurveTo(-28,-16,-21,-20);g.lineTo(21,-20);g.quadraticCurveTo(28,-16,23,8);g.closePath()},H);
  if(c.style==='curly')for(let i=0;i<13;i++){const a=i/12*3.7-.28;path(g,g=>g.arc(Math.cos(a)*21,Math.sin(a)*17+4,7.5,0,7),H)}
  for(const s of[-1,1])path(g,g=>g.ellipse(s*21,-3,3.6,4.6,0,0,7),c.skin);
  path(g,head,c.skin,0);g.save();g.beginPath();head(g);g.clip();g.fillStyle='rgba(190,70,90,.16)';g.beginPath();g.ellipse(26,-6,15,30,.15,0,7);g.fill();
  g.fillStyle='rgba(255,95,95,.33)';for(const s of[-1,1]){g.beginPath();g.ellipse(s*13+tx,-8.5,4,2.4,0,0,7);g.fill()}
  if(c.style==='doppi')path(g,g=>{g.moveTo(-24,4);g.quadraticCurveTo(-17,7,-15,12);g.lineTo(15,12);g.quadraticCurveTo(17,7,24,4);g.lineTo(24,24);g.lineTo(-24,24)},H,1.2);
  if(c.style==='short')path(g,g=>{g.moveTo(-24,2);g.lineTo(-17,11);g.lineTo(-10,7);g.lineTo(-4,12);g.lineTo(3,7);g.lineTo(10,12);g.lineTo(17,8);g.lineTo(24,2);g.lineTo(24,24);g.lineTo(-24,24)},H,1.2);
  if(c.style==='braids')path(g,g=>{g.moveTo(-24,0);g.quadraticCurveTo(-8,6,0,17);g.quadraticCurveTo(8,6,24,0);g.lineTo(24,24);g.lineTo(-24,24)},H,1.2);
  if(c.style==='bob')path(g,g=>{g.moveTo(-24,6);g.quadraticCurveTo(0,10,24,6);g.lineTo(24,24);g.lineTo(-24,24)},H,1.2);
  if(c.style==='curly')for(let i=-2;i<3;i++)path(g,g=>g.arc(i*8,16-Math.abs(i),6.5,0,7),H,1.2);
  g.restore();path(g,head,null);
  if(c.style==='bald')for(const s of[-1,1])for(let i=0;i<3;i++)path(g,g=>g.ellipse(s*(21+i%2*2),2+i*4.5,5,4,s*.5,0,7),H,1.2);
  if(c.style==='doppi'){const cap=g=>{g.moveTo(-18.5,12);g.quadraticCurveTo(0,8.5,18.5,12);g.lineTo(15,25);g.quadraticCurveTo(0,29.5,-15,25);g.closePath()};path(g,cap,'#1d1b2e');g.save();g.beginPath();cap(g);g.clip();g.strokeStyle='#fff';g.fillStyle='#fff';g.lineWidth=1;g.beginPath();g.moveTo(-20,14);g.quadraticCurveTo(0,10.6,20,14);g.stroke();
    for(const x of[-10.5,0,10.5]){g.save();g.translate(x,19.4-Math.abs(x)*-.05);g.rotate(-.5);g.beginPath();g.moveTo(-3.4,-2.4);g.bezierCurveTo(-3.4,3.4,3,4,2.6,1);g.bezierCurveTo(2.2,-.6,0,0,.6,1.2);g.bezierCurveTo(-1.8,1,-1.4,-3.8,-3.4,-2.4);g.fill();g.restore()}g.restore()}
  // yuz
  const eo=(p.eye??1)*(p.blink?0.08:1),ex=c.glasses?8.2:8;
  for(const s of[-1,1]){const x=s*ex+tx,y=-1+L[1]*1.5;
    if(eo<.15)path(g,g=>{g.moveTo(x-4.6,y);g.quadraticCurveTo(x,y-2.4,x+4.6,y)},null,1.7);
    else{const E=g=>g.ellipse(x,y,5.6,Math.min(8,6.6*eo),0,0,7);path(g,E,'#fff',0);g.save();g.beginPath();E(g);g.clip();const r=p.eye>1.15?2.7:4,ix=x+L[0]*2,iy=y+L[1]*2;g.fillStyle='#5b2f1f';g.beginPath();g.arc(ix,iy,r,0,7);g.fill();g.fillStyle='#160b14';g.beginPath();g.arc(ix,iy,r*.62,0,7);g.fill();g.fillStyle='#fff';g.beginPath();g.arc(ix+1.2,iy+1.5,r*.32,0,7);g.fill();if(eo<.8){g.fillStyle=c.skin;g.fillRect(x-7,y+5*eo,14,9);path(g,g=>{g.moveTo(x-6,y+5*eo);g.lineTo(x+6,y+5*eo)},null,1.3)}g.restore();path(g,E,null,1.4)}
    const by=y+9.6+(p.browY||0)+(s===1?(p.browR||0):0),ba=(p.brow||0)*s;path(g,g=>{g.moveTo(x-4.6,by-ba*2.2*-1*-1);g.quadraticCurveTo(x,by+1.4,x+4.6,by+ba*2.2)},null,2.4);
    if(c.glasses)path(g,g=>g.ellipse(x,y,7.6,8,0,0,7),'rgba(190,230,255,.18)',1.6)}
  if(c.glasses)path(g,g=>{g.moveTo(-ex+7.6+tx,-1);g.lineTo(ex-7.6+tx,-1)},null,1.6);
  const m=p.mouth||'smile',mx=tx*1.2;
  if(c.stache)path(g,g=>{g.moveTo(mx,-7.5);g.bezierCurveTo(mx+4,-5.6,mx+9,-7,mx+10.5,-11.5);g.quadraticCurveTo(mx+4,-9.6,mx,-10.8);g.quadraticCurveTo(mx-4,-9.6,mx-10.5,-11.5);g.bezierCurveTo(mx-9,-7,mx-4,-5.6,mx,-7.5)},H,1.2);
  else path(g,g=>{g.moveTo(mx-1.2,-7.4);g.quadraticCurveTo(mx+.4,-8.6,mx+1.5,-7.2)},null,1.2);
  if(m==='smile')path(g,g=>{g.moveTo(mx-4.5,-11.5);g.quadraticCurveTo(mx,-15,mx+4.5,-11.5)},null,1.7);
  if(m==='flat')path(g,g=>{g.moveTo(mx-3.4,-13);g.lineTo(mx+3.4,-13)},null,1.7);
  if(m==='smirk')path(g,g=>{g.moveTo(mx-4,-13);g.quadraticCurveTo(mx+3,-15,mx+6,-10.3)},null,1.7);
  if(m==='o')path(g,g=>g.ellipse(mx,-13,3,4,0,0,7),'#7a1d2c');
  if(m==='talk'||m==='grin'){const o=m==='grin'?1:(p.open??.5);const M=g=>{g.moveTo(mx-5.5,-10.8);g.quadraticCurveTo(mx,-11.8,mx+5.5,-10.8);g.quadraticCurveTo(mx+4,-11.5-6*o,mx,-11.8-6*o);g.quadraticCurveTo(mx-4,-11.5-6*o,mx-5.5,-10.8)};path(g,M,'#7a1d2c',0);g.save();g.beginPath();M(g);g.clip();g.fillStyle='#ff8a8a';g.beginPath();g.ellipse(mx,-12.5-6*o,4,2.6,0,0,7);g.fill();g.fillStyle='#fff';g.fillRect(mx-6,-12.4,12,2);g.restore();path(g,M,null,1.5)}
  g.restore();if(p.front){arm(0,lh,p.lt);arm(1,rh,p.rt)}g.restore();
}
