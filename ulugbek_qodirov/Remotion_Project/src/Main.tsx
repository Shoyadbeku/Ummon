import React from 'react';
import {AbsoluteFill,Audio,random,staticFile} from 'remotion';
import {At,C,Finish,Flash,HEAD,In,Leak,MB,Para,Pic,Rise,S,SERIF,Shade,Shot,Slam,Vid,inn,io,ip,lin,shake,sp,useT} from './kit';
import {Globe,UzMap} from './maps';
const Cam:React.FC<{at:number;amp?:number;children:React.ReactNode}>=({at,amp,children})=>{const s=shake(useT(),at,amp);return <AbsoluteFill style={{transform:`translate(${s.x}px,${s.y}px) scale(${s.x?1.03:1})`}}>{children}</AbsoluteFill>};

/* 1. HOOK 0.00–2.76 */
const Face:React.FC<{n:string;pos:string;z:number;o:string}>=({n,pos,z,o})=>{const t=useT();return <AbsoluteFill style={{background:C.ink}}><Pic n={n} style={{objectPosition:pos,transform:`scale(${z+t*.35})`,transformOrigin:o,filter:'contrast(1.2) saturate(.75)'}}/></AbsoluteFill>};
const Hook=()=>{const t=useT();const cut=ip(t,[1.98,2.22],[0,1],io);const drop=ip(t,[2.26,2.72],[0,1],inn);const push=ip(t,[.4,.85],[1.9,1]);const sh=shake(t,2.0,20);
  return <AbsoluteFill style={{background:C.ink}}>
    <MB x={(push-1)*22} y={(push-1)*22}><AbsoluteFill style={{transform:`translate(${sh.x}px,${sh.y}px) scale(${push}) rotate(${lin(t,[.4,2.7],[-2.2,.6])}deg)`}}>
      <Para n="kids" a={.4} b={2.76} pos="45% 50%" bg={[1.5,1.4]} fg={[.94,1.04]} dy={330} filter="contrast(1.08) saturate(.82)" origin="50% 40%"
        mid={<><AbsoluteFill style={{background:'rgba(20,8,10,.35)'}}/><At y={205}><div style={{position:'relative',transform:`translateY(${drop*900}px) rotate(${drop*16}deg)`,opacity:1-drop}}>
          <Slam s="AKTYOR" at={.86} size={345} from={3} color={cut>.5?'#b9a99a':C.ivory}/>
          <svg style={{position:'absolute',left:60,top:120}} width={960} height={140}><path d="M10 95 C220 40 420 110 620 52 S860 80 950 30" fill="none" stroke={C.hot} strokeWidth={34} strokeLinecap="round" pathLength={1} strokeDasharray="1 2" strokeDashoffset={1-cut} opacity={cut>0?1:0}/></svg>
        </div></At></>}/>
    </AbsoluteFill></MB>
    <Shade top={.15} bottom={.45}/>
  </AbsoluteFill>};
/* 2. MAP */
const MapS=()=>{const a=2.76;return <AbsoluteFill style={{background:C.ink}}><Vid n="tash" filter="sepia(.5) brightness(.8)" style={{opacity:.55}}/><UzMap a={a}/>
  <At y={300}><Rise s="BUTUN" at={3.5} size={150} color={C.hot}/></At><At y={1290}><Rise s="O‘ZBEKISTON" at={3.72} size={222}/></At></AbsoluteFill>};
/* 3. TITLE */
const Title=()=>{const a=5.02;return <Cam at={5.36} amp={16}><Shot a={a} b={6.78} dir="punch" z={[1,1.03]}><Para n="desert" a={a} b={6.78} pos="50% 0%" bg={[1.3,1.16]} fg={[1.0,1.07]} dy={250} origin="50% 0%" filter="contrast(1.12) saturate(.85)" bgFilter="brightness(.62) sepia(.4)"
  mid={<At y={120}><Rise s="ULUG‘BEK" at={5.34} size={305} color={C.hot} gap={.02}/></At>}/></Shot>
  <Shade top={0} bottom={.85}/><At y={1130}><Rise s="QODIROV" at={5.66} size={320} gap={.02}/></At><At y={1470}><Rise s="hikoyasi" at={6.1} size={130} font={SERIF} color={C.gold}/></At></Cam>};
/* 4–6. ARMY → SCHOOL → DREAM OUT */
const Army=()=>{const t=useT();return <><S a={6.78} b={7.76}><Shot a={6.78} b={7.76} dir="u" z={[1.25,1.05]} rot={2}><Vid n="toys" filter="contrast(1.12) saturate(.9)"/></Shot></S>
  <S a={7.76} b={8.8}><Shot a={7.76} b={8.8} dir="punch" z={[1.02,1.12]}><Vid n="march" filter="grayscale(.65) contrast(1.25) brightness(.82) sepia(.2)"/></Shot></S>
  {t>7.7&&<><Shade top={.65} bottom={.3}/><At y={270}><Slam s="HARBIY" at={7.8} size={330}/></At><At y={640}><Rise s="bo‘lish orzusi" at={8.2} size={132} font={SERIF} color={C.gold}/></At></>}</>};
