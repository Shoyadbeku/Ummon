import fs from 'fs'; import {createRequire} from 'module'; const req=createRequire(new URL('../remotion/package.json',import.meta.url).pathname);
const {geoMercator,geoPath,geoInterpolate}=await import(req.resolve('d3-geo'));
const g=JSON.parse(fs.readFileSync(process.argv[2])); const prj=geoMercator().center([70.6,41.05]).scale(9800).translate([540,960]).clipExtent([[-1500,-900],[2300,2800]]); const path=geoPath(prj);
const simp=(d)=>d&&d.replace(/(\d+\.\d)\d+/g,'$1');
const thin=(f,e)=>{const t=(r)=>{const o=[r[0]];for(const p of r){const q=o[o.length-1];if(Math.hypot(p[0]-q[0],p[1]-q[1])>e)o.push(p)}o.push(r[0]);return o.length>4?o:r};const c=f.geometry.coordinates;return {...f,geometry:{...f.geometry,coordinates:f.geometry.type==='Polygon'?c.map(t):c.map(p=>p.map(t))}}};
const near=['Uzbekistan','Kazakhstan','Kyrgyzstan','Tajikistan']; const out={uz:[],other:[]};
for(const f of g.features){const a=f.properties.admin;if(!near.includes(a))continue;const d=simp(path(thin(f,0.012)));if(!d)continue;(a==='Uzbekistan'?out.uz:out.other).push({n:f.properties.name,d})}
out.pts={chortoq:prj([71.82,41.07]),toshkent:prj([69.28,41.31])};
fs.writeFileSync(new URL('../remotion/src/data/map.json',import.meta.url),JSON.stringify(out));console.log(out.uz.map(x=>x.n).join(),out.pts,JSON.stringify(out).length)
