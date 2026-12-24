// 2-uslub: oq dumaloq bosh, binafsha kontur, bo'g'imli qo'llar. Birlik: bo'y ~200, y pastga, oyoq y=0.
const INK='#2a1470',DK='#2b1168';
export const CAST={
 hero:{hair:'#2c1a4d',style:'doppi',top:'#e8352f',topL:'#ff6a55',topD:'#a81845',trim:'#fff1dc',pants:'#2f3768',pantsL:'#4a5590',shoe:'#fff',cut:'jacket'},
 girl:{hair:'#6b2f1f',hairL:'#a4532f',style:'braids',top:'#12a08c',topL:'#46cdb2',topD:'#0b6a77',trim:'#ffc93c',pants:'#4a2f7a',pantsL:'#6b4ba6',shoe:'#ff8fb0',cut:'dress'}};
const P=(g,f,fill,lw=2,st=INK)=>{g.beginPath();f(g);if(fill){g.fillStyle=fill;g.fill()}if(lw){g.lineWidth=lw;g.strokeStyle=st;g.stroke()}};
function seg(g,a,b,wa,wb,c,hi,sh){const an=Math.atan2(b[1]-a[1],b[0]-a[0]),l=Math.hypot(b[0]-a[0],b[1]-a[1]);g.save();g.translate(...a);g.rotate(an);
 const f=g=>{g.moveTo(0,-wa);g.lineTo(l,-wb);g.arc(l,0,wb,-Math.PI/2,Math.PI/2);g.lineTo(0,wa);g.arc(0,0,wa,Math.PI/2,Math.PI*1.5);g.closePath()};
 P(g,f,c,0);g.save();g.beginPath();f(g);g.clip();const s=Math.cos(an)>=0?1:-1;
 P(g,g=>{g.moveTo(-wa*.2,-wa*.42*s);g.lineTo(l,-wb*.42*s)},null,wa*.42,hi);P(g,g=>{g.moveTo(-wa,wa*.95*s);g.lineTo(l+wb,wb*.95*s)},null,wa*.6,sh);g.restore();P(g,f,null,2);g.restore()}
function hand(g,x,y,rot,side,type,cuff){g.save();g.translate(x,y);g.rotate(rot);g.scale(side,1);const W='#fff',S='#d9cdf3';
 const fin=(a,l,w=2.5,ox=0,oy=5)=>{const X=ox+Math.sin(a)*l,Y=oy+Math.cos(a)*l;g.lineCap='round';for(const[k,c]of[[w*2+3.2,INK],[w*2,W]]){g.beginPath();g.moveTo(ox,oy);g.lineTo(X,Y);g.lineWidth=k;g.strokeStyle=c;g.stroke()}};
 if(type==='open'){fin(-.55,9,2.4,-3.5,5);fin(-.2,11.5,2.5,-1.3,6);fin(.12,11.5,2.5,1.2,6);fin(.45,9.5,2.4,3.6,5);fin(-1.35,8,2.6,-3,1)}
 if(type==='point'){fin(.05,15,2.6,2.6,4);fin(-1.2,6,2.6,-3,2)}
 P(g,g=>g.ellipse(0,2,7,7.6,0,0,7),W);g.save();g.beginPath();g.ellipse(0,2,6.2,6.8,0,0,7);g.clip();P(g,g=>g.ellipse(7,5,5,9,0,0,7),S,0);g.restore();
 if(type!=='open')for(let i=0;i<(type==='point'?2:3);i++)P(g,g=>g.ellipse(-3.4+i*3.4,7.4,2,3.3,0,0,7),W,1.6);
 if(!type)P(g,g=>g.ellipse(-5.2,2,2.4,4,.5,0,7),W,1.6);
 g.restore();P(g,g=>{g.save();g.translate(x,y);g.rotate(rot);g.roundRect(-7.6,-9,15.2,6.4,2.6);g.restore()},cuff)}