const School=()=>{const t=useT();const w=ip(t,[8.8,9.35],[0,1],io);const ar=ip(t,[9.0,9.75],[0,1],io);const second=t>=10.18;
  return <AbsoluteFill style={{background:C.ink}}>
    <AbsoluteFill style={{transform:`translateY(${-w*430}px) scale(1.12)`,filter:`grayscale(1) brightness(${.8-w*.35})`}}><Vid n="march"/></AbsoluteFill>
    <AbsoluteFill style={{clipPath:`polygon(0 ${108-w*(second?100:62)}%,100% ${108-w*(second?100:72)}%,100% 100%,0 100%)`,transform:`scale(${lin(t,[8.8,10.76],[1.0,1.08])})`}}>
      <S a={8.8} b={10.18}><AbsoluteFill style={{top:380}}><Vid n="chalk" filter="contrast(1.08) sepia(.18)"/></AbsoluteFill></S>
    </AbsoluteFill>
    {second&&<S a={10.18} b={10.76}><Shot a={10.18} b={10.76} dir="punch" z={[1.03,1.1]}><Vid n="pupil" filter="contrast(1.1) sepia(.25) brightness(.85)"/></Shot></S>}
    <Shade top={.5} bottom={.55}/>
    <svg width={1080} height={1920} style={{position:'absolute'}}><path d="M250 330 H760 C930 330 930 640 760 640 H330" fill="none" stroke={C.hot} strokeWidth={26} strokeLinecap="round" pathLength={1} strokeDasharray="1 2" strokeDashoffset={1-ar} opacity={second?0:1}/>
      {ar>.9&&!second&&<path d="M400 560 L315 640 L400 720" fill="none" stroke={C.hot} strokeWidth={26} strokeLinecap="round" strokeLinejoin="round"/>}</svg>
    <At y={1080}><Rise s="ODDIY" at={9.55} size={200}/></At><At y={1290}><Rise s="MAKTAB" at={9.86} size={290}/></At>
  </AbsoluteFill>};
const Dream=()=>{const t=useT();const d=ip(t,[11.5,12.3],[0,1],inn);return <AbsoluteFill style={{background:'#000'}}>
  <Shot a={10.76} b={12.34} dir="cut" z={[1.5,1.62]} origin="50% 60%"><Vid n="candle"/></Shot>
  <AbsoluteFill style={{mixBlendMode:'screen',opacity:ip(t,[11.3,12],[0,.6]),transform:'scale(1.3)'}}><Vid n="smoke"/></AbsoluteFill>
  <At y={330} style={{filter:`blur(${d*30}px)`,opacity:1-d,transform:`translateY(${-d*140}px) scale(${1+d*.15})`,textShadow:`0 0 ${70*(1-d)}px rgba(255,160,60,.8)`}}><Rise s="orzu" at={10.9} size={420} font={SERIF} color="#FFD9A0" gap={.05} style={{overflow:'visible'}}/></At></AbsoluteFill>};
/* 7–8 */
const Sport=()=><><S a={12.34} b={12.9}><Shot a={12.34} b={12.9} dir="r" z={[1.1,1.3]} origin="40% 45%"><Vid n="ball" filter="contrast(1.15) saturate(1.1)"/></Shot></S>
  <S a={12.9} b={13.46}><Cam at={12.94} amp={30}><Shot a={12.9} b={13.46} dir="punch" z={[1.05,1.2]}><Vid n="punch" filter="contrast(1.25) brightness(1.15)"/></Shot></Cam></S>
  <Shade top={.1} bottom={.75}/><At y={1090}><Rise s="SPORT" at={12.56} size={400} gap={.03}/></At></>;
const heads=[[.118,.44],[.257,.29],[.353,.22],[.538,.13],[.46,.33],[.65,.26],[.73,.34],[.86,.24]];
const Friends=()=>{const t=useT();const a=13.46,b=16.3;const H=1220,W=H*1784/1630;return <AbsoluteFill style={{background:'#17100c'}}>
  <AbsoluteFill style={{filter:'blur(40px) brightness(.35)',transform:'scale(1.3)'}}><Pic n="friends.jpg"/></AbsoluteFill>
  <Shot a={a} b={b} dir="l" z={[1.0,1.12]} rot={.8}><div style={{position:'absolute',left:540-W/2+lin(t,[a,b],[110,-110]),top:330,width:W,height:H,filter:'contrast(1.08) sepia(.22)',boxShadow:'0 40px 120px #000'}}><Pic n="friends.jpg"/>
    {heads.map(([x,y],i)=>{const p=sp(t,14.66+i*.06,9,230);return <div key={i} style={{position:'absolute',left:x*W-50,top:y*H-190,width:100,textAlign:'center',fontFamily:HEAD,fontSize:130,color:C.hot,transform:`scale(${p}) rotate(${Math.sin(t*5+i*2)*9}deg)`,textShadow:'0 6px 20px rgba(0,0,0,.7)'}}>?</div>})}
  </div></Shot><Shade top={.72} bottom={.8}/>
  <At y={215}><Rise s="NA O‘ZI," at={13.66} size={170}/></At><At y={1330}><Rise s="NA ATROFIDAGILAR" at={14.0} size={132}/></At></AbsoluteFill>};
