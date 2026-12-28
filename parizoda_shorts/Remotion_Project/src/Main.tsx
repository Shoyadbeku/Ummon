import React from 'react'; import {AbsoluteFill,Audio,interpolate,staticFile,useCurrentFrame} from 'remotion';
import {SHOTS} from './shots'; import {At,Burst,C,Center,Finish,Flash,Leak,Shade,Shot,Vid,Word,cl,f,shake} from './ui';
import {Comment,DateScene,Depth,Drop,Ecg,FamilyScene,Lower,Months,Pinch,Player,Rain,Split,Tears,ThirtyScene} from './Scenes'; import {Spine} from './Spine';
const HITS=[0.02,1.8,3.18,5.3,12.96,17.22,19.26,22.76,29.32,30.44,36.78,41.14,42.7,49.06,50.26,51,52.58,54.46,58.78,74.4,77.32,83.52];
const W=(a:number,b:number,top:number,size:number,txt:string,color?:string)=><At a={a} b={b}><Shade from={45}/><Center top={top}><Word size={size} d={f(b)-f(a)} color={color}>{txt}</Word></Center></At>;
export const Main=()=>{const t=useCurrentFrame();const[x,y]=shake(t,HITS);
 return <AbsoluteFill style={{background:C.ink}}><Audio src={staticFile('audio.wav')}/>
  <AbsoluteFill style={{transform:`translate(${x}px,${y}px) scale(${1+Math.min(.05,(Math.abs(x)+Math.abs(y))/500)})`}}>
   {SHOTS.map((s,i)=>{const n=SHOTS[i+1];const d=f(s.b)-f(s.a);const joined=n&&Math.abs(n.a-s.b)<.02;const o=joined&&['whipL','whipR','spin','zoom'].includes(n.fx)?n.fx:undefined;
     const hold=n&&n.fx==='fade'&&joined?7:0;return <At key={s.id} a={s.a} b={s.b+hold/30}><Shot id={s.id} d={d} fx={s.fx} out={o} grade={s.grade}/></At>})}
   {/* HOOK */}
   <At a={0} b={1.04}><Burst n={18}/><Shade from={40}/></At><At a={0} b={1.12}><Center top={1190}><Word size={118} d={33} delay={-16}>SHIFOKORLAR</Word></Center></At>
   {W(1.8,3.18,1130,300,'6 OY',C.gold)}<At a={2.38} b={3.18}><Ecg y={820} n={20} c={C.ice}/></At>
   <At a={3.18} b={5.3}><AbsoluteFill style={{background:'rgba(120,0,12,.34)',mixBlendMode:'multiply'}}/></At>{W(3.2,5.25,1130,212,'FALAJ',C.red)}
   <At a={5.3} b={6.1}><Burst/></At>{W(7.12,8.72,1200,112,'DAVOM ETDI',C.gold)}
   <At a={8.76} b={10.3}><Shade/><Lower small="Taxallusi" big="PARIZODA" d={46} size={136}/></At>
   <At a={10.32} b={11.74}><Shade/><Lower small="Asl ismi" big="DILNOZA|SAFAROVA" d={43} size={132}/></At>
   <At a={11.74} b={15.3}><DateScene/></At><At a={15.3} b={18.84}><FamilyScene/></At>
   {W(19.26,20.68,1180,216,'7 YOSH',C.gold)}
   <At a={22.04} b={24.7}><ThirtyScene/></At>
   {W(26.98,29.3,1240,92,'KETISH KERAKMI?')}
   {W(30.44,31.5,1150,106,'DAVOM ETGAN',C.gold)}<At a={30.44} b={31.5}><Burst n={34}/></At>
   {W(31.6,33.2,1200,104,'ENG OG‘IR',C.ivory)}<At a={33.2} b={34.88}><Ecg y={1240} n={42}/></At>
   <At a={34.88} b={37.9}><SpineScene/></At>
   <At a={39.02} b={42.02}><AbsoluteFill style={{background:'rgba(6,8,14,.35)'}}/><Center top={600}><Word size={120} d={90}>TO‘SHAKDA</Word></Center><Months/></At>
   <At a={42.02} b={44.32}><Ecg y={760} flat={1} n={34}/></At>{W(42.7,44.3,1000,196,'FALAJ',C.red)}
   <At a={44.32} b={47.48}><Rods/></At>
   <At a={47.48} b={52.58}><Split/></At>
   <At a={52.58} b={53.24}><Burst n={34}/></At>{W(54.46,55.38,1190,102,'TO‘XTAMAGAN',C.gold)}
   <At a={57.4} b={60.04}><Depth/></At>{W(58.42,60,1290,88,'HAMMASIDAN USTUN')}
   {W(61.24,62.78,1230,104,'KULGILI VOQEA',C.gold)}
   <At a={62.95} b={64.5}><Shade/><Lower big="OZODA|NURSAIDOVA" d={46} size={124} top={1200}/></At>
   <At a={64.5} b={66.2}><Player/></At>
   {W(67.62,69.2,1210,92,'YIG‘LASHI KERAK')}
   <At a={69.3} b={70.4}><Tears val={()=>0}/></At>
   <At a={70.4} b={73.84}><Rain/><Tears val={q=>Math.floor(Math.min(99,q*q/100+1))}/></At>
   {W(74.4,75.16,1160,240,'YO‘Q',C.red)}
   <At a={77.32} b={78.7}><Pinch/></At>
   {W(81.3,83.5,1130,150,'ENG ZO‘R')}<At a={82.56} b={83.5}><Center top={1300}><Word size={104} d={28} color={C.gold}>RAQQOSAMI?</Word></Center></At>
   <At a={83.52} b={85.1}><Shade/><Comment/></At>
   {[3.18,5.3,29.32,30.44,52.58,54.46,77.32,83.52].map(a=><Flash key={a} at={a}/>)}{[36.78,42.7,49.06,50.26].map(a=><Flash key={a} at={a} c={C.red} o={.6}/>)}
   {[8.72,18.84,24.7,57.4,60.04,78.7].map(a=><Leak key={a} at={a}/>)}
  </AbsoluteFill><Finish/></AbsoluteFill>};