export function draw(cv,name,p={}){const c=CAST[name],g=cv.getContext('2d'),k=cv.height/215;g.setTransform(1,0,0,1,0,0);g.clearRect(0,0,cv.width,cv.height);g.setTransform(k,0,0,k,cv.width/2,cv.height-7*k);g.lineCap=g.lineJoin='round';
 const w=p.walk??null,bob=(p.bob||0)-(w!=null?Math.abs(Math.cos(w))*2.5:0),L=p.look||[0,0];
 for(const s of[-1,1]){const sw=w!=null?Math.sin(w)*s:0,up=w!=null?Math.max(0,Math.cos(w)*s)*9:0,h=[s*9,-62+bob],n=[s*9.5+sw*7+s*.5,-33-up*.4],f=[s*10+sw*13,-8-up];
  seg(g,h,n,9,7.6,c.pants,c.pantsL,'#1d1650');seg(g,n,f,7.6,6.8,c.pants,c.pantsL,'#1d1650');
  P(g,g=>{const x=f[0],y=f[1]+8;g.moveTo(x-8,y);g.quadraticCurveTo(x-9,y-10,x-1,y-10);g.quadraticCurveTo(x+s*4+3,y-9,x+9+s*2,y-4);g.quadraticCurveTo(x+11+s*2,y,x+8,y);g.closePath()},c.shoe);P(g,g=>{g.moveTo(f[0]-8,f[1]+5);g.lineTo(f[0]+9+s*2,f[1]+5)},null,1.5)}
 g.save();g.translate(0,bob);
 const sh=[[-20,-104],[20,-104]],hd=[p.lh||[-30,-52],p.rh||[30,-52]],ty=[p.lt,p.rt];
 const arm=i=>{const s=i?1:-1,a=sh[i],h=hd[i],l=27,dx=h[0]-a[0],dy=h[1]-a[1],d=Math.min(Math.hypot(dx,dy)||1,2*l-.5),q=Math.sqrt(l*l-d*d/4),nx=-dy/Math.hypot(dx,dy),ny=dx/Math.hypot(dx,dy),e=[a[0]+dx/2+nx*q*(i?-1:1)*(p.flip?-1:1),a[1]+dy/2+ny*q*(i?-1:1)*(p.flip?-1:1)];
  if((i?1:-1)*(e[0]-a[0]-dx/2)<0&&!p.flip){e[0]=a[0]+dx/2-nx*q*(i?-1:1);e[1]=a[1]+dy/2-ny*q*(i?-1:1)}
  seg(g,a,e,9.4,8,c.top,c.topL,c.topD);if(c.cut==='jacket'){const m=[(a[0]*.45+e[0]*.55),(a[1]*.45+e[1]*.55)],an=Math.atan2(e[1]-a[1],e[0]-a[0]);g.save();g.translate(...m);g.rotate(an);P(g,g=>g.rect(-2.6,-8,5.2,16),c.trim,1.3);g.restore()}
  seg(g,e,h,8.2,7,c.top,c.topL,c.topD);const r=Math.atan2(h[1]-e[1],h[0]-e[0])-Math.PI/2;hand(g,h[0]+Math.cos(r+Math.PI/2)*8,h[1]+Math.sin(r+Math.PI/2)*8,r,-s,ty[i],c.trim)};
 const body=c.cut==='dress'?g=>{g.moveTo(-15,-115);g.quadraticCurveTo(-23,-112,-20,-90);g.quadraticCurveTo(-22,-66,-31,-48);g.quadraticCurveTo(0,-40,31,-48);g.quadraticCurveTo(22,-66,20,-90);g.quadraticCurveTo(23,-112,15,-115);g.closePath()}:g=>{g.moveTo(-14,-116);g.quadraticCurveTo(-26,-113,-25,-96);g.lineTo(-23,-59);g.quadraticCurveTo(0,-53,23,-59);g.lineTo(25,-96);g.quadraticCurveTo(26,-113,14,-116);g.closePath()};
 if(!p.front){arm(0);arm(1)}
 const bg=g.createLinearGradient(-26,0,28,0);bg.addColorStop(0,c.topL);bg.addColorStop(.35,c.top);bg.addColorStop(1,c.topD);P(g,body,bg,0);g.save();g.beginPath();body(g);g.clip();
 g.fillStyle='rgba(42,10,90,.28)';g.beginPath();g.ellipse(0,-113,25,11,0,0,7);g.fill();
 if(c.cut==='jacket'){P(g,g=>g.rect(-32,-92,64,10),c.trim,1.4);for(let i=-4;i<5;i++)P(g,g=>{const x=i*6.4;g.moveTo(x,-91);g.lineTo(x+2.6,-87);g.lineTo(x,-83);g.lineTo(x-2.6,-87);g.closePath()},i%2?'#2a3fb0':'#ffb22e',0);P(g,g=>g.rect(-32,-64,64,12),c.trim,1.6);for(let x=-24;x<26;x+=4)P(g,g=>{g.moveTo(x,-63);g.lineTo(x,-54)},null,.9);P(g,g=>{g.moveTo(0,-118);g.lineTo(0,-54)},null,2);for(const s of[-1,1])P(g,g=>{g.moveTo(s*19,-79);g.lineTo(s*10,-68)},null,2)}
 else{P(g,g=>g.rect(-32,-82,64,6.5),c.trim,1.6);for(let i=-3;i<4;i++)P(g,g=>{const x=i*8.5;g.moveTo(x,-61);g.lineTo(x+3,-55.5);g.lineTo(x,-50);g.lineTo(x-3,-55.5);g.closePath()},c.trim,1)}
 g.restore();P(g,body,null,2.2);
 if(c.cut==='jacket'){P(g,g=>{g.moveTo(-17,-114);g.quadraticCurveTo(0,-101,17,-114);g.quadraticCurveTo(12,-121,0,-121);g.quadraticCurveTo(-12,-121,-17,-114)},c.trim,2)}
 // bosh
 g.save();g.translate(0,-114);g.rotate(p.tilt||0);g.translate(0,-33);const r=36,tx=L[0]*6,H=c.hair;
 if(c.style==='braids'){P(g,g=>g.ellipse(0,-4,41,40,0,0,7),H,2.2);for(const s of[-1,1]){for(let i=0;i<6;i++){const X=s*(36+Math.sin(i*.7)*3+(p.sway||0)*i*.6),Y=14+i*9.5;P(g,g=>g.ellipse(X,Y,8-i*.55,6.6,s*.35,0,7),H,2);P(g,g=>{g.moveTo(X-3.5,Y-2.5);g.quadraticCurveTo(X,Y-4.6,X+3.5,Y-2.5)},null,1.8,c.hairL)}P(g,g=>g.ellipse(s*(36.5+(p.sway||0)*3.4),70,4.6,6,0,0,7),c.trim)}}
 if(c.style==='doppi')P(g,g=>{g.moveTo(-r-1.5,6);g.quadraticCurveTo(-r-6,-20,-26,-32);g.lineTo(26,-32);g.quadraticCurveTo(r+6,-20,r+1.5,6);g.closePath()},H,2.2);
 const hg=g.createRadialGradient(-8,-6,8,0,0,r);hg.addColorStop(0,'#fff');hg.addColorStop(.78,'#fdfaff');hg.addColorStop(1,'#d5c6ee');const F=g=>g.arc(0,0,r,0,7);P(g,F,hg,0);g.save();g.beginPath();F(g);g.clip();
 if(c.style==='doppi')P(g,g=>{g.moveTo(-40,-9);g.quadraticCurveTo(-33,-12,-30,-20);g.lineTo(30,-20);g.quadraticCurveTo(33,-12,40,-9);g.lineTo(40,-44);g.lineTo(-40,-44)},H,2);
 if(c.style==='braids'){P(g,g=>{g.moveTo(-42,2);g.quadraticCurveTo(-18,-8,-3,-29);g.quadraticCurveTo(16,-10,42,0);g.lineTo(42,-44);g.lineTo(-42,-44)},H,2.2);for(const q of[[-30,-14,-14,-25],[14,-22,30,-13]])P(g,g=>{g.moveTo(q[0],q[1]);g.quadraticCurveTo((q[0]+q[2])/2,-24,q[2],q[3])},null,2.2,c.hairL)}
 g.restore();P(g,F,null,2.4);
 if(c.style==='doppi'){const cap=g=>{g.moveTo(-34,-17);g.quadraticCurveTo(0,-25,34,-17);g.lineTo(28,-42);g.quadraticCurveTo(0,-51,-28,-42);g.closePath()};const q=g.createLinearGradient(-34,0,34,0);q.addColorStop(0,'#3b3470');q.addColorStop(.4,'#1f1a45');q.addColorStop(1,'#130d30');P(g,cap,q,0);g.save();g.beginPath();cap(g);g.clip();P(g,g=>{g.moveTo(-36,-20.5);g.quadraticCurveTo(0,-28.5,36,-20.5)},null,1.8,'#fff');P(g,g=>{g.moveTo(-32,-40);g.quadraticCurveTo(0,-48,32,-40)},null,1.2,'#fff');
  for(const x of[-20,0,20]){g.save();g.translate(x,-33.5+Math.abs(x)*.12);g.rotate(x*.008);g.scale(1.75,1.75);P(g,g=>{g.moveTo(-3.2,3);g.bezierCurveTo(-4,-3.6,3.4,-4.4,3,-.9);g.bezierCurveTo(2.6,.9,.2,.4,.8,-1);g.bezierCurveTo(-1.4,-1,-.6,3.4,-3.2,3)},'#fff',0);g.restore()}g.restore();P(g,cap,null,2.4)}
 // yuz: yaxlit ko'zlar, tekis qovoq
 const lid=p.lid??.42,wide=p.wide||0;for(const s of[-1,1]){const x=s*13.2+tx,y=3+L[1]*4,rx=8+wide*1,ry=9.5+wide*3.5,cut=y-ry+2*ry*lid,sl=(p.angry||0)*s*2.5;
  if(p.shut)P(g,g=>{g.moveTo(x-8,y+1);g.quadraticCurveTo(x,y+(p.shut==='joy'?-8:6),x+8,y+1)},null,2.6,DK);else{
  g.save();g.beginPath();g.moveTo(x-14,cut-sl);g.lineTo(x+14,cut+sl*-1*-1);g.lineTo(x+14,y+20);g.lineTo(x-14,y+20);g.closePath();g.clip();const eg=g.createLinearGradient(0,y-ry,0,y+ry);eg.addColorStop(0,'#1c0a52');eg.addColorStop(1,'#4a2791');P(g,g=>g.ellipse(x,y,rx,ry,0,0,7),eg,0);if(lid<.3){P(g,g=>g.arc(x+3+L[0],y-3.6,2.7,0,7),'#fff',0);P(g,g=>g.arc(x-2.6+L[0],y+3.6,1.4,0,7),'#cdb8ff',0)}else P(g,g=>g.arc(x+3+L[0],cut+4,1.7,0,7),'#fff',0);g.restore();
  if(lid>.1)P(g,g=>{g.moveTo(x-9.6,cut-sl*.8);g.lineTo(x+9.6,cut+sl*.8)},null,2.8,DK);
  if(c.style==='braids')P(g,g=>{const Y=lid>.1?cut:y-ry*.6;g.moveTo(x+s*7.5,Y);g.lineTo(x+s*13,Y-4);g.moveTo(x+s*8,Y+2.4);g.lineTo(x+s*13.4,Y+.4)},null,2,DK)}
  const by=(lid>.1?cut:y-ry)-7-(p.brow||0)-(s>0?(p.browR||0):0);P(g,g=>{g.moveTo(x-8.5,by+(s<0?1.6:-.6)-sl);g.quadraticCurveTo(x,by-3,x+8.5,by+(s<0?-.6:1.6)+sl)},null,3.8,DK);
  g.fillStyle='rgba(255,120,170,.28)';g.beginPath();g.ellipse(s*22+tx*.8,15,5.5,3,0,0,7);g.fill()}
 const X=tx*1.15,Y=19+L[1]*3,m=p.mouth||'smile';
 if(m==='smile')P(g,g=>{g.moveTo(X-6,Y);g.quadraticCurveTo(X,Y+5.5,X+6,Y)},null,2.4,DK);if(m==='smirk')P(g,g=>{g.moveTo(X-5,Y+2.5);g.quadraticCurveTo(X+4,Y+5,X+8,Y-2)},null,2.4,DK);if(m==='sad')P(g,g=>{g.moveTo(X-6,Y+4);g.quadraticCurveTo(X,Y-2,X+6,Y+4)},null,2.4,DK);if(m==='o')P(g,g=>g.ellipse(X,Y+3.5,4.6,6.4,0,0,7),'#5b1450',2.2,DK);
 if(m==='talk'){const o=p.open??1;P(g,g=>{g.moveTo(X-8,Y-1);g.quadraticCurveTo(X,Y+1.5,X+8,Y-1);g.quadraticCurveTo(X+6,Y+11*o,X,Y+11*o);g.quadraticCurveTo(X-6,Y+11*o,X-8,Y-1)},'#5b1450',2.2,DK);P(g,g=>g.ellipse(X,Y+8.4*o,3.6,2*o,0,0,7),'#ff7d9c',0)}
 g.restore();if(p.front){arm(0);arm(1)}g.restore()}