const Print:React.FC<{n:string;w:number;h:number;x:number;y:number}>=({n,w,h,x,y})=><AbsoluteFill style={{background:'#17100c'}}><AbsoluteFill style={{filter:'blur(40px) brightness(.4)',transform:'scale(1.3)'}}><Pic n={n}/></AbsoluteFill><div style={{position:'absolute',left:x,top:y,width:w,height:h,filter:'contrast(1.15) sepia(.2) brightness(1.1)',boxShadow:'0 40px 120px #000'}}><Pic n={n}/></div></AbsoluteFill>;
/* 9 */
const Fate=()=>{const t=useT();const fl=ip(t,[16.86,17.2],[0,180],io);return <>
  <S a={16.3} b={17.1}><Cam at={16.84} amp={26}><Shot a={16.3} b={17.1} dir="cut" z={[2.1,2.35]} origin="62% 20%"><Vid n="clap" filter="contrast(1.3) brightness(.8)"/></Shot></Cam><AbsoluteFill style={{background:'linear-gradient(180deg,transparent 36%,#0B0908 46%)'}}/></S>
  <S a={17.1} b={18.3}><Shot a={17.1} b={18.3} dir="punch" z={[1,1.08]} origin="50% 30%"><Print n="inst.jpg" w={1290} h={1263} x={-150} y={250}/></Shot></S>
  <Shade top={.3} bottom={.8}/><At y={1080}><Rise s="TAQDIR" at={16.36} size={300} color={C.hot} out={17.9}/></At>
  <At y={1400} style={{perspective:900}}><div style={{transform:`rotateX(${180-fl}deg)`,opacity:t>16.84?1:0}}><Rise s="BOSHQACHA" at={16.8} size={200}/></div></At></>};
/* 10–12 FAME */
const Card:React.FC<{n:string;at:number;x:number;y:number;r:number;w?:number}>=({n,at,x,y,r,w=930})=>{const t=useT();if(t<at)return null;const p=ip(t,[at,at+.38],[0,1]);const q=1-p;
  return <div style={{position:'absolute',left:x,top:y,width:w,height:w*.5625,transform:`perspective(1400px) translateZ(${q*900}px) rotateY(${q*-55+lin(t,[at,at+2],[r*3,-r*2])}deg) rotateZ(${r}deg)`,filter:q>.05?`blur(${q*18}px)`:undefined,boxShadow:'0 0 0 10px #F4EBDA, 0 50px 120px rgba(0,0,0,.85), 0 0 160px rgba(255,150,60,.28)'}}><Pic n={n}/><div style={{position:'absolute',inset:0,background:`linear-gradient(115deg,transparent 40%,rgba(255,255,255,.4) 50%,transparent 60%)`,backgroundSize:'300% 100%',backgroundPosition:`${lin(t,[at+.2,at+.9],[100,0])}% 0`}}/></div>};
const Films=()=><AbsoluteFill><Shot a={18.3} b={20.28} dir="punch" z={[1.0,1.5]} origin="48% 42%"><Vid n="cinema" filter="brightness(1.5) contrast(1.1)"/></Shot><Shot a={18.3} b={20.28} dir="cut" z={[.97,1.06]}><Card n="sarvinoz.jpg" at={18.32} x={50} y={400} r={-4}/><Card n="baxt.jpg" at={18.96} x={100} y={890} r={3.5}/></Shot></AbsoluteFill>;
const Year=()=>{const t=useT();const k=ip(t,[20.3,21.0],[1,5],io);const v=Math.abs(ip(t+.03,[20.3,21.0],[1,5],io)-k)*26;return <AbsoluteFill><Shot a={20.28} b={21.34} dir="punch" z={[1.05,1.2]}><Vid n="projector" filter="contrast(1.3) brightness(.62) sepia(.5)"/></Shot><Cam at={21.0} amp={18}>
  <div style={{position:'absolute',top:640,left:0,right:0,display:'flex',justifyContent:'center',fontFamily:HEAD,fontSize:480,lineHeight:'620px',color:C.ivory,textShadow:'0 20px 80px rgba(0,0,0,.7)'}}><span>200</span><div style={{height:620,overflow:'hidden',color:C.hot,width:232}}><MB y={v} style={{position:'relative'}}><div style={{transform:`translateY(${-(k-1)*620}px)`}}>{[1,2,3,4,5].map(d=><div key={d}>{d}</div>)}</div></MB></div></div></Cam></AbsoluteFill>};
