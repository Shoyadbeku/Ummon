import{T,newSet,SETS,put,box,mat,tex,flr,crowd,hsh,sky,setLight,prim,rod,ring3,L}from'./engine.js';
const S=Math.sin;
export const LIGHT={
 day:{sky:['#2f93f0','#8fd0ff','#d9f2ff'],fog:['#cfeaff',45,150],hemi:['#dff0ff','#b9a58a',2.0],sun:['#fff0cf',2.7,7,14,11],act:'#fff'},
 eve:{sky:['#33206e','#8a3f96','#ff9a6b'],fog:['#b8629a',50,150],hemi:['#c9b4ff','#a2705a',1.75],sun:['#ffc083',2.7,-10,11,11],act:'#fff3ee'},
 gold:{sky:['#4a86d8','#ffd08a','#ffb070'],fog:['#ffd2a0',40,150],hemi:['#ffe9cf','#a98a6a',1.85],sun:['#ffcf8a',2.9,-9,9,11],act:'#fffaf0'},
 sunset:{sky:['#4b3b9c','#e2707e','#ffbf73'],fog:['#f0a07c',30,110],hemi:['#ffd9c4','#8a6a70',1.7],sun:['#ffad6b',2.7,-11,7,9],act:'#fff2ea'},
 night:{sky:['#0c0b3a','#221f6e','#4a3f9c'],fog:['#2b2670',22,90],hemi:['#8f9cff','#3a3470',1.35],sun:['#a9b8ff',1.25,6,13,8],act:'#c3c6f6'},
 fire:{sky:['#160a35','#54205c','#c2492f'],fog:['#6b2a4c',20,80],hemi:['#c98fd0','#7a3550',1.25],sun:['#ff9a4a',2.1,-8,8,7],act:'#ffdcc8'},
 dawn:{sky:['#6f7fb8','#b9b4cf','#e8cfc4'],fog:['#c3bfd0',12,60],hemi:['#dcdcf0','#8a8494',1.75],sun:['#ffe3cc',1.2,8,8,9],act:'#eeeaf6'},
 morn:{sky:['#5aa0ea','#ffd9b0','#ffc48a'],fog:['#ffe0c0',35,120],hemi:['#fff0dc','#9aa06a',1.95],sun:['#ffdc9c',2.8,9,9,9],act:'#fffaf2'},
 dark:{sky:['#170b3d','#2c1668','#170b3d'],hemi:['#b9a8ff','#4a3a8a',1.5],sun:['#fff',2.4,5,13,9],act:'#fff'},
 red:{sky:['#3d0b1e','#a3213a','#3d0b1e'],hemi:['#ffc0c0','#8a3a4a',1.6],sun:['#fff',2.4,5,13,9],act:'#fff'},
 blue:{sky:['#0b2a5c','#2b7fd6','#0b2a5c'],hemi:['#cfe6ff','#3a5a9a',1.6],sun:['#fff',2.4,5,13,9],act:'#fff'},
 amber:{sky:['#a3480f','#ffb23a','#a3480f'],hemi:['#fff0d0','#a8703a',1.7],sun:['#fff',2.4,5,13,9],act:'#fff'},
};
const grass=(a,b)=>tex(512,512,g=>{g.fillStyle=a;g.fillRect(0,0,512,512);g.fillStyle=b;for(let i=0;i<4;i++)g.fillRect(i*128,0,64,512);for(let i=0;i<900;i++){g.fillStyle=i%2?'rgba(255,255,160,.13)':'rgba(0,60,50,.14)';g.fillRect(hsh(i)*512,hsh(i*3)*512,3,8)}},14,8);
function flood(sc,x,z){box(sc,.35,13,.35,x,6.5,z,'#8f96bd');box(sc,3.4,1.9,.3,x,13.4,z,'#4a5078');for(let i=0;i<8;i++)box(sc,.62,.62,.1,x-1.2+(i%4)*.8,13+(i>>2)*.82,z+.2,new T.MeshBasicMaterial({color:'#fffbe0'}))}
function stands(sc,z0,w,n,cols){const seats=[];for(let i=0;i<n;i++){box(sc,w,.75+i*.85,1.35,0,(.75+i*.85)/2,z0-i*1.35,cols[i%2]).receiveShadow=false;for(let x=-w/2+.6;x<w/2;x+=1.02)seats.push([x+(hsh(x*3+i)-.5)*.3,.75+i*.85,z0-i*1.35+.1])}
 box(sc,w,1.1,.25,0,.55,z0+1.1,'#fff');for(let i=0;i<w/3.2;i++)box(sc,3.1,.9,.1,-w/2+1.6+i*3.2,.55,z0+1.26,['#e8352f','#ffc62e','#3f8ef0','#1f9e62','#8a4fd0'][i%5]);
 const top=.75+n*.85+3.4,zb=z0-n*1.35;box(sc,w+4,.4,n*1.1,0,top,zb+n*.45,'#f4f0ff');box(sc,w+4,.55,.3,0,top,zb+n*1.0,cols[2]);for(let x=-w/2;x<=w/2;x+=8)box(sc,.3,top,.3,x,top/2,zb,'#c9c2e6');box(sc,w+4,top,.3,0,top/2,zb-.4,cols[3]);return seats}
