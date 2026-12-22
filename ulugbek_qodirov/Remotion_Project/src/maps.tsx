import React from 'react';
import {AbsoluteFill,Img,staticFile} from 'remotion';
import {geoMercator,geoOrthographic,geoPath,geoInterpolate,geoGraticule10} from 'd3-geo';
import {feature} from 'topojson-client';
import world from 'world-atlas/countries-50m.json';
import {C,ip,io,lin,sp,useT} from './kit';
const all=(feature(world as any,(world as any).objects.countries) as any).features as any[];
const uz=all.find(f=>f.id==='860'||f.properties.name==='Uzbekistan');
const near=all.filter(f=>['Kazakhstan','Turkmenistan','Kyrgyzstan','Tajikistan','Afghanistan','Iran','China'].includes(f.properties.name));
export const TASH:[number,number]=[69.24,41.3];
const pr=geoMercator().fitExtent([[50,560],[1030,1260]],uz);
const pth=geoPath(pr);const uzD=pth(uz)!;const nearD=near.map(f=>pth(f)!);
const cities:[number,number][]=[[69.24,41.3],[66.97,39.65],[64.42,39.77],[59.6,42.46],[60.63,41.55],[71.78,40.38],[72.34,40.78],[71.67,41],[65.79,38.86],[67.28,37.22],[65.37,40.1],[67.84,40.12]];
const tiles=['suit','khan','kazbek','young','kt7','singer','desert','jasur','kt3','lion','borilar','baron','today','car','oyin','kt6','af1','winter','sarvinoz','baxt'];
export const UzMap:React.FC<{a:number}>=({a})=>{
  const t=useT();const [tx,ty]=pr(TASH)!;
  const draw=ip(t,[a,a+.75],[1,0],io);const fill=ip(t,[a+.45,a+1.0],[0,1]);
  const tilt=ip(t,[a,a+1.4],[58,24]);const sc=ip(t,[a,a+1.2],[2.7,1.1]);const drift=lin(t,[a+1.2,a+2.6],[0,.07]);
  return <AbsoluteFill style={{perspective:1500}}><AbsoluteFill style={{transform:`rotateX(${tilt}deg) rotateZ(${lin(t,[a,a+2.4],[-5,1])}deg) scale(${sc+drift})`,transformOrigin:`${tx*.8}px ${ty}px`}}>
    <svg width={1080} height={1920} style={{overflow:'visible'}}>
      <defs><clipPath id="uz"><path d={uzD}/></clipPath><filter id="gl" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="22"/></filter></defs>
      {nearD.map((d,i)=><path key={i} d={d} fill="rgba(244,235,218,.035)" stroke="rgba(244,235,218,.2)" strokeWidth={1.4}/>)}
      <path d={uzD} fill="none" stroke={C.hot} strokeWidth={16} opacity={fill*.8} filter="url(#gl)"/>
      <g clipPath="url(#uz)">
        <rect x={0} y={500} width={1080} height={800} fill="#1b1410"/>
        {tiles.map((n,i)=>{const c=i%5,r=Math.floor(i/5);const x=30+c*205,y=545+r*182;const d=Math.hypot(x+100-tx,y+90-ty)/1000;const p=sp(t,a+.35+d*.75,14,150);
          return <g key={n} transform={`translate(${x+102} ${y+90}) scale(${p})`} opacity={p}><foreignObject x={-102} y={-90} width={204} height={181}><Img src={staticFile(`i/${n}.jpg`)} style={{width:204,height:181,objectFit:'cover',objectPosition:n==='desert'?'50% 8%':n==='sarvinoz'?'70% 50%':'50% 25%',filter:'sepia(.35) contrast(1.1) saturate(.9)'}}/></foreignObject></g>})}
      </g>
      <path d={uzD} fill="none" stroke={C.ivory} strokeWidth={5} strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={draw}/>
      {[0,.35,.7].map(k=>{const q=lin(t,[a+.3+k,a+1.4+k],[0,1]);return <circle key={k} cx={tx} cy={ty} r={q*620} fill="none" stroke={C.hot} strokeWidth={7*(1-q)} opacity={q>0?1-q:0}/>})}
      {cities.map((c,i)=>{const [x,y]=pr(c)!;const p=sp(t,a+.5+i*.07,10,220);return <g key={i} transform={`translate(${x} ${y}) scale(${p})`}><circle r={11} fill={C.hot}/><circle r={5} fill="#fff"/></g>})}
    </svg></AbsoluteFill></AbsoluteFill>;
};
/** Globe: a flight leaves Tashkent westward (dir=1) or comes home (dir=-1). Destination deliberately unlabelled: the voice only says "abroad". */
export const Globe:React.FC<{a:number;b:number;dir?:1|-1}>=({a,b,dir=1})=>{
  const t=useT();const far:[number,number]=[-74,40.7];const it=geoInterpolate(TASH,far);
  const raw=ip(t,[a+.05,b-.1],[0,1],io);const k=dir===1?raw:1-raw;
  const c=it(Math.min(1,Math.max(0,k*.86+.07)));const R=ip(t,[a,b],dir===1?[900,640]:[640,980],io);
  const p=geoOrthographic().translate([540,930]).scale(R).rotate([-c[0],-c[1]*.75+8]).clipAngle(90);const g=geoPath(p);
  const pts=Array.from({length:81},(_,i)=>it(dir===1?i/80*k:1-(i/80)*(1-k)));
  const line=g({type:'LineString',coordinates:pts} as any)||'';const guide=g({type:'LineString',coordinates:Array.from({length:81},(_,i)=>it(i/80))} as any)||'';
  const h=p(it(k)),h2=p(it(Math.min(1,Math.max(0,k+.01*dir))));const h0=p(it(Math.min(1,Math.max(0,k-.01*dir))));
  const ang=h2&&h0?Math.atan2(h2[1]-h0[1],h2[0]-h0[0])*180/Math.PI:0;const o=p(TASH);const vis=(q:[number,number])=>{const r=p.rotate();const d=geoInterpolate([-r[0],-r[1]],q);return (d as any).distance<1.5};
  return <AbsoluteFill style={{background:'radial-gradient(60% 45% at 50% 48%,#2b3b47,#0d1216 80%)'}}><svg width={1080} height={1920}>
    <defs><radialGradient id="sea" cx=".38" cy=".32"><stop offset="0" stopColor="#2f4656"/><stop offset="1" stopColor="#0c1319"/></radialGradient><filter id="g2"><feGaussianBlur stdDeviation="26"/></filter></defs>
    <circle cx={540} cy={930} r={R+16} fill="#7fa6bd" opacity={.4} filter="url(#g2)"/><circle cx={540} cy={930} r={R} fill="url(#sea)"/>
    <path d={g(geoGraticule10())||''} fill="none" stroke="#fff" strokeOpacity={.08} strokeWidth={2}/>
    <path d={g({type:'FeatureCollection',features:all} as any)||''} fill="#d9cbb0" fillOpacity={.86} stroke="#3b4a52" strokeWidth={1.2}/>
    <path d={g(uz)||''} fill={C.hot}/>
    <path d={guide} fill="none" stroke="#0b0908" strokeOpacity={.45} strokeWidth={5} strokeDasharray="4 18" strokeLinecap="round"/>
    <path d={line} fill="none" stroke={C.hot} strokeWidth={12} strokeLinecap="round"/>
    {o&&vis(TASH)&&<><circle cx={o[0]} cy={o[1]} r={18} fill={C.hot}/><circle cx={o[0]} cy={o[1]} r={7} fill="#fff"/></>}
    {h&&<g transform={`translate(${h[0]} ${h[1]}) rotate(${ang}) scale(4.6)`}><path d="M20 0 C20-2 17-3 14-3 L6-3 L-3-17 L-7-17 L-2-3 L-10-3 L-14-8 L-17-8 L-15 0 L-17 8 L-14 8 L-10 3 L-2 3 L-7 17 L-3 17 L6 3 L14 3 C17 3 20 2 20 0Z" fill="#fff" stroke="#0b0908" strokeWidth={1}/></g>}
  </svg></AbsoluteFill>;
};