const Award=()=>{const t=useT();const a=21.34,b=23.42;return <Cam at={22.14} amp={14}><Shot a={a} b={b} dir="punch" z={[1,1.05]}><AbsoluteFill><AbsoluteFill style={{filter:'blur(34px) brightness(.32) sepia(.6)',transform:'scale(1.25)'}}><Pic n="suit.jpg"/></AbsoluteFill><AbsoluteFill><AbsoluteFill style={{mixBlendMode:'screen',opacity:.55}}><Vid n="lamp"/></AbsoluteFill><svg width={1080} height={1920} style={{position:'absolute'}}><g transform={`translate(540 690) scale(${sp(t,21.5,12,120)*1.14}) rotate(${lin(t,[a,b],[-4,4])})`} fill={C.gold}>{[-1,1].map(s=>Array.from({length:11},(_,i)=>{const th=(200-i*17)*Math.PI/180;const x=s*-Math.cos(th)*-430,y=-Math.sin(th)*430+60;const g=sp(t,21.5+i*.035,12,200);return <ellipse key={s+'_'+i} cx={0} cy={0} rx={74} ry={25} transform={`translate(${x} ${y}) rotate(${s*(-(200-i*17)+118)}) scale(${g})`}/>}))}</g></svg></AbsoluteFill><div style={{position:'absolute',left:200,top:230,width:680,height:850,border:`12px solid ${C.gold}`,overflow:'hidden',boxShadow:'0 40px 120px #000',transform:`perspective(1400px) rotateY(${lin(t,[a,b],[-13,9])}deg) scale(${sp(t,a+.02,13,130)})`}}><Pic n="suit.jpg" style={{objectPosition:'52% 50%',transform:`scale(${lin(t,[a,b],[1.02,1.14])})`}}/></div></AbsoluteFill></Shot>
  {Array.from({length:46},(_,i)=>{const x=random('cx'+i)*1080,sp0=500+random('cs'+i)*900,y=-120+(t-22.14)*sp0+random('cy'+i)*-300;return t>22.14?<div key={i} style={{position:'absolute',left:x+Math.sin(t*4+i)*30,top:y,width:16,height:26,background:i%3?C.gold:C.ivory,transform:`rotateX(${t*600+i*50}deg) rotateZ(${i*37+t*200}deg)`}}/>:null})}
  <Shade top={.1} bottom={.92}/><At y={1090}><Rise s="yilning" at={21.44} size={120} font={SERIF} color={C.gold}/></At><At y={1215}><Rise s="ENG YAXSHI" at={21.72} size={190}/></At><At y={1420}><Rise s="AKTYORI" at={22.14} size={250} color={C.gold}/></At></Cam>};
/* 13–14 REGRET */
const Regret=()=>{const t=useT();const a=23.42,b=25.52;return <AbsoluteFill style={{background:'#05080b'}}><Para n="young" a={a} b={b} pos="55% 30%" bg={[1.25,1.2]} fg={[1.12,1.3]} filter="grayscale(.75) brightness(.72) contrast(1.15)" origin="52% 36%"/>
  <AbsoluteFill style={{background:'linear-gradient(180deg,rgba(24,52,74,.45),rgba(5,10,16,.35) 45%,rgba(3,6,9,.96) 88%)'}}/><AbsoluteFill style={{mixBlendMode:'screen',opacity:.22}}><Vid n="smoke"/></AbsoluteFill>
  <At y={1140} style={{textShadow:'0 0 60px rgba(157,182,201,.5)'}}><Rise s="armon" at={24.4} size={390} font={SERIF} gap={.06} style={{overflow:'visible'}}/></At>
  <AbsoluteFill style={{background:'#000',opacity:1-ip(t,[a,a+.35],[0,1])}}/></AbsoluteFill>};
const W=({s,at,size=118,c=C.ivory}:{s:string;at:number;size?:number;c?:string})=>{const t=useT();const p=ip(t,[at,at+.45],[0,1]);return <span style={{fontFamily:SERIF,fontSize:size,color:c,opacity:p,filter:p<.98?`blur(${(1-p)*14}px)`:undefined,display:'inline-block',transform:`translateY(${(1-p)*26}px)`,margin:'0 .12em'}}>{s}</span>};
const Father=()=>{const t=useT();const a=25.52,b=28.2;return <AbsoluteFill style={{background:'#000'}}><Shot a={a} b={b} dir="cut" z={[1.08,1.2]} origin="50% 70%"><Vid n="seats" filter="brightness(1.35) contrast(1.1) saturate(.8)"/></Shot>
  <AbsoluteFill style={{background:`radial-gradient(36% 24% at 50% 70%,rgba(255,214,150,${.22*ip(t,[25.7,26.6],[0,1])}),transparent 70%),radial-gradient(60% 42% at 50% 70%,transparent 30%,rgba(0,0,0,.82) 100%)`}}/>
  <At y={330} style={{textAlign:'center',lineHeight:1.16}}><div><W s="“Otamga" at={26.02} size={190} c={C.gold}/></div><div><W s="rollarimni" at={26.36} size={150}/><W s="ko‘rish" at={26.78} size={150}/></div><div><W s="nasib" at={27.0} size={150}/><W s="etmadi”" at={27.28} size={150}/></div></At>
  <AbsoluteFill style={{background:'#000',opacity:ip(t,[28.05,28.2],[0,1],inn)}}/></AbsoluteFill>};
