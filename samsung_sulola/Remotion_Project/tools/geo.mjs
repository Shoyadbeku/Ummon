// world-atlas -> yengil SVG yo'llar. ea: Sharqiy Osiyo ko'rinishi (1920x1080), kr: Koreya Respublikasi silueti (~600x760)
import fs from 'fs';import * as t from 'topojson-client';import {geoMercator,geoPath} from 'd3-geo';
const rd=f=>JSON.parse(fs.readFileSync(f)),w50=rd('node_modules/world-atlas/countries-50m.json'),w10=rd('node_modules/world-atlas/countries-10m.json');
const f50=t.feature(w50,w50.objects.countries).features,f10=t.feature(w10,w10.objects.countries).features,by=(F,i)=>F.find(f=>+f.id===i);
const ea=geoMercator().center([131,37.2]).scale(2600).translate([960,520]).clipExtent([[-300,-300],[2220,1380]]),pe=geoPath(ea).digits(1);
const out={ea:{}};for(const [k,i] of [['kr',410],['kp',408],['jp',392],['cn',156],['ru',643]]) out.ea[k]=pe(by(f50,i));
out.pt={tegu:ea([128.6,35.87]),seul:ea([126.98,37.56]),tokio:ea([139.7,35.7])}; 
const kr=by(f10,410),pk=geoMercator().fitExtent([[0,0],[600,760]],{type:'Polygon',coordinates:[[[126,34.2],[126,38.7],[129.7,38.7],[129.7,34.2],[126,34.2]]]});
const g={type:'MultiPolygon',coordinates:kr.geometry.coordinates.filter(p=>{const c=p[0][0];return c[0]>125.9&&c[0]<129.7&&c[1]>34.1})};
out.kr=geoPath(pk).digits(1)(g);fs.writeFileSync('src/geo.json',JSON.stringify(out));console.log(fs.statSync('src/geo.json').size,out.pt,geoPath(pk).bounds(g));
