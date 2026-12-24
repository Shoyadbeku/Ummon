const {chromium}=require('playwright');const I='#22104f';
// ---- yuz: 4096x2048 (azimut/balandlik), 1 gradus = 11.378 px
const D=11.378,X=a=>2048+a*D,Y=e=>1024-e*D;
const P=(pts,w)=>`<path d="${pts}" fill="none" stroke="${I}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round"/>`;
function eye(s,o){const x=X(s*23),y=Y(o.ey??-4),rx=132,ry=o.ry??158,id='c'+s;let g='';
 if(o.happy)return P(`M${x-112} ${y+36} Q${x} ${y-120} ${x+112} ${y+36}`,34);
 const lid=o.lid??-30,t=(o.tilt??0)*s; // qovoq chizig'i
 g+=`<clipPath id="${id}"><path d="M${x-260} ${y+lid+t*1.6} L${x+260} ${y+lid-t*1.6} L${x+260} ${y+400} L${x-260} ${y+400}Z"/></clipPath>`;
 g+=`<ellipse cx="${x}" cy="${y+ry*.62}" rx="165" ry="112" fill="#b9a4ea" opacity="${o.bag??.42}" filter="url(#b)"/>`;
 g+=`<g clip-path="url(#${id})"><ellipse cx="${x}" cy="${y}" rx="${rx}" ry="${ry}" fill="url(#e)" stroke="${I}" stroke-width="12"/>
 <ellipse cx="${x+(o.gx??0)+34}" cy="${y-8}" rx="33" ry="38" fill="#fff"/><ellipse cx="${x+(o.gx??0)-40}" cy="${y+66}" rx="17" ry="19" fill="#c9b6ff" opacity=".9"/></g>`;
 if(o.lid!==null&&!o.open)g+=P(`M${x-168} ${y+lid+t*1.05} Q${x} ${y+lid-12} ${x+168} ${y+lid-t}`,34);
 else g+=P(`M${x-112} ${y-ry*.55} Q${x} ${y-ry*1.35} ${x+112} ${y-ry*.55}`,26);
 return g}
function face(o){let g='';for(const s of[-1,1]){g+=eye(s,o);
  const x=X(s*23),y=Y(o.by??16),t=(o.bt??0)*s;const r=s===1?(o.br??0):0;
  g+=`<path d="M${x-135} ${y+8+t-r} Q${x} ${y-54-r} ${x+135} ${y+8-t-r} L${x+130} ${y+36-t-r} Q${x} ${y-4-r} ${x-130} ${y+36+t-r}Z" fill="${I}" stroke="${I}" stroke-width="16" stroke-linejoin="round"/>`;
  g+=`<ellipse cx="${X(s*39)}" cy="${Y(-17)}" rx="96" ry="56" fill="#ff7f9d" opacity=".5" filter="url(#b)"/>`}
 // burun
 g+=P(`M${X(-1.6)} ${Y(-14)} Q${X(0)} ${Y(-16.4)} ${X(2)} ${Y(-14.2)}`,14);
 const m=Y(-27);
 g+={calm:P(`M${X(-5)} ${m} Q${X(2)} ${m+34} ${X(8)} ${m-20}`,24),
 sad:P(`M${X(-8)} ${m+22} Q${X(0)} ${m-36} ${X(8)} ${m+22}`,24),
 grit:`<rect x="${X(-10)}" y="${m-46}" width="${20*D}" height="92" rx="36" fill="#fff" stroke="${I}" stroke-width="20"/>`+P(`M${X(-9)} ${m} H${X(9)} M${X(-4)} ${m-44} V${m+44} M${X(4)} ${m-44} V${m+44}`,11),
 open:`<path d="M${X(-11)} ${m-46} Q${X(0)} ${m-20} ${X(11)} ${m-46} Q${X(11)} ${m+104} ${X(0)} ${m+108} Q${X(-11)} ${m+104} ${X(-11)} ${m-46}Z" fill="#5c1240" stroke="${I}" stroke-width="22" stroke-linejoin="round"/><ellipse cx="2048" cy="${m+72}" rx="66" ry="30" fill="#ff6f8c"/>`,
 oh:`<ellipse cx="2048" cy="${m+20}" rx="54" ry="78" fill="#5c1240" stroke="${I}" stroke-width="22"/>`}[o.m];
 return `<svg xmlns="http://www.w3.org/2000/svg" width="4096" height="2048"><defs><filter id="b" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="22"/></filter><linearGradient id="e" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1a0b45"/><stop offset=".6" stop-color="#341a7c"/><stop offset="1" stop-color="#6a45d0"/></linearGradient></defs><rect width="4096" height="2048" fill="#fffaf6"/>${g}</svg>`}