/* 15–17 WEIGHT */
const Dial:React.FC<{v:number;r?:number}>=({v,r=440})=>{const A=(x:number)=>(-210+x/140*240)*Math.PI/180;return <svg width={1080} height={1080} style={{overflow:'visible'}}><g transform="translate(540 560)">
  <circle r={r+48} fill="#12100e" stroke="#3a322b" strokeWidth={10}/><circle r={r+20} fill="none" stroke="rgba(244,235,218,.1)" strokeWidth={2}/>
  <path d={`M${Math.cos(A(0))*(r-8)} ${Math.sin(A(0))*(r-8)} A${r-8} ${r-8} 0 ${v/140*240>180?1:0} 1 ${Math.cos(A(v))*(r-8)} ${Math.sin(A(v))*(r-8)}`} fill="none" stroke={C.hot} strokeWidth={26}/>
  {Array.from({length:71},(_,i)=>{const x=i*2,m=i%10===0,h=i%5===0;return <line key={i} x1={Math.cos(A(x))*(r-34)} y1={Math.sin(A(x))*(r-34)} x2={Math.cos(A(x))*(r-(m?94:h?72:56))} y2={Math.sin(A(x))*(r-(m?94:h?72:56))} stroke={x<=v?C.ivory:'#6b6057'} strokeWidth={m?8:4}/>})}
  {[0,20,40,60,80,100,120,140].map(x=><text key={x} x={Math.cos(A(x))*(r-140)} y={Math.sin(A(x))*(r-140)+18} textAnchor="middle" fontFamily={HEAD} fontSize={50} fill={x<=v?C.ivory:'#6b6057'}>{x}</text>)}
  <g transform={`rotate(${A(v)*180/Math.PI})`}><path d={`M-60 -13 L${r-50} -4 L${r-50} 4 L-60 13Z`} fill={C.hot}/></g><circle r={36} fill={C.ivory}/><circle r={14} fill={C.ink}/></g></svg>};
const Weight=()=>{const t=useT();const a=28.2,b=30.9;const v=ip(t,[28.75,29.72],[0,120],io)+(t>29.72?Math.sin((t-29.72)*38)*7*Math.exp(-(t-29.72)*7):0);return <AbsoluteFill><Shot a={a} b={b} dir="cut" z={[1.05,1.15]}><Vid n="lift" rate={.5} filter="brightness(.42) contrast(1.2) grayscale(.5)"/></Shot><Cam at={29.72} amp={26}>
  <div style={{position:'absolute',top:250,left:0,transform:`scale(${lin(t,[a,b],[.93,1.03])}) translateY(${(1-sp(t,a,15,120))*1200}px)`,filter:'drop-shadow(0 40px 90px rgba(0,0,0,.8))'}}><Dial v={v}/></div>
  <At y={1130}><div style={{display:'flex',justifyContent:'center',alignItems:'baseline',fontFamily:HEAD,color:C.ivory,transform:`scale(${1+.14*Math.max(0,1-Math.abs(t-29.76)*7)})`}}><span style={{fontSize:400,lineHeight:1.1,minWidth:560,textAlign:'right'}}>{Math.round(Math.min(v,120))}</span><span style={{fontSize:150,color:C.hot,marginLeft:26}}>KG</span></div></At></Cam></AbsoluteFill>};
const Why=()=>{const t=useT();const p=ip(t,[31.6,31.95],[0,1],io);return <><S a={30.9} b={32.36}><AbsoluteFill style={{background:C.ink}}>
    <Shot a={30.9} b={32.36} dir="punch" z={[1.02,1.1]}><AbsoluteFill style={{height:1920-p*960}}><Para n="car" a={30.9} b={32.36} pos="38% 50%" bg={[1.15,1.08]} fg={[1.02,1.12]} filter="contrast(1.15) sepia(.2)"/></AbsoluteFill></Shot>
    <div style={{position:'absolute',left:0,width:1080,height:960,top:1920-p*960,overflow:'hidden',borderTop:`10px solid ${C.ivory}`}}><div style={{position:'absolute',top:-480,width:1080,height:1920}}><Vid n="ecg" filter="contrast(1.3) saturate(1.2)"/></div><div style={{position:'absolute',inset:0,background:'linear-gradient(0deg,rgba(0,0,0,.6),transparent 60%)'}}/></div>
    <At y={ip(t,[31.6,31.95],[1230,660],io)}><Rise s="ROL" at={30.98} size={250} style={{textShadow:'0 10px 50px #000'}}/></At><At y={1290}><Rise s="SOG‘LIQ" at={31.72} size={250} color={C.hot} style={{textShadow:'0 10px 50px #000'}}/></At></AbsoluteFill></S></>};