export function buildAll(){
 {const o=newSet('stad'),s=o.sc;flr(s,160,120,0,-10,-.02,mat('#fff',{map:grass('#58b84e','#4eab48')}));flr(s,120,7.4,0,.4,.0,mat('#d2573f'));for(let i=0;i<7;i++)box(s,120,.012,.07,0,.006,-3.2+i*1.2,'#fff');for(let x=-50;x<=50;x+=10)box(s,.09,.013,7.2,x,.006,.4,'#fff');
  o.crowd=crowd(s,stands(s,-15,66,9,['#6f62c4','#5e52b0','#e8352f','#4a3f94']));flood(s,-23,-13);flood(s,23,-13);
  o.bc=document.createElement('canvas');o.bc.width=768;o.bc.height=320;o.bt=new T.CanvasTexture(o.bc);o.bt.colorSpace=T.SRGBColorSpace;box(s,9,4.2,.4,0,12.4,-17.9,'#2a1470');const b=new T.Mesh(new T.PlaneGeometry(8.4,3.5),new T.MeshBasicMaterial({map:o.bt}));b.position.set(0,12.4,-17.6);s.add(b);
  put(s,'weight-plate-tree',1.5,9,0,-6);put(s,'dumbbell-rack',1.2,11.6,0,-6.4);put(s,'track-hurdle',1,-8,0,-5);put(s,'track-hurdle',1,-10.5,0,-5);put(s,'winners-podium',1.3,16,0,-7);
  o.board=(txt,col='#ffd34d')=>{const g=o.bc.getContext('2d');g.fillStyle='#120a34';g.fillRect(0,0,768,320);g.fillStyle=col;g.textAlign='center';g.textBaseline='middle';g.font='bold 230px monospace';g.fillText(txt,384,170);o.bt.needsUpdate=true}}
 {const o=newSet('fin'),s=o.sc;flr(s,160,120,0,-10,-.02,mat('#fff',{map:grass('#3f9a58','#378d50')}));flr(s,130,4.6,0,-1.2,0,mat('#8b7f9c'));for(let i=0;i<110;i++)box(s,.34,.08,2.6,-55+i,.04,-1.2,'#6b4632');for(const z of[-1.95,-.45])box(s,120,.13,.11,0,.15,z,'#c9d0e8');flr(s,130,3.4,0,3.2,0,mat('#d2573f'));for(const z of[1.6,2.7,3.8,4.8])box(s,120,.012,.07,0,.006,z,'#fff');
  o.crowd=crowd(s,stands(s,-12,78,13,['#7a4fd0','#6840ba','#ffc62e','#4a2f94']));for(const x of[-30,-15,15,30])flood(s,x,-10.4);
  for(const x of[-34,-24,24,34])put(s,'flag-on-pole',5,x,0,-8.5)}
 {const o=newSet('gate'),s=o.sc;const pv=tex(256,256,g=>{g.fillStyle='#d9c6b8';g.fillRect(0,0,256,256);for(let i=0;i<4;i++)for(let j=0;j<4;j++){g.fillStyle=['#e2d1c2','#d3bfb0','#dccabb'][(i*2+j*3)%3];g.fillRect(i*64+2,j*64+2,60,60)}},22,14);flr(s,90,60,0,-8,0,mat('#fff',{map:pv}));
  for(const x of[-9.2,0,9.2])put(s,'boundary-wall-with-gate',3.6,x,0,-6);put(s,'modern-university-building',10,-1,0,-21);for(const x of[-12,-7,7.5,13])put(s,'cartoon-round-oak-tree',4.6,x,0,-9.5,x);for(const x of[-5.4,5.4])put(s,'victorian-street-lamp',3.4,x,0,-4.6);put(s,'park-bench',1,8.6,0,-3.6);put(s,'blue-sedan-car',1.5,-10.5,0,-3,1.2);for(const x of[-3,3])put(s,'flag-on-pole',6,x*2.3,0,-7.5)}
 {const o=newSet('yard'),s=o.sc;const gt=tex(1024,1024,g=>{g.fillStyle='#6fb84f';g.fillRect(0,0,1024,1024);for(let i=0;i<2600;i++){g.fillStyle=['rgba(255,255,140,.18)','rgba(20,90,50,.2)','rgba(140,220,90,.25)'][i%3];g.fillRect(hsh(i)*1024,hsh(i*3)*1024,4,12)}for(let i=0;i<70;i++){g.fillStyle=['#fff','#ffd34d','#ff9ad0'][i%3];g.beginPath();g.arc(hsh(i*7)*1024,hsh(i*11)*1024,5,0,7);g.fill()}},9,9);flr(s,150,120,0,-20,0,mat('#fff',{map:gt}));
  flr(s,3.2,30,-2.4,-3,.012,mat('#d8b483'));flr(s,8,7,.4,-1.2,.016,mat('#cfa877'));
  o.house=put(s,'japanese-thatched-farmhouse',6.4,-6.2,0,-9.6,.35);o.burnt=put(s,'burnt-house',4.9,-6.2,0,-9.6,.35);o.tr=[];for(const[x,z,h]of[[7.2,-6.4,4.6],[11.5,-9,5],[-13,-7,5],[3,-14,5.2],[14,-3.4,4.4],[-15,-2,4.6]]){const t=put(s,'cartoon-round-oak-tree',h,x,0,z,x);o.tr.push(t);for(let i=0;i<16;i++){const a=i*2.4,y=.5+.42*hsh(i*3+x),r=h*(.36-.55*Math.abs(y-.68)*.4);const p=new T.Mesh(new T.SphereGeometry(.13,12,8),mat('#6a3fe0'));p.position.set(x+Math.cos(a)*r,h*y+.15,z+S(a)*r);p.castShadow=true;s.add(p)}}
  for(let i=0;i<13;i++)put(s,'wooden-fence',1.4,-13+i*2.1,0,-15.5);for(let i=0;i<34;i++){const x=9.5+hsh(i)*6,z=-12.5-hsh(i*3)*4,h=5+hsh(i*5)*3.5,c=new T.Mesh(new T.CylinderGeometry(.08,.1,h,8),mat(['#7fbf4a','#5fa83e','#9bd15f'][i%3]));c.position.set(x,h/2,z);c.rotation.z=(hsh(i*9)-.5)*.14;c.castShadow=true;s.add(c)}
  for(const[x,z,h,r]of[[-26,-58,24,0],[4,-66,30,1],[34,-60,25,2]])put(s,'snowy-mountain-peak',h,x,-5,z,r);
  for(const[x,z,h]of[[-9,13,5],[5,12,4.6],[9.5,16,5.4],[-14,18,5.6],[-6.5,20,4.8],[15,14,5],[3.5,22,5],[-20,14,5]])put(s,'cartoon-round-oak-tree',h,x,0,z,x);for(const[x,z,h,q]of[[-24,58,22,0],[6,66,28,1],[34,60,24,2]])put(s,'snowy-mountain-peak',h,x,-5,z,q);
  put(s,'rustic-farmhouse-table',.8,-2.9,0,-6.2,.2);put(s,'medieval-wooden-bucket',.62,-1.1,0,-5.6);o.lamp=put(s,'iron-lantern',.55,-3.1,.8,-6.2);
  o.stone=put(s,'mossy-boulder',3,3.6,0,-4.6,.5);
  o.mode=(m)=>{const b=m==='dawn'||m==='morn'||m==='day2';o.house.visible=!b;o.burnt.visible=b}}
 {const o=newSet('stu'),s=o.sc;o.fl=flr(s,80,80,0,0,0,mat('#5a3fb0'));const d=new T.Mesh(new T.CircleGeometry(4.6,64),new T.MeshBasicMaterial({color:'#fff',transparent:true,opacity:.13,depthWrite:false}));d.rotation.x=-Math.PI/2;d.position.y=.01;s.add(d);o.col=c=>o.fl.material.color.set(c)}
}