const S={};
S.f_calm=face({m:'calm',br:26});S.f_happy=face({m:'open',happy:1,by:17});S.f_angry=face({m:'grit',lid:-58,tilt:40,bt:50,by:12});
S.f_sad=face({m:'sad',lid:-34,tilt:-32,bt:-42,by:16});S.f_shock=face({m:'oh',open:1,lid:-400,ry:190,by:20,bag:.2});
S.f_kuch=face({m:'open',lid:-50,tilt:34,bt:46,by:14,bag:.2});
S.f_kuch=S.f_kuch;
// ---- kurtka 4096x2048: old tomoni u=.5, v 0 past .. 1 tepa
{let g=`<defs><linearGradient id="r" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ff4338"/><stop offset="1" stop-color="#d81f2c"/></linearGradient><filter id="b"><feGaussianBlur stdDeviation="26"/></filter></defs><rect width="4096" height="2048" fill="url(#r)"/>`;
 // bukilishlar
 for(const [x,y,l,r] of [[1250,1500,300,20],[1330,1610,360,8],[2840,1500,-300,20],[2760,1610,-360,8],[1100,560,260,-30],[2990,560,-260,-30],[300,1500,330,14],[3700,1540,-330,14],[520,620,300,-24],[3500,640,-300,-24]])g+=`<path d="M${x} ${y} q${l*.5} ${r-40} ${l} ${r+50}" stroke="#8c0f2b" stroke-width="54" opacity=".5" fill="none" stroke-linecap="round" filter="url(#b)"/><path d="M${x} ${y} q${l*.5} ${r-40} ${l} ${r+50}" stroke="#7a0d2b" stroke-width="13" fill="none" stroke-linecap="round"/>`;
 // atlas belbog'
 g+=`<rect y="905" width="4096" height="300" fill="#fff0d8"/><path d="M0 905H4096M0 1205H4096" stroke="${I}" stroke-width="18"/>`;
 for(let i=0;i<32;i++){const x=64+i*128;g+=`<path d="M${x} 940 L${x+48} 1055 L${x} 1170 L${x-48} 1055Z" fill="${['#1f3fc4','#ffb21c','#12a06b','#ffb21c'][i%4]}" stroke="${I}" stroke-width="9"/><path d="M${x} 1000 L${x+22} 1055 L${x} 1110 L${x-22} 1055Z" fill="#fff"/>`}
 // etak rezinkasi
 g+=`<rect y="1800" width="4096" height="248" fill="#fff0d8"/><path d="M0 1800H4096" stroke="${I}" stroke-width="20"/>`;for(let x=0;x<4096;x+=64)g+=`<path d="M${x} 1812V2048" stroke="#b79b8b" stroke-width="13"/>`;
 // zamok, cho'ntak
 g+=`<path d="M2048 0V2048" stroke="${I}" stroke-width="42"/><path d="M2048 0V2048" stroke="#ffd257" stroke-width="16" stroke-dasharray="17 11"/><rect x="2018" y="300" width="60" height="130" rx="24" fill="#ffd257" stroke="${I}" stroke-width="15"/>`;
 for(const s of[-1,1])g+=`<path d="M${2048+s*330} 1330 L${2048+s*560} 1640" stroke="${I}" stroke-width="58" stroke-linecap="round"/><path d="M${2048+s*330} 1330 L${2048+s*560} 1640" stroke="#fff0d8" stroke-width="28" stroke-linecap="round"/>`;
 // orqadagi yulduz (u=0/1)
 let st='';for(let i=0;i<10;i++){const a=-Math.PI/2+i*Math.PI/5,r=i%2?92:205;st+=(i?'L':'M')+(Math.cos(a)*r*.9)+' '+(500+Math.sin(a)*r)}
 for(const x of[0,4096])g+=`<path transform="translate(${x})" d="${st}Z" fill="#ffc62b" stroke="${I}" stroke-width="20" stroke-linejoin="round"/>`;
 S.jacket=`<svg xmlns="http://www.w3.org/2000/svg" width="4096" height="2048">${g}</svg>`}