const mont:[number,number,string,In,string][]=[[32.36,33.0,'squat','punch','contrast(1.25) brightness(1.25)'],[33.0,33.55,'boxer','l','contrast(1.2) brightness(1.4)'],[33.55,34.02,'run','d','contrast(1.15)']];
const Lose=()=>{const t=useT();const n=Math.round(ip(t,[34.02,34.6],[0,25],io));const v=120-ip(t,[34.02,34.6],[0,25],io);return <>{mont.map(([a,b,s,d,f])=><S key={s} a={a} b={b}><Shot a={a} b={b} dir={d} z={[1.03,1.18]}><Vid n={s} filter={f}/></Shot></S>)}
  <S a={34.02} b={35.68}><Cam at={34.62} amp={30}><Shot a={34.02} b={35.68} dir="punch" z={[1.02,1.12]}><Vid n="lift" filter="brightness(.6) contrast(1.25)"/></Shot><div style={{position:'absolute',top:150,left:0,transform:'scale(.8)',transformOrigin:'50% 50%'}}><Dial v={v}/></div>
    <At y={1010}><div style={{fontFamily:HEAD,fontSize:540,lineHeight:1.06,textAlign:'center',color:C.hot,transform:`scale(${1+.2*Math.max(0,1-Math.abs(t-34.64)*6)})`}}>−{n}</div></At><At y={1530}><Rise s="KILOGRAMM" at={34.3} size={130}/></At></Cam></S></>};
/* 18–19 PEAK → LEAVES */
const wall=['jasur','borilar','nafs','oyin','arslon','baron'];
const Peak=()=>{const t=useT();const a=35.68,b=37.66;const p=ip(t,[35.9,37.0],[0,1],io);const snap=ip(t,[37.5,37.66],[0,1],inn);const cy=lin(p,[0,1],[0,1180]);
  return <AbsoluteFill style={{background:C.ink}}><Shot a={a} b={b} dir="d" z={[1.05,1.2]}><Vid n="fans" filter="brightness(.8) contrast(1.2)"/></Shot><AbsoluteFill style={{background:'rgba(10,6,4,.35)'}}/>
  <AbsoluteFill style={{transform:`translateY(${cy-300+snap*1500}px) rotate(${snap*8}deg)`,filter:snap>.05?`blur(${snap*20}px)`:undefined}}>
    {wall.map((n,i)=>{const q=sp(t,35.72+i*.17,14,150);const x=i%2?430:50,y=1290-i*285;return <div key={n} style={{position:'absolute',left:x,top:y,width:600,height:337,transform:`scale(${q}) rotate(${i%2?3:-3}deg)`,boxShadow:'0 0 0 7px #F4EBDA,0 30px 80px rgba(0,0,0,.8)'}}><Pic n={`${n}.jpg`}/></div>})}
    <svg width={1080} height={1920} style={{position:'absolute',overflow:'visible'}}><path d="M40 1700 C260 1640 300 1420 430 1240 S640 900 700 640 S880 80 940 -200" fill="none" stroke={C.hot} strokeWidth={26} strokeLinecap="round" pathLength={1} strokeDasharray="1 2" strokeDashoffset={1-p}/>
      {p>.97&&<g transform={`translate(940 -200) scale(${sp(t,37.0,9,220)})`}><circle r={52} fill={C.hot}/><circle r={22} fill="#fff"/></g>}</svg>
  </AbsoluteFill><Shade top={.2} bottom={.8}/><At y={1330} style={{opacity:1-snap}}><Rise s="CHO‘QQIDA" at={36.62} size={230}/></At></AbsoluteFill>};
