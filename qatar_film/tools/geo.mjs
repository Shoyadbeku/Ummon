// world-atlas -> yengil SVG yo'llar (x = lon*cos(25°), y = -lat)
import fs from 'fs';import * as t from 'topojson-client';
const K=Math.cos(25*Math.PI/180),rd=f=>JSON.parse(fs.readFileSync(f));
const w50=rd('node_modules/world-atlas/countries-50m.json'),w10=rd('node_modules/world-atlas/countries-10m.json');
const ring=(r,p)=>'M'+r.map(([x,y])=>(x*K).toFixed(p)+','+(-y).toFixed(p)).join('L')+'Z';
const path=(g,p=2)=>{const P=g.type==='Polygon'?[g.coordinates]:g.coordinates;return P.map(q=>q.map(r=>ring(r,p)).join('')).join('')};
const out={};const want={Qatar:3,'Saudi Arabia':2,'United Arab Emirates':3,Bahrain:3,Kuwait:3,Oman:2,Iran:2,Iraq:2};
for(const f of t.feature(w10,w10.objects.countries).features) if(want[f.properties.name]) out[f.properties.name]=path(f.geometry,want[f.properties.name]);
for(const f of t.feature(w50,w50.objects.countries).features) if(['Egypt','Israel','United Kingdom','France','Japan','United States of America','Switzerland'].includes(f.properties.name)) out[f.properties.name]=path(f.geometry);
const m=t.mesh(w50,w50.objects.countries);
out.borders=m.coordinates.filter(l=>l.some(([x,y])=>x>-130&&x<155&&y>-20&&y<72)).map(l=>'M'+l.map(([x,y])=>(x*K).toFixed(2)+','+(-y).toFixed(2)).join('L')).join('');
// Toshkent viloyati va Qatar — bir xil masshtabda (km)
const adm=rd(process.argv[2]).features.filter(f=>f.properties.admin==='Uzbekistan'&&f.properties.name==='Tashkent').sort((a,b)=>JSON.stringify(b.geometry).length-JSON.stringify(a.geometry).length)[0].geometry;
const km=(g)=>{const P=(g.type==='Polygon'?[g.coordinates]:g.coordinates);let a=P.flat(2);const la=a.reduce((s,p)=>s+p[1],0)/a.length,lo=a.reduce((s,p)=>s+p[0],0)/a.length,c=Math.cos(la*Math.PI/180)*111.32;let area=0;
 const d=P.map(q=>q.map(r=>{const z=r.map(([x,y])=>[(x-lo)*c,-(y-la)*110.9]);let s=0;for(let i=1;i<z.length;i++)s+=z[i-1][0]*z[i][1]-z[i][0]*z[i-1][1];area+=s/2;return'M'+z.map(p=>p.map(v=>v.toFixed(1)).join(',')).join('L')+'Z'}).join('')).join('');return{d,area:Math.abs(area)}};
out.kmQatar=km(t.feature(w10,w10.objects.countries).features.find(f=>f.properties.name==='Qatar').geometry);out.kmTosh=km(adm);
console.log(out.kmQatar.area,out.kmTosh.area);fs.writeFileSync('src/geo.json',JSON.stringify(out));console.log(fs.statSync('src/geo.json').size)
