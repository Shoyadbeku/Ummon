// Personajlar (2-uslub): to'liq parametrli. Birlik ~ 200 = 1.75 m. y pastga, oyoq y=0.
const INK='#2a1470',DK='#2b1168';
const J={topL:'#ff6a55',top:'#e8352f',topD:'#a81845'};
export const CAST={
 hero:{hair:'#2c1a4d',style:'doppi',...J,trim:'#fff1dc',pants:'#2f3768',pantsL:'#4a5590',shoe:'#fff',cut:'jacket'},
 usta:{hair:'#e9e4f5',style:'usta',top:'#2f7d6d',topL:'#58b39c',topD:'#1b4a5c',trim:'#ffcf5c',pants:'#6b5a86',pantsL:'#8c7ba8',shoe:'#5a3a2a',cut:'robe',brow:'#cfc6e4',hip:48,ts:.86,al:23,k:.86},
 bahay:{hair:'#23123f',style:'mohawk',top:'#6a2bc4',topL:'#9a5cf0',topD:'#3c1582',trim:'#ffc62e',pants:'#3c1582',pantsL:'#5c2bb0',shoe:'#e8352f',cut:'singlet',belt:1,bare:1,hip:66,bw:2.05,ts:1.3,lw:1.75,sx:44,al:35,hs:1.0,k:1.18,U:262,stache:'#23123f'},
 yug:{hair:'#ffb42e',hairL:'#ffe08a',style:'spike',band:'#e8352f',top:'#ff8a1f',topL:'#ffb765',topD:'#c84a12',trim:'#fff',pants:'#27306b',pantsL:'#4450a0',shoe:'#c6ff3d',cut:'singlet',bare:1,hip:72,bw:.82,ts:1.0,lw:.82,sx:17,al:29,U:225},
 nayza:{hair:'#1f6b4a',style:'visor',top:'#1f9e62',topL:'#59d093',topD:'#0c5a52',trim:'#fff',pants:'#14563f',pantsL:'#2b8a63',shoe:'#fff',cut:'jacket',plain:1,hip:68,bw:1.08,ts:1.06,sx:22,al:29,U:225},
 uzun:{hair:'#3a2320',style:'curtain',top:'#1e6fd0',topL:'#5fa8ff',topD:'#143a8c',trim:'#fff',pants:'#143a8c',pantsL:'#2b5fc0',shoe:'#222',cut:'singlet',bare:1,hip:102,bw:1.05,ts:1.55,lw:1.05,sx:24,al:42,hs:.98,k:1.12,U:335},
 coach:{hair:'#4a3a35',style:'cap',cap:'#e8352f',top:'#fff',topL:'#fff',topD:'#c9bfe6',trim:'#e8352f',pants:'#3a3f55',pantsL:'#5a6080',shoe:'#fff',cut:'jacket',plain:1,stache:'#4a3a35'},
 girl:{hair:'#6b2f1f',hairL:'#a4532f',style:'braids',top:'#12a08c',topL:'#46cdb2',topD:'#0b6a77',trim:'#ffc93c',pants:'#4a2f7a',pantsL:'#6b4ba6',shoe:'#ff8fb0',cut:'dress'},
 s1:{hair:'#d9632b',hairL:'#ff9a5a',style:'curly',top:'#ffb52e',topL:'#ffd57a',topD:'#d07a18',trim:'#fff',pants:'#2f5d8a',pantsL:'#4a80b4',shoe:'#fff',cut:'jacket',plain:1},
 s2:{hair:'#2b1c3a',style:'curtain',top:'#3f8ef0',topL:'#86bcff',topD:'#2350a8',trim:'#fff',pants:'#444a70',pantsL:'#666da0',shoe:'#ffd34d',cut:'jacket',plain:1},
 s3:{hair:'#ffd257',hairL:'#fff0b0',style:'spike',top:'#e25aa8',topL:'#ff97cf',topD:'#992a77',trim:'#fff',pants:'#3a3560',pantsL:'#5a5490',shoe:'#fff',cut:'jacket',plain:1},
 s4:{hair:'#1f1722',hairL:'#4a3a55',style:'curly',top:'#5bbf4a',topL:'#97e585',topD:'#2c7d3a',trim:'#fff',pants:'#444a70',pantsL:'#666da0',shoe:'#fff',cut:'jacket',plain:1},
 s5:{hair:'#7a4a2a',style:'cap',cap:'#3f8ef0',top:'#9a5fd6',topL:'#c79bff',topD:'#5b2f96',trim:'#fff',pants:'#2f3768',pantsL:'#4a5590',shoe:'#fff',cut:'jacket',plain:1},
};
const P=(g,f,fill,lw=2,st=INK)=>{g.beginPath();f(g);if(fill){g.fillStyle=fill;g.fill()}if(lw){g.lineWidth=lw;g.strokeStyle=st;g.stroke()}};
const W='#fff',S='#d9cdf3';
function seg(g,a,b,wa,wb,c,hi,sh){const an=Math.atan2(b[1]-a[1],b[0]-a[0]),l=Math.hypot(b[0]-a[0],b[1]-a[1]);g.save();g.translate(...a);g.rotate(an);
 const f=g=>{g.moveTo(0,-wa);g.lineTo(l,-wb);g.arc(l,0,wb,-Math.PI/2,Math.PI/2);g.lineTo(0,wa);g.arc(0,0,wa,Math.PI/2,Math.PI*1.5);g.closePath()};
 P(g,f,c,0);g.save();g.beginPath();f(g);g.clip();const s=Math.cos(an)>=0?1:-1;
 P(g,g=>{g.moveTo(-wa*.2,-wa*.42*s);g.lineTo(l,-wb*.42*s)},null,wa*.42,hi);P(g,g=>{g.moveTo(-wa,wa*.95*s);g.lineTo(l+wb,wb*.95*s)},null,wa*.6,sh);g.restore();P(g,f,null,2);g.restore()}