const Leave=()=><><S a={37.66} b={38.3}><Shot a={37.66} b={38.3} dir="cut" z={[1.0,1.07]}><Vid n="takeoff" rate={1.6} filter="contrast(1.2) saturate(.75) brightness(.9)"/></Shot></S><S a={38.3} b={39.56}><Shot a={38.3} b={39.56} dir="punch" z={[1,1.03]}><Globe a={38.3} b={39.56}/></Shot></S></>;
const LeaveTxt=()=><><Shade top={0} bottom={.6}/><At y={1340}><Rise s="XORIJGA" at={38.3} size={270}/></At></>;
/* 20–22 RETURN */
const Return=()=>{const t=useT();const f=ip(t,[39.6,40.1],[0,1],io);return <><S a={39.56} b={40.46}><Shot a={39.56} b={40.46} dir="punch" z={[1,1.04]}><Globe a={39.56} b={40.5} dir={-1}/></Shot><Shade top={.1} bottom={.8}/><At y={1330}><div style={{display:'flex',justifyContent:'center',gap:30,fontFamily:HEAD,color:C.ivory,alignItems:'baseline'}}><span style={{fontSize:300,lineHeight:1.1}}>{f<.35?'1':f<.7?'2':'3–4'}</span><span style={{fontSize:170,color:C.hot}}>YIL</span></div></At></S>
  <S a={40.46} b={41.12}><Shot a={40.46} b={41.12} dir="d" z={[1.05,1.2]} origin="50% 40%"><Vid n="landing" rate={2.2} filter="brightness(1.35) contrast(1.15)"/></Shot><At y={1180}><Slam s="QAYTDI" at={40.52} size={330}/></At></S></>};
const hist:[number,number,string,string,In][]=[[41.5,41.78,'kazbek','47% 50%','punch'],[42.05,42.5,'lion','50% 40%','punch']];
const History=()=>{const t=useT();return <><S a={41.12} b={41.5}><Shot a={41.12} b={41.5} dir="punch" z={[1.1,1.25]}><Vid n="horse" filter="contrast(1.1) sepia(.4) brightness(1.7)"/></Shot></S>
  {hist.map(([a,b,n,p,d])=><S key={n} a={a} b={b}><Shot a={a} b={b} dir={d} z={[1,1.06]}><Para n={n} a={a} b={b} pos={p} bg={[1.2,1.14]} fg={[1.02,1.12]} filter="contrast(1.12) sepia(.25)" bgFilter="brightness(.75)"/></Shot></S>)}
  <S a={41.78} b={42.05}><AbsoluteFill style={{background:C.ink}}>{[0,1,2].map(i=>{const p=ip(t,[41.78+i*.04,41.98+i*.04],[1,0]);return <div key={i} style={{position:'absolute',top:0,left:i*360,width:360,height:1920,overflow:'hidden',transform:`translateY(${(i%2?1:-1)*p*1920}px)`,borderRight:'4px solid #0b0908'}}><Pic n="islom.jpg" style={{objectPosition:`${i*50}% 50%`,width:1080*3.16,maxWidth:'none',marginLeft:-(i*1138)-360,filter:'contrast(1.1)'}}/></div>})}</AbsoluteFill></S>
  <Shade top={.1} bottom={.85}/><At y={1140}><Rise s="tarixiy" at={41.16} size={210} font={SERIF} color={C.gold}/></At><At y={1330}><Rise s="FILMLAR" at={41.5} size={300}/></At></>};
const Sing=()=>{const t=useT();return <><S a={42.5} b={42.98}><Shot a={42.5} b={42.98} dir="r" z={[1.05,1.18]}><Vid n="mic" filter="contrast(1.2)"/></Shot></S>
  <S a={42.98} b={44.2}><Shot a={42.98} b={44.2} dir="punch" z={[1,1.04]}><Para n="singer" a={42.98} b={44.2} pos="8% 50%" bg={[1.15,1.28]} fg={[1.0,1.1]} origin="50% 80%" filter="contrast(1.08)" bgFilter="brightness(.8)" mid={<div style={{position:'absolute',left:0,right:0,top:420,height:700,display:'flex',alignItems:'center',justifyContent:'space-between',padding:'0 10px'}}>{Array.from({length:27},(_,i)=>{const h=60+Math.abs(Math.sin(t*11+i*.9)*Math.cos(t*6.3+i*1.7))*560;return <div key={i} style={{width:22,height:h*sp(t,43+i*.012,12,160),borderRadius:11,background:C.hot}}/>})}</div>}/></Shot></S>
  <Shade top={.05} bottom={.85}/><At y={1270}><Rise s="QO‘SHIQ" at={42.66} size={320}/></At></>};