// ---- yeng 1024x1024 (v bo'ylab), shim
const cloth=(c1,c2,d,ln,ex='')=>`<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="1024"><defs><linearGradient id="r" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${c1}"/><stop offset="1" stop-color="${c2}"/></linearGradient><filter id="b"><feGaussianBlur stdDeviation="12"/></filter></defs><rect width="1024" height="1024" fill="url(#r)"/>${ln.map(([x,y,l,r])=>`<path d="M${x} ${y} q${l*.5} ${r-26} ${l} ${r+12}" stroke="${d}" stroke-width="34" opacity=".45" fill="none" stroke-linecap="round" filter="url(#b)"/><path d="M${x} ${y} q${l*.5} ${r-26} ${l} ${r+12}" stroke="${d}" stroke-width="9" fill="none" stroke-linecap="round"/>`).join('')}${ex}</svg>`;
const F1=[[90,800,260,20],[560,850,300,0],[240,905,340,20],[700,740,220,24],[60,160,240,18],[600,200,250,14]],F2=[[80,90,300,30],[540,120,330,16],[220,210,300,22],[640,860,250,10],[120,820,280,20]];
S.sleeve1=cloth('#ff4338','#e6262e','#7a0d2b',F1,`<rect y="360" width="1024" height="210" fill="#fff0d8"/><path d="M0 360H1024M0 570H1024" stroke="${I}" stroke-width="22"/>`);
S.sleeve2=cloth('#ee2c31','#d81f2c','#7a0d2b',F2);
S.leg1=cloth('#34478f','#2c3b7c','#141b45',F1);S.leg2=cloth('#2e3f85','#26336d','#141b45',[...F2,[300,900,330,14],[60,940,300,10]]);
S.metal=`<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="256"><defs><linearGradient id="m"><stop offset="0" stop-color="#8f95b5"/><stop offset=".15" stop-color="#eef0ff"/><stop offset=".3" stop-color="#7c82a6"/><stop offset=".5" stop-color="#dfe3fa"/><stop offset=".68" stop-color="#6f7598"/><stop offset=".85" stop-color="#f4f5ff"/><stop offset="1" stop-color="#8f95b5"/></linearGradient></defs><rect width="1024" height="256" fill="url(#m)"/></svg>`;
// ---- do'ppi 4096x1024
{let g=`<defs><linearGradient id="k" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#241a55"/><stop offset="1" stop-color="#120a33"/></linearGradient></defs><rect width="4096" height="1024" fill="url(#k)"/>`;
 for(let i=0;i<8;i++){const x=256+i*512;g+=`<g transform="translate(${x-20} 560) scale(1.15,2.6)"><path d="M-52 96 C-78 10 -34 -92 40 -92 C98 -92 104 -18 58 -14 C32 -12 28 -34 40 -44 C-6 -46 -14 26 -52 96Z" fill="#fff"/><path d="M-40 52 C-46 4 -18 -52 14 -64" stroke="#120a33" stroke-width="9" fill="none" stroke-linecap="round"/><circle cx="78" cy="-104" r="13" fill="#fff"/></g><path d="M${x+256} 370 l15 60 l-15 60 l-15 -60Z" fill="#ffc62b"/>`}
 g+=`<rect y="880" width="4096" height="46" fill="#fff"/><rect y="956" width="4096" height="68" fill="#e5262f"/>`;for(let x=0;x<4096;x+=64)g+=`<path d="M${x} 868l32 -50l32 50Z" fill="#fff"/>`;
 S.cap=`<svg xmlns="http://www.w3.org/2000/svg" width="4096" height="1024">${g}</svg>`}
S.mayka=`<svg xmlns="http://www.w3.org/2000/svg" width="4096" height="2048"><defs><linearGradient id="q" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8b45ff"/><stop offset="1" stop-color="#5a22c8"/></linearGradient></defs><rect width="4096" height="2048" fill="#fffaf6"/>${[0,2048,4096].map(x=>`<path d="M${x-1024} 2048 V1050 Q${x-860} 900 ${x-640} 560 L${x-560} 0 H${x-330} L${x-300} 420 Q${x} 860 ${x+300} 420 L${x+330} 0 H${x+560} L${x+640} 560 Q${x+860} 900 ${x+1024} 1050 V2048Z" fill="url(#q)" stroke="#ffc62b" stroke-width="44"/>`).join('')}</svg>`;
(async()=>{const b=await chromium.launch();const only=process.argv[2];await Promise.all(Object.entries(S).filter(([k])=>!only||k.startsWith(only)).map(async([k,s])=>{const [,w,h]=s.match(/width="(\d+)" height="(\d+)"/).map(Number);const p=await b.newPage({viewport:{width:w,height:h}});await p.setContent('<body style="margin:0">'+s);await p.screenshot({path:'tex/'+k+'.png'});await p.close()}));await b.close()})();
