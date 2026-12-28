import React from 'react'; import {AbsoluteFill,Audio,interpolate,staticFile,useCurrentFrame} from 'remotion';
import {At,C,Finish,Flash,Leak,cl,f,shake} from './ui'; import {Comment,Split} from './Scenes'; import {Spine} from './Spine'; import {Cut,Suzani,T,Trail,sp} from './fx';
import {Above,Bed,Clapper,Comic,Dance,Dry,Eyes,Flood,Flow,Glass,Hook,Leave,LightBox,Lights,Name,Nerve,Ordeal,Pinchy,Recipe,Return,Ring,Seven,Sheets,Tapes,Tunnel,Verdict,Wall} from './V2';
const HITS=[.57,1.72,3.18,5.3,7.3,12.96,17.22,19.26,22.76,29.32,30.44,32.4,36.78,42.7,49.06,50.26,51.1,52.58,54.46,58.78,61.24,64.5,74.4,77.32,82.56,83.52];
// [start,end,scene,hold(s) under the next scene]
const S:[number,number,React.ReactNode,number?][]=[
 [0,1.04,<Hook/>],[1.04,2.38,<Sheets/>],[2.38,5.3,<Glass/>],
 [5.3,8.72,<Dance s={5.3} L={[['d1',5.3,6.1,'Z','L'],['d2',6.1,6.75,'L','U'],['d3',6.75,7.3,'U','S',[1.02,1.1]],['d4',7.3,7.98,'S','R'],['b2',7.98,8.72,'R',undefined]]}/>,.4],
 [8.72,11.74,<Suzani><Name/></Suzani>],[11.74,15.3,<Tunnel/>],[15.3,18.84,<Wall/>],[18.84,22.04,<Seven/>],[22.04,24.7,<Ring/>],[24.7,27.48,<Lights/>],[27.48,29.32,<Leave/>],[29.32,30.44,<Return/>],
 [30.44,31.5,<Cut id="r1" d={32} in="Z" z={[1.3,1.05]}><Trail id="r1"/></Cut>],[31.5,33.22,<Ordeal/>],[33.22,34.88,<LightBox/>],[34.88,37.9,<SpineS/>],[37.9,39.02,<Recipe/>],[39.02,42.02,<Bed/>],[42.02,44.32,<Nerve/>],[44.32,47.48,<RodsS/>],
 [47.48,52.58,<><Split/><At a={51-47.48} b={9}><Tapes/></At></>],
 [52.58,55.38,<><Dance s={52.58} L={[['b1',52.58,53.4,'Z','L'],['q3',53.4,54.04,'L','R'],['b2',54.04,54.6,'R','S'],['28',54.6,55.38,'S',undefined]]}/><At a={0} b={.8}><Tapes cut/></At></>,.4],
 [55.38,57.4,<Suzani><Cut id="30" d={61} out="S" z={[1.25,1.05]}><Trail id="30"/></Cut></Suzani>],[57.4,60.04,<Above/>],[60.04,62.8,<Comic/>],[62.8,66.2,<Clapper/>],[66.2,70.4,<Eyes/>],[70.4,73.84,<Flood/>],[73.84,75.16,<Dry/>],[75.16,78.7,<Pinchy/>,.4],
 [78.7,81.3,<Suzani><Flow/></Suzani>],[81.3,83.52,<Verdict/>],[83.52,85.1,<><Cut id="50" d={50} in="Z" z={[1.02,1.16]}/><Comment/></>],
];
export const Main=()=>{const t=useCurrentFrame();const[x,y]=shake(t,HITS,30);
 return <AbsoluteFill style={{background:C.ink}}><Audio src={staticFile('audio.wav')}/><AbsoluteFill style={{transform:`translate(${x}px,${y}px) scale(${1+Math.min(.06,(Math.abs(x)+Math.abs(y))/450)})`}}>
  {S.map(([a,b,c,h=0])=><At key={a} a={a} b={b+h}>{c}</At>)}
  {[5.3,29.32,30.44,52.58,64.5,77.32,83.52].map(a=><Flash key={a} at={a}/>)}{[3.18,36.78,42.7,49.06,50.26].map(a=><Flash key={a} at={a} c={C.red} o={.6}/>)}{[7.3,22.04,57.4,81.3].map(a=><Leak key={a} at={a}/>)}
 </AbsoluteFill><Finish/></AbsoluteFill>};
const Bgx=()=>{const t=useCurrentFrame();return <><AbsoluteFill style={{opacity:.18,backgroundImage:'linear-gradient(#58b7ff 2px,transparent 2px),linear-gradient(90deg,#58b7ff 2px,transparent 2px)',backgroundSize:'108px 108px',maskImage:'radial-gradient(circle,#000,transparent 72%)'}}/><div style={{position:'absolute',left:0,right:0,height:5,top:(t*31)%1920,background:'#8fd6ff',boxShadow:'0 0 46px 14px rgba(88,183,255,.5)',opacity:.55}}/></>};
const SpineScene=()=>{const t=useCurrentFrame();const h=f(36.78)-f(34.88);const p=interpolate(t,[h,h+7],[1,0],cl);
 return <AbsoluteFill style={{background:'radial-gradient(circle at 50% 48%,#0b2136,#03060c 72%)'}}><Bgx/><Spine mode="crack" hit={36.78-34.88}/>
  {t>=h&&<svg viewBox="0 0 1080 1920" style={{position:'absolute',inset:0,filter:`drop-shadow(0 0 22px ${C.red})`}}>{['M770 900L690 930L640 905L575 965L520 940L455 985L390 965L300 1010','M640 905L620 850L655 815','M520 940L505 1010L540 1050'].map((d,i)=><path key={i} d={d} pathLength={1} strokeDasharray="1 1" strokeDashoffset={p} stroke="#fff" strokeWidth={i?6:11} fill="none" strokeLinejoin="round"/>)}</svg>}
  {t>=h&&<T c="DARZ" s={380} y={1250} d={91} from={h}/>}</AbsoluteFill>};
const Rods=()=>{const t=useCurrentFrame();return <AbsoluteFill style={{background:'radial-gradient(circle at 50% 48%,#10202f,#03060c 72%)'}}><Bgx/><Spine mode="rods" hit={45.3-44.32}/><T c="TEMIR" s={360} y={1370} d={95} from={f(45.46)-f(44.32)} />
  {[45.46,45.7,46,46.16,46.32,46.48].map((a,j)=>{const k=t-f(a-44.32);return k<0||k>12?null:<svg key={a} viewBox="0 0 1080 1920" style={{position:'absolute',inset:0}}>{Array.from({length:12},(_,i)=>{const q=i/12*6.283+j,r=20+k*26;const X=j%2?690:390,Y=620+j*140;return <line key={i} x1={X+Math.cos(q)*r} y1={Y+Math.sin(q)*r+k*k} x2={X+Math.cos(q)*(r+44)} y2={Y+Math.sin(q)*(r+44)+k*k*1.2} stroke={i%2?'#fff':C.gold} strokeWidth={7*(1-k/12)} strokeLinecap="round"/>})}</svg>})}</AbsoluteFill>};
function SpineS(){return <SpineScene/>} function RodsS(){return <Rods/>}