/* 23–24 QUESTION */
const Why2=()=>{const t=useT();const a=44.2,b=45.98;const p=ip(t,[44.84,45.1],[0,1]);return <Cam at={44.92} amp={24}><Shot a={a} b={b} dir="punch" z={[1,1.02]}><Para n="corridor" a={a} b={b} pos="50% 50%" bg={[1.0,1.42]} fg={[1.2,1.32]} origin="50% 62%" filter="contrast(1.15) saturate(.7)" bgFilter="brightness(.5)" mid={<At y={190}><div style={{fontFamily:HEAD,fontSize:420,lineHeight:1.05,textAlign:'center',color:C.hot,opacity:p,transform:`scale(${2.4-1.4*p})`,filter:p<.96?`blur(${(1-p)*20}px)`:undefined}}>NEGA?</div></At>}/></Shot><Shade top={.05} bottom={.75}/><At y={1420}><Rise s="u nega ketgan edi?" at={44.84} size={128} font={SERIF}/></At></Cam>};
const ask='Menimcha, u…';
const Comment=()=>{const t=useT();const a=45.98;const n=Math.floor(lin(t,[46.75,47.4],[0,ask.length]));const y=(1-sp(t,46.05,15,150))*900;return <AbsoluteFill style={{background:C.ink}}>
  <AbsoluteFill style={{filter:'blur(26px) brightness(.42) saturate(.8)',transform:`scale(${lin(t,[a,47.8],[1.15,1.3])})`}}><Pic n="corridor.jpg"/></AbsoluteFill>
  <svg width={1080} height={1920} style={{position:'absolute'}}><g transform={`translate(540 640) scale(${sp(t,46.0,10,170)*(1+.03*Math.sin(t*9))}) rotate(${Math.sin(t*4)*2})`}><path d="M-300 -230 H300 Q360 -230 360 -170 V130 Q360 190 300 190 H-80 L-220 320 V190 H-300 Q-360 190 -360 130 V-170 Q-360 -230 -300 -230Z" fill={C.hot}/>{[-1,0,1].map(i=><circle key={i} cx={i*150} cy={-20-Math.max(0,Math.sin(t*10-i))*40} r={46} fill={C.ivory}/>)}</g></svg>
  <div style={{position:'absolute',left:60,right:60,top:1090,transform:`translateY(${y}px)`}}><div style={{fontFamily:HEAD,fontSize:170,color:C.ivory,textAlign:'center',lineHeight:1.15,marginBottom:36}}>IZOHLARDA YOZING</div>
    <div style={{display:'flex',alignItems:'center',background:C.ivory,borderRadius:70,padding:'26px 30px 26px 48px',boxShadow:'0 30px 90px rgba(0,0,0,.6)'}}><span style={{fontFamily:SERIF,fontSize:78,color:C.ink,flex:1,whiteSpace:'pre'}}>{ask.slice(0,n)}<span style={{opacity:Math.floor(t*3)%2?1:0,color:C.hot}}>|</span></span><div style={{width:92,height:92,borderRadius:46,background:C.hot,display:'flex',alignItems:'center',justifyContent:'center',transform:`scale(${1-.18*Math.max(0,1-Math.abs(t-47.5)*9)})`}}><svg width={50} height={50} viewBox="0 0 24 24"><path d="M12 21V4M5 11l7-7 7 7" stroke="#fff" strokeWidth={3.4} fill="none" strokeLinecap="round" strokeLinejoin="round"/></svg></div></div></div></AbsoluteFill>};
export const TL:[number,number,React.FC,string][]=[[.4,2.76,Hook,'hook'],[2.76,5.02,MapS,'map'],[5.02,6.78,Title,'title'],[6.78,8.8,Army,'army'],[8.8,10.76,School,'school'],[10.76,12.34,Dream,'dream'],[12.34,13.46,Sport,'sport'],[13.46,16.3,Friends,'friends'],[16.3,18.3,Fate,'fate'],[18.3,20.28,Films,'films'],[20.28,21.34,Year,'year'],[21.34,23.42,Award,'award'],[23.42,25.52,Regret,'regret'],[25.52,28.2,Father,'father'],[28.2,30.9,Weight,'weight'],[30.9,32.36,Why,'why'],[32.36,35.68,Lose,'lose'],[35.68,37.66,Peak,'peak'],[39.56,41.12,Return,'return'],[41.12,42.5,History,'history'],[42.5,44.2,Sing,'sing'],[44.2,45.98,Why2,'nega'],[45.98,47.8,Comment,'comment']];
export const Main:React.FC=()=><AbsoluteFill style={{background:C.ink,overflow:'hidden'}}>
  {([['lion.jpg','38% 30%',1.5,'45% 35%'],['desert.jpg','50% 0%',2.3,'50% 14%'],['kazbek.jpg','47% 40%',1.25,'45% 40%'],['suit.jpg','54% 50%',1.35,'48% 40%']] as const).map(([n,p,z,o],i)=><S key={n} a={i*.1} b={(i+1)*.1}><Face n={n} pos={p} z={z} o={o}/></S>)}
  {TL.map(([a,b,X,k])=><S key={k} a={a} b={b}><X/></S>)}
  <Leave/><S a={38.3} b={39.56}><LeaveTxt/></S>
  {[5.02,16.3,21.34,42.98].map(x=><Leak key={x} at={x}/>)}{[34.02].map(x=><Leak key={x} at={x} c="255,70,20"/>)}{[.4,7.76,12.9,16.84,18.96,29.72,40.46,44.88].map(x=><Flash key={x} at={x} o={x===.4?.9:.45}/>)}
  <Finish/><Audio src={staticFile('a/mix.wav')}/>
</AbsoluteFill>;