export function ringBand(g,w,h){const q=g.createLinearGradient(-w,0,w,0);q.addColorStop(0,'#8f9ac0');q.addColorStop(.28,'#f2f6ff');q.addColorStop(.55,'#8c96bd');q.addColorStop(1,'#3d4270');
 P(g,g=>g.roundRect(-w,-h/2,2*w,h,3),q,2.2);P(g,g=>{g.moveTo(-w,-h/2+3.4);g.lineTo(w,-h/2+3.4);g.moveTo(-w,h/2-3.4);g.lineTo(w,h/2-3.4)},null,1.1);for(const x of[-.62,0,.62])P(g,g=>g.arc(x*w,0,1.5,0,7),'#2a2f58',0)}
const PROPS={
 pistol(g){P(g,g=>g.roundRect(-4,-4,9,15,3),'#7a3b22');P(g,g=>g.roundRect(-5,-11,30,9,2.5),'#4a5078');P(g,g=>g.rect(19,-13,9,4),'#e8352f',1.6);P(g,g=>g.arc(8,1,4,0,Math.PI),null,1.8)},
 jav(g){P(g,g=>g.roundRect(-78,-1.6,150,3.2,1.5),'#ffd34d',1.6);P(g,g=>{g.moveTo(72,-3.4);g.lineTo(90,0);g.lineTo(72,3.4);g.closePath()},'#dfe6ff',1.6);P(g,g=>g.rect(-9,-2.6,18,5.2),'#e8352f',1.4)},
 pit(g){P(g,g=>g.ellipse(2,-6,4.2,5.6,.4,0,7),'#a8643a',1.8);P(g,g=>{g.moveTo(1,-10);g.quadraticCurveTo(4,-6,2.4,-2)},null,1.1)},
 plum(g){P(g,g=>g.arc(0,-8,8,0,7),'#7a4fe0');P(g,g=>g.ellipse(-3,-11,2,3,.5,0,7),'#c9b2ff',0)},
 watch(g){P(g,g=>g.rect(-2,-24,4,5),'#c9d0e8',1.4);P(g,g=>g.arc(0,-10,10,0,7),'#c9d0e8');P(g,g=>g.arc(0,-10,7.4,0,7),'#fff',1.3);P(g,g=>{g.moveTo(0,-10);g.lineTo(4,-14)},null,1.6,'#e8352f')},
 torch(g){P(g,g=>g.roundRect(-2.5,-24,5,34,2),'#8a4f2a');const f=g=>{g.moveTo(-9,-24);g.quadraticCurveTo(-12,-40,0,-54);g.quadraticCurveTo(12,-40,9,-24);g.closePath()};P(g,f,'#ff8a1f');P(g,g=>{g.moveTo(-4.6,-24);g.quadraticCurveTo(-5,-34,0,-41);g.quadraticCurveTo(5,-34,4.6,-24);g.closePath()},'#ffe45c',0)},
 box(g){P(g,g=>g.roundRect(-3,-8,30,16,2),'#f7e2b8');P(g,g=>g.rect(9,-8,5,16),'#e8352f',1.4)},
 belt(g){P(g,g=>g.roundRect(-34,-6,68,11,3),'#8a4f2a');P(g,g=>g.ellipse(0,0,14,11,0,0,7),'#ffc62e');P(g,g=>{for(let i=0;i<10;i++){const r=i%2?3:7.4,a=i*Math.PI/5-1.57;g.lineTo(Math.cos(a)*r,Math.sin(a)*r)}g.closePath()},'#fff3b0',1.3)},
};
function hand(g,x,y,rot,side,type,cuff,q){g.save();g.translate(x,y);g.rotate(rot);g.scale(side*q,q);
 const fin=(a,l,w=2.5,ox=0,oy=5)=>{const X=ox+Math.sin(a)*l,Y=oy+Math.cos(a)*l;for(const[k,c]of[[w*2+3.2,INK],[w*2,W]]){g.beginPath();g.moveTo(ox,oy);g.lineTo(X,Y);g.lineWidth=k;g.strokeStyle=c;g.stroke()}};
 if(type==='open'){fin(-.55,9,2.4,-3.5,5);fin(-.2,11.5,2.5,-1.3,6);fin(.12,11.5,2.5,1.2,6);fin(.45,9.5,2.4,3.6,5);fin(-1.35,8,2.6,-3,1)}
 if(type==='point'){fin(.05,15,2.6,2.6,4);fin(-1.2,6,2.6,-3,2)}
 if(type==='pinch'){fin(-.25,12,2.5,-3,4);fin(.3,12,2.5,3,4)}
 P(g,g=>g.ellipse(0,2,7,7.6,0,0,7),W);g.save();g.beginPath();g.ellipse(0,2,6.2,6.8,0,0,7);g.clip();P(g,g=>g.ellipse(7,5,5,9,0,0,7),S,0);g.restore();
 if(type!=='open')for(let i=0;i<(type?2:3);i++)P(g,g=>g.ellipse(-3.4+i*3.4,7.4,2,3.3,0,0,7),W,1.6);
 if(!type)P(g,g=>g.ellipse(-5.2,2,2.4,4,.5,0,7),W,1.6);
 if(cuff)P(g,g=>g.roundRect(-7.6,-9,15.2,6.4,2.6),cuff);g.restore()}
