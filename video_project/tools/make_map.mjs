import fs from 'fs';
import {geoMercator,geoPath} from 'd3-geo';
import {feature} from 'topojson-client';
const topo=JSON.parse(fs.readFileSync('node_modules/world-atlas/countries-50m.json','utf8'));
const all=feature(topo,topo.objects.countries).features;
const br=all.find(f=>f.properties.name==='Brazil');
const W=900,H=900;
const proj=geoMercator().fitExtent([[40,40],[W-40,H-40]],br);
const path=geoPath(proj);
const d=path(br);
const pts={niteroi:[-43.10,-22.88],campos:[-41.32,-21.75],saoPaulo:[-46.63,-23.55],rio:[-43.17,-22.91]};
const out={W,H,d,pts:Object.fromEntries(Object.entries(pts).map(([k,v])=>[k,proj(v)]))};
// context: neighbours
const ctx=all.filter(f=>['Argentina','Uruguay','Paraguay','Bolivia','Peru','Colombia','Venezuela','Guyana','Suriname','Chile','Ecuador','France'].includes(f.properties.name)).map(f=>path(f)).filter(Boolean);
out.ctx=ctx;
fs.writeFileSync('src/mapdata.ts','export const MAP='+JSON.stringify(out)+' as const;\n');
console.log(out.pts, d.length);