const SpineScene=()=>{const t=useCurrentFrame();const h=f(36.78)-f(34.88);const p=interpolate(t,[h,h+7],[1,0],cl);
 return <AbsoluteFill style={{background:'radial-gradient(circle at 50% 48%,#0b2136,#03060c 72%)'}}><Grid/><Spine mode="crack" hit={36.78-34.88}/>
  {t>=h&&<svg viewBox="0 0 1080 1920" style={{position:'absolute',inset:0,filter:`drop-shadow(0 0 22px ${C.red})`}}>{['M770 900L690 930L640 905L575 965L520 940L455 985L390 965L300 1010','M640 905L620 850L655 815','M520 940L505 1010L540 1050'].map((d,i)=><path key={i} d={d} pathLength={1} strokeDasharray="1 1" strokeDashoffset={p} stroke="#fff" strokeWidth={i?6:11} fill="none" strokeLinejoin="round"/>)}</svg>}
  <Center top={300}><Word size={66} d={91} delay={5} color="#BfE6ff">UMURTQA POG‘ONASI</Word></Center>{t>=h&&<Center top={1330}><Word size={156} d={91} delay={h}>DARZ</Word></Center>}</AbsoluteFill>};
const Rods=()=><AbsoluteFill style={{background:'radial-gradient(circle at 50% 48%,#10202f,#03060c 72%)'}}><Grid/><Spine mode="rods" hit={45.3-44.32}/><Center top={270}><Word size={170} d={95} delay={f(45.46)-f(44.32)}>TEMIR</Word></Center></AbsoluteFill>;
const Grid=()=>{const t=useCurrentFrame();return <><AbsoluteFill style={{opacity:.16,backgroundImage:'linear-gradient(#58b7ff 2px,transparent 2px),linear-gradient(90deg,#58b7ff 2px,transparent 2px)',backgroundSize:'108px 108px',maskImage:'radial-gradient(circle,#000,transparent 72%)'}}/><div style={{position:'absolute',left:0,right:0,height:5,top:(t*31)%1920,background:'#8fd6ff',boxShadow:'0 0 46px 14px rgba(88,183,255,.5)',opacity:.55}}/></>};
