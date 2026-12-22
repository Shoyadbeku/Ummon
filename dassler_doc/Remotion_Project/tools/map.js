const t=require('./rp/node_modules/topojson-client'),w=require('./rp/node_modules/world-atlas/countries-50m.json'),fs=require('fs');
const f=t.feature(w,w.objects.countries).features;const S=95,lon0=10.5,lat0=51;
const m=l=>Math.log(Math.tan(Math.PI/4+l*Math.PI/360))*180/Math.PI;
const P=([x,y])=>[960+(x-lon0)*S,540-(m(y)-m(lat0))*S];
const names=['Germany','France','Switzerland','Austria','Italy','Czechia','Poland','Netherlands','Belgium','Denmark','Luxembourg','Slovenia','Hungary','Slovakia','Liechtenstein','United Kingdom','Sweden','Croatia'];
const o={};for(const n of names){const c=f.find(c=>c.properties.name===n);if(!c){console.log('no',n);continue}
const polys=c.geometry.type==='Polygon'?[c.geometry.coordinates]:c.geometry.coordinates;
o[n]=polys.map(p=>p.map(r=>{const q=r.map(P);if(!q.some(([x,y])=>x>-900&&x<2900&&y>-700&&y<1800))return'';return'M'+q.map(a=>a.map(v=>v.toFixed(1)).join(',')).join('L')+'Z'}).join('')).join('')}
fs.writeFileSync('rp/src/map.json',JSON.stringify({countries:o,herzo:P([10.882,49.568]),berlin:P([13.405,52.52]),nurnberg:P([11.077,49.453]),munich:P([11.58,48.14])}));