export function draw(cv,name,p={}){const c=CAST[name],U=c.U||215,g=cv.getContext('2d'),k=cv.height/U;g.setTransform(1,0,0,1,0,0);g.clearRect(0,0,cv.width,cv.height);g.setTransform(k,0,0,k,cv.width/2,cv.height-7*k);g.lineCap=g.lineJoin='round';
 const hip=(c.hip||62)*(1-(p.crouch||0)*.45),bw=c.bw||1,ts=c.ts||1,lw=c.lw||1,sx=c.sx||20,al=c.al||27,hs=c.hs||1,RG=p.rg||[];
 const w=p.walk??null,bob=(p.bob||0)-(w!=null?Math.abs(Math.cos(w))*2.5:0),L=p.look||[0,0],tn=p.turn||0;
 for(const s of[-1,1]){const st=p.run?1.7:1,sw=w!=null?Math.sin(w)*s*st:0,up=w!=null?Math.max(0,Math.cos(w)*s)*9*st*(p.run?1.8:1):0,hx=9*(bw>1.3?2.1:bw),sp=(p.stance||0)*s;
  const h=[s*hx,-hip+bob],n=[s*hx+sw*7+s*.5+sp*.6+(p.crouch||0)*s*7,-hip*.53-up*.4],f=[s*hx+sw*13+sp,-8*Math.max(1,lw*.85)-up];
  const pc=c.bare&&c.cut==='singlet'?[W,'#fff',S]:[c.pants,c.pantsL,'#1d1650'];
  seg(g,h,n,9*lw,7.6*lw,c.pants,c.pantsL,'#1d1650');seg(g,n,f,7.6*lw,6.8*lw,...pc);
  if(RG[s<0?2:3]){g.save();g.translate(n[0]*.35+f[0]*.65,n[1]*.35+f[1]*.65);g.rotate(Math.atan2(f[1]-n[1],f[0]-n[0])-Math.PI/2);ringBand(g,12.5,13);g.restore()}
  P(g,g=>{const q=lw>1.3?1.75:1,x=f[0],y=f[1]+8*Math.max(1,lw*.85);g.moveTo(x-8*q,y);g.quadraticCurveTo(x-9*q,y-10*q,x-1,y-10*q);g.quadraticCurveTo(x+s*4+3,y-9*q,x+(9+s*2)*q,y-4*q);g.quadraticCurveTo(x+(11+s*2)*q,y,x+8*q,y);g.closePath()},c.shoe);P(g,g=>{g.moveTo(f[0]-8,f[1]+5);g.lineTo(f[0]+9+s*2,f[1]+5)},null,1.5)}
 g.save();g.translate(0,bob);g.translate(0,-hip);g.rotate(p.lean||0);g.translate(0,hip);
 const TB=f=>g=>{g.save();g.translate(0,-hip);g.scale(bw,ts);g.translate(0,62);f(g);g.restore()};
 const sy=-hip-42*ts,ds=p.l||[.18,.94],dr=p.r||[.18,.94],H2=[ds,dr],ty=[p.lt,p.rt],pr=[p.lp,p.rp],pro=[p.lpr,p.rpr];
 const hd=[[-sx-ds[0]*2*al,sy+ds[1]*2*al],[sx+dr[0]*2*al,sy+dr[1]*2*al]],lvl=i=>p.front?2:H2[i][0]<.04?(H2[i][1]<.02?2:1):0;
 const skin=c.bare?[W,'#fff',S]:[c.top,c.topL,c.topD];
 const arm=i=>{const s=i?1:-1,a=[s*sx,sy],h=hd[i],dx=h[0]-a[0],dy=h[1]-a[1],D=Math.hypot(dx,dy)||1,d=Math.min(D,2*al-.5),q=Math.sqrt(al*al-d*d/4),nx=-dy/D,ny=dx/D;if(D>d){h[0]=a[0]+dx/D*d;h[1]=a[1]+dy/D*d}
  const mx=(a[0]+h[0])/2,my=(a[1]+h[1])/2,e1=[mx+nx*q,my+ny*q],e2=[mx-nx*q,my-ny*q],sc=e=>s*e[0]+.6*e[1],e=(sc(e1)>sc(e2))!==!!p.flip?e1:e2;
  seg(g,a,e,9.4*lw,8*lw,...skin);if(c.cut==='jacket'){g.save();g.translate(a[0]*.45+e[0]*.55,a[1]*.45+e[1]*.55);g.rotate(Math.atan2(e[1]-a[1],e[0]-a[0]));P(g,g=>g.rect(-2.6,-8,5.2,16),c.trim,1.3);g.restore()}
  const r=Math.atan2(h[1]-e[1],h[0]-e[0])-Math.PI/2,Q=Math.max(1,Math.sqrt(lw)),hx=h[0]-Math.sin(r)*8*Q,hy=h[1]+Math.cos(r)*8*Q;
  if(pr[i]&&p.pback){g.save();g.translate(hx,hy);g.rotate(pro[i]||0);PROPS[pr[i]](g);g.restore()}
  seg(g,e,h,8.2*lw,7*lw,...skin);
  if(RG[i]){g.save();g.translate(e[0]*.4+h[0]*.6,e[1]*.4+h[1]*.6);g.rotate(r);ringBand(g,13,15);g.restore()}
  if(pr[i]&&!p.pback){g.save();g.translate(hx,hy);g.rotate(pro[i]||0);if(p.flipP&&i===p.flipP-1)g.scale(-1,1);PROPS[pr[i]](g);g.restore()}
  hand(g,hx,hy,r,-s,ty[i],c.bare?null:c.trim,Q)};
 const body=TB(c.cut==='dress'||c.cut==='robe'?g=>{g.moveTo(-15,-115);g.quadraticCurveTo(-23,-112,-20,-90);g.quadraticCurveTo(-22,-66,-29,c.cut==='robe'?-34:-48);g.quadraticCurveTo(0,c.cut==='robe'?-28:-40,29,c.cut==='robe'?-34:-48);g.quadraticCurveTo(22,-66,20,-90);g.quadraticCurveTo(23,-112,15,-115);g.closePath()}:g=>{g.moveTo(-14,-116);g.quadraticCurveTo(-26,-113,-25,-96);g.lineTo(-23,-59);g.quadraticCurveTo(0,-53,23,-59);g.lineTo(25,-96);g.quadraticCurveTo(26,-113,14,-116);g.closePath()});
 for(const i of[0,1])if(!lvl(i))arm(i);
 const G=(a,b,d)=>{const q=g.createLinearGradient(-26*bw,0,28*bw,0);q.addColorStop(0,a);q.addColorStop(.35,b);q.addColorStop(1,d);return q};
 P(g,body,c.cut==='singlet'?G(W,W,'#cbbcec'):G(c.topL,c.top,c.topD),0);g.save();g.beginPath();body(g);g.clip();
 if(c.cut==='singlet'){P(g,TB(g=>{g.moveTo(-17,-120);g.quadraticCurveTo(-16,-96,-30,-88);g.lineTo(-30,-50);g.lineTo(30,-50);g.lineTo(30,-88);g.quadraticCurveTo(16,-96,17,-120);g.lineTo(9,-120);g.quadraticCurveTo(0,-88,-9,-120);g.closePath()}),G(c.topL,c.top,c.topD),2);P(g,TB(g=>g.rect(-30,-79,60,4)),c.trim,1.2)}
 g.fillStyle='rgba(42,10,90,.28)';g.beginPath();TB(g=>g.ellipse(0,-113,25,11,0,0,7))(g);g.fill();
 if(c.cut==='jacket'&&!p.back){if(!c.plain){P(g,g=>g.rect(-32,-92,64,10),c.trim,1.4);for(let i=-4;i<5;i++)P(g,g=>{const x=i*6.4;g.moveTo(x,-91);g.lineTo(x+2.6,-87);g.lineTo(x,-83);g.lineTo(x-2.6,-87);g.closePath()},i%2?'#2a3fb0':'#ffb22e',0)}else P(g,TB(g=>g.rect(-32,-84,64,5)),c.trim,1.3);P(g,TB(g=>g.rect(-32,-64,64,12)),c.trim,1.6);for(let x=-24;x<26;x+=4)P(g,TB(g=>{g.moveTo(x,-63);g.lineTo(x,-54)}),null,.9);P(g,TB(g=>{g.moveTo(0,-118);g.lineTo(0,-54)}),null,2);for(const s of[-1,1])P(g,TB(g=>{g.moveTo(s*19,-79);g.lineTo(s*10,-68)}),null,2)}
 if(c.cut==='jacket'&&p.back){P(g,TB(g=>g.rect(-32,-64,64,12)),c.trim,1.6);if(!c.plain)P(g,g=>{for(let i=0;i<10;i++){const r=i%2?5:12,a=i*Math.PI/5-1.57;g.lineTo(Math.cos(a)*r,-88+Math.sin(a)*r)}g.closePath()},'#ffb22e',1.8)}
 if(c.cut==='dress'){P(g,g=>g.rect(-32,-82,64,6.5),c.trim,1.6);for(let i=-3;i<4;i++)P(g,g=>{const x=i*8.5;g.moveTo(x,-61);g.lineTo(x+3,-55.5);g.lineTo(x,-50);g.lineTo(x-3,-55.5);g.closePath()},c.trim,1)}
 if(c.cut==='robe'){for(let x=-26;x<28;x+=8)P(g,TB(g=>{g.moveTo(x*.7,-116);g.lineTo(x*1.15,-30)}),null,2.6,'rgba(255,207,92,.55)');P(g,TB(g=>{g.moveTo(-9,-118);g.lineTo(3,-84);g.lineTo(3,-28)}),null,5.5,c.trim);P(g,TB(g=>{g.moveTo(9,-118);g.lineTo(3,-84)}),null,5.5,c.trim);P(g,TB(g=>g.rect(-34,-82,68,8)),'#c23b52',1.8)}
 g.restore();P(g,body,null,2.2);
 if(c.belt&&!p.nobelt){g.save();g.translate(0,-hip-4);g.scale(1.62,1.35);PROPS.belt(g);g.restore()}
 if(c.cut==='jacket')P(g,TB(g=>{g.moveTo(-17,-114);g.quadraticCurveTo(0,-101,17,-114);g.quadraticCurveTo(12,-121,0,-121);g.quadraticCurveTo(-12,-121,-17,-114)}),c.trim,2);
 for(const i of[0,1])if(lvl(i)===1)arm(i);
 // bosh
 g.save();g.translate(0,-hip-52*ts);g.rotate(p.tilt||0);g.scale(hs,hs);g.translate(0,-33);const r=36,tx=L[0]*6+tn*13,H=c.hair,HL=c.hairL||'#6b52a0',st=c.style,B=p.back;
 const F=g=>g.arc(0,0,r,0,7);
 if(st==='braids'){P(g,g=>g.ellipse(0,-4,41,40,0,0,7),H,2.2)}
 const braid=()=>{for(const s of[-1,1]){for(let i=0;i<6;i++){const X=s*(36+Math.sin(i*.7)*3)+(p.sway||0)*i*.6,Y=14+i*9.5;P(g,g=>g.ellipse(X,Y,8-i*.55,6.6,s*.35,0,7),H,2);P(g,g=>{g.moveTo(X-3.5,Y-2.5);g.quadraticCurveTo(X,Y-4.6,X+3.5,Y-2.5)},null,1.8,HL)}P(g,g=>g.ellipse(s*36.5+(p.sway||0)*3.4,70,4.6,6,0,0,7),c.trim)}};if(st==='braids')braid();
 if(st==='doppi')P(g,g=>{g.moveTo(-r-1.5,6);g.quadraticCurveTo(-r-6,-20,-26,-32);g.lineTo(26,-32);g.quadraticCurveTo(r+6,-20,r+1.5,6);g.closePath()},H,2.2);
 if(st==='curtain')P(g,g=>{g.moveTo(-r-3,20);g.quadraticCurveTo(-r-9,-40,0,-43);g.quadraticCurveTo(r+9,-40,r+3,20);g.closePath()},H,2.2);
 if(st==='curly')for(let i=0;i<15;i++){const a=Math.PI*(1.08-i/14*1.16),R=38;P(g,g=>g.arc(Math.cos(a)*R,-Math.sin(a)*R-2,12,0,7),H,2.2);P(g,g=>g.arc(Math.cos(a)*R,-Math.sin(a)*R-3,6.5,3.6,5.4),null,2,HL)}
 if(st==='mohawk')for(let i=0;i<5;i++)P(g,g=>{const x=-12+i*6;g.moveTo(x-7,-30);g.quadraticCurveTo(x-3,-58-(2-Math.abs(i-2))*5,x+5,-60-(2-Math.abs(i-2))*5);g.quadraticCurveTo(x+4,-44,x+8,-30);g.closePath()},H,2);
 if(st==='spike')for(const[a,l]of[[-1.05,17],[-.7,21],[-.35,25],[0,27],[.35,25],[.7,21],[1.05,17]])P(g,g=>{g.moveTo(Math.sin(a-.24)*33,-Math.cos(a-.24)*33);g.lineTo(Math.sin(a+.06)*(33+l),-Math.cos(a+.06)*(33+l));g.lineTo(Math.sin(a+.24)*33,-Math.cos(a+.24)*33);g.closePath()},H,2.2);
 if(st==='usta')for(const s of[-1,1])P(g,g=>g.ellipse(s*36,6,7,11,s*.2,0,7),H,2);
 const hg=g.createRadialGradient(-8,-6,8,0,0,r);hg.addColorStop(0,'#fff');hg.addColorStop(.78,'#fdfaff');hg.addColorStop(1,'#d5c6ee');P(g,F,B&&!['mohawk','usta','cap','visor'].includes(st)?H:hg,0);g.save();g.beginPath();F(g);g.clip();
 if(!B){if(st==='doppi')P(g,g=>{g.moveTo(-40,-9);g.quadraticCurveTo(-33,-12,-30,-20);g.lineTo(30,-20);g.quadraticCurveTo(33,-12,40,-9);g.lineTo(40,-44);g.lineTo(-40,-44)},H,2);
 if(st==='braids'){P(g,g=>{g.moveTo(-42,2);g.quadraticCurveTo(-18,-8,-3,-29);g.quadraticCurveTo(16,-10,42,0);g.lineTo(42,-44);g.lineTo(-42,-44)},H,2.2);for(const q of[[-30,-14,-14,-25],[14,-22,30,-13]])P(g,g=>{g.moveTo(q[0],q[1]);g.quadraticCurveTo((q[0]+q[2])/2,-24,q[2],q[3])},null,2.2,HL)}
 if(st==='curtain')P(g,g=>{g.moveTo(-42,16);g.quadraticCurveTo(-26,2,-20,-14);g.quadraticCurveTo(-4,-16,2,-26);g.quadraticCurveTo(10,-14,22,-13);g.quadraticCurveTo(28,2,42,16);g.lineTo(42,-44);g.lineTo(-42,-44)},H,2.2);
 if(st==='curly')for(let i=-3;i<4;i++)P(g,g=>g.arc(i*11,-31+Math.abs(i)*2.4,10,0,7),H,2);
 if(st==='spike')P(g,g=>{g.moveTo(-40,-14);for(let i=0;i<7;i++){g.lineTo(-30+i*10,-24);g.lineTo(-25+i*10,-14+Math.abs(i-3)*1.5)}g.lineTo(42,-44);g.lineTo(-42,-44)},H,2);
 if(st==='mohawk'){P(g,g=>g.ellipse(0,-34,13,9,0,0,7),H,0)}}
 if(c.band)P(g,g=>{g.moveTo(-40,-14);g.quadraticCurveTo(0,-24,40,-14);g.lineTo(40,-22);g.quadraticCurveTo(0,-32,-40,-22);g.closePath()},c.band,2);
 g.restore();P(g,F,null,2.4);
 if(st==='doppi'||st==='usta'){const cap=g=>{g.moveTo(-34,-17);g.quadraticCurveTo(0,-25,34,-17);g.lineTo(28,-42);g.quadraticCurveTo(0,-51,-28,-42);g.closePath()};const u=st==='usta',q=g.createLinearGradient(-34,0,34,0);q.addColorStop(0,u?'#4fae8e':'#3b3470');q.addColorStop(.4,u?'#1f7d66':'#1f1a45');q.addColorStop(1,u?'#0f4a4a':'#130d30');P(g,cap,q,0);g.save();g.beginPath();cap(g);g.clip();P(g,g=>{g.moveTo(-36,-20.5);g.quadraticCurveTo(0,-28.5,36,-20.5)},null,1.8,'#fff');P(g,g=>{g.moveTo(-32,-40);g.quadraticCurveTo(0,-48,32,-40)},null,1.2,'#fff');
  for(const x of[-20,0,20]){g.save();g.translate(x,-33.5+Math.abs(x)*.12);g.rotate(x*.008);g.scale(1.75,1.75);P(g,g=>{g.moveTo(-3.2,3);g.bezierCurveTo(-4,-3.6,3.4,-4.4,3,-.9);g.bezierCurveTo(2.6,.9,.2,.4,.8,-1);g.bezierCurveTo(-1.4,-1,-.6,3.4,-3.2,3)},u?'#ffe08a':'#fff',0);g.restore()}g.restore();P(g,cap,null,2.4)}
 if(st==='cap'||st==='visor'){const C=c.cap||c.top;P(g,g=>{g.moveTo(-35,-12);g.quadraticCurveTo(-36,-46,0,-47);g.quadraticCurveTo(36,-46,35,-12);g.quadraticCurveTo(0,-22,-35,-12)},C);P(g,g=>{g.moveTo(-25,-34);g.quadraticCurveTo(-18,-42,-6,-43)},null,3,'rgba(255,255,255,.55)');if(!B)P(g,g=>{g.moveTo(-34+tx*.7,-13);g.quadraticCurveTo(tx,-24,34+tx*.7,-13);g.quadraticCurveTo(30+tx,-4,tx,-10);g.quadraticCurveTo(-30+tx,-4,-34+tx*.7,-13)},c.topD==='#c9bfe6'?'#a81845':c.topD)}
 if(!B){
 const lid=p.lid??.42,wide=p.wide||0,ang=-(p.angry||0),BC=c.brow||DK;for(const s of[-1,1]){const x=s*13.2+tx,y=3+L[1]*4,rx=8+wide,ry=9.5+wide*3.5,cut=y-ry+2*ry*lid,sl=ang*s*2.5;
  if(p.shut||(p.blink&&!wide))P(g,g=>{g.moveTo(x-8,y+1);g.quadraticCurveTo(x,y+(p.shut==='joy'?-8:6),x+8,y+1)},null,2.6,DK);else{
  g.save();g.beginPath();g.moveTo(x-14,cut-sl);g.lineTo(x+14,cut+sl);g.lineTo(x+14,y+20);g.lineTo(x-14,y+20);g.closePath();g.clip();const eg=g.createLinearGradient(0,y-ry,0,y+ry);eg.addColorStop(0,'#1c0a52');eg.addColorStop(1,'#4a2791');P(g,g=>g.ellipse(x,y,rx,ry,0,0,7),eg,0);if(lid<.3){P(g,g=>g.arc(x+3+L[0],y-3.6,2.7,0,7),'#fff',0);P(g,g=>g.arc(x-2.6+L[0],y+3.6,1.4,0,7),'#cdb8ff',0)}else P(g,g=>g.arc(x+3+L[0],cut+4,1.7,0,7),'#fff',0);
  if(p.fireEye)P(g,g=>g.ellipse(x,y+3,3.4,5,0,0,7),'#ff9a2e',0);g.restore();
  if(lid>.1)P(g,g=>{g.moveTo(x-9.6,cut-sl*.8);g.lineTo(x+9.6,cut+sl*.8)},null,2.8,DK);
  if(st==='braids')P(g,g=>{const Y=lid>.1?cut:y-ry*.6;g.moveTo(x+s*7.5,Y);g.lineTo(x+s*13,Y-4);g.moveTo(x+s*8,Y+2.4);g.lineTo(x+s*13.4,Y+.4)},null,2,DK)}
  if(p.tear){P(g,g=>{const Y=y+12+((p.tear*20+s*6+20)%18);g.moveTo(x+s*3,Y-6);g.quadraticCurveTo(x+s*3+5,Y+3,x+s*3,Y+4);g.quadraticCurveTo(x+s*3-5,Y+3,x+s*3,Y-6)},'#8fd6ff',1.4)}
  const by=(lid>.1&&!p.shut?cut:y-ry)-7-(p.brow||0)-(s>0?(p.browR||0):0);P(g,g=>{g.moveTo(x-8.5,by+(s<0?1.6:-.6)-sl);g.quadraticCurveTo(x,by-3,x+8.5,by+(s<0?-.6:1.6)+sl)},null,st==='usta'?6.5:3.8,BC);if(st==='usta')P(g,g=>{g.moveTo(x-8.5,by+(s<0?1.6:-.6)-sl);g.quadraticCurveTo(x,by-3,x+8.5,by+(s<0?-.6:1.6)+sl)},null,4,'#f6f2ff');
  if(Math.abs(s*22+tx*.8)<32){g.fillStyle='rgba(255,120,170,.28)';g.beginPath();g.ellipse(s*22+tx*.8,15,5.5,3,0,0,7);g.fill()}}
 const X=tx*1.15,Y=19+L[1]*3,m=p.mouth||'smile';
 if(st==='usta')P(g,g=>{g.moveTo(-27+tx*.5,16);g.quadraticCurveTo(-30+tx*.5,44,-7+tx,66+(p.sway||0));g.quadraticCurveTo(tx,72,6+tx,62);g.quadraticCurveTo(31+tx*.5,42,27+tx*.5,16);g.quadraticCurveTo(12+tx,9,tx,14);g.quadraticCurveTo(-12+tx,9,-27+tx*.5,16)},'#f6f2ff',2.2);
 if(c.stache)P(g,g=>{g.moveTo(X,Y-6);g.quadraticCurveTo(X+10,Y-7,X+17,Y+3);g.quadraticCurveTo(X+8,Y-.5,X,Y-1);g.quadraticCurveTo(X-8,Y-.5,X-17,Y+3);g.quadraticCurveTo(X-10,Y-7,X,Y-6)},c.stache,1.4);
 const yy=c.stache?Y+3:Y;g.save();g.translate(0,yy-Y);
 if(m==='smile')P(g,g=>{g.moveTo(X-6,Y);g.quadraticCurveTo(X,Y+5.5,X+6,Y)},null,2.4,DK);if(m==='flat')P(g,g=>{g.moveTo(X-5.5,Y+2);g.lineTo(X+5.5,Y+2)},null,2.4,DK);if(m==='smirk')P(g,g=>{g.moveTo(X-5,Y+2.5);g.quadraticCurveTo(X+4,Y+5,X+8,Y-2)},null,2.4,DK);if(m==='sad')P(g,g=>{g.moveTo(X-6,Y+4);g.quadraticCurveTo(X,Y-2,X+6,Y+4)},null,2.4,DK);if(m==='o')P(g,g=>g.ellipse(X,Y+3.5,4.6,6.4,0,0,7),'#5b1450',2.2,DK);
 if(m==='grit')P(g,g=>{g.roundRect(X-9,Y-2,18,8,3)},'#fff',2.2,DK),P(g,g=>{g.moveTo(X-9,Y+2);g.lineTo(X+9,Y+2);for(const q of[-4.5,0,4.5]){g.moveTo(X+q,Y-2);g.lineTo(X+q,Y+6)}},null,1.3,DK);
 if(m==='talk'||m==='laugh'||m==='yell'){const z=m==='yell'?1.45:1,o=(p.open??1)*z;P(g,g=>{g.moveTo(X-8*z,Y-1);g.quadraticCurveTo(X,Y+1.5,X+8*z,Y-1);g.quadraticCurveTo(X+6*z,Y+11*o,X,Y+11*o);g.quadraticCurveTo(X-6*z,Y+11*o,X-8*z,Y-1)},'#5b1450',2.2,DK);P(g,g=>g.ellipse(X,Y+8.4*o,3.6*z,2*o,0,0,7),'#ff7d9c',0)}
 g.restore();
 if(p.sweat)P(g,g=>{g.moveTo(29,-14);g.quadraticCurveTo(36,-2,30,0);g.quadraticCurveTo(23,-2,29,-14)},'#8fd6ff',1.6);}
 g.restore();for(const i of[0,1])if(lvl(i)===2)arm(i);g.restore()}
