import React from 'react';
import {AbsoluteFill,Easing,Img,OffthreadVideo,interpolate,staticFile} from 'remotion';
import {C,Clip,Col,Credit,Enter,S,Shade,Shake,Tag,W,inExpo,inOut,mix,p,sp,useT} from './lib';
import {ArchCredit} from './scenesA';
import {PORTRAIT} from './portrait';

/* 6. 2002–2008 */
export const Timeline=()=>{const t=useT(),k=p(t,26.55,1.75,inOut),y=mix(2002,2008,k),X=(q:number)=>540+(q-2002)*460-(y-2002)*460;
  const cards:[string,number,number][]=[['mic',2002.05,1],['mixer',2003.2,0],['crowd_drone',2004.3,1],['stylus',2005.5,0],['crowd_blue',2006.7,1],['gala_blue',2008.05,0]];
  return <AbsoluteFill style={{background:'#120b10'}}><AbsoluteFill style={{background:'radial-gradient(70% 45% at 50% 55%,#4a1523,transparent)'}}/>
    {cards.map(([n,q,d],i)=><div key={i} style={{position:'absolute',left:X(q)-230,top:d?1010:530,width:460,height:d?500:430,borderRadius:14,overflow:'hidden',border:`10px solid ${C.ivory}`,transform:`rotate(${d?3:-3}deg)`,boxShadow:'0 30px 70px rgba(0,0,0,.6)'}}><Clip n={n} a={25.55} b={29}/></div>)}
    <div style={{position:'absolute',top:975,left:0,width:1080,height:12,background:'rgba(255,255,255,.2)'}}/><div style={{position:'absolute',top:975,left:X(2002),width:Math.max(0,540-X(2002)),height:12,background:C.gold}}/>
    {Array.from({length:7},(_,i)=>2002+i).map(q=><div key={q} style={{position:'absolute',left:X(q)-20,top:961,width:40,height:40,borderRadius:20,background:y>=q-.02?C.gold:'#5a4a50',boxShadow:y>=q-.02?`0 0 30px ${C.gold}`:undefined}}/>)}
    <div style={{position:'absolute',top:961-14,left:540-34,width:68,height:68,borderRadius:34,border:'8px solid #fff',boxSizing:'border-box'}}/>
    <Col y={215}><W at={25.6} size={300}>{Math.floor(y+.02)}</W></Col><Col y={1560}>{t>28.3?<Tag at={28.3} size={72}>2002 — 2008</Tag>:null}</Col></AbsoluteFill>;};
export const Navo=()=><Shake at={[29.42,32.62]} amp={16}><Clip n="crowd_red" a={29} b={31.72} z={[1.05,1.25]}/><Shade o={.85}/><Enter at={31.72} type="zoom"><Solo/></Enter>
  <NavoT/></Shake>;
const NavoT=()=>{const t=useT();return t<31.72?<Col y={1090}><W at={29.42} size={186} c={C.gold}>OʻZBEKNAVO</W><W at={30.32} size={104} from="up">ESTRADA BIRLASHMASI</W></Col>:null;};
const Solo=()=>{const t=useT();return t<31.72?null:<AbsoluteFill style={{background:'#0a0508'}}><AbsoluteFill style={{background:'conic-gradient(from 160deg at 50% -8%,transparent 0deg,rgba(255,225,170,.5) 20deg,transparent 40deg)'}}/>
  <div style={{position:'absolute',top:400,width:1080,height:868,transform:`scale(${mix(1.2,1.34,p(t,31.72,2.1,Easing.linear))})`,maskImage:'radial-gradient(60% 50% at 52% 50%,#000 55%,transparent 100%)',WebkitMaskImage:'radial-gradient(60% 50% at 52% 50%,#000 55%,transparent 100%)'}}><Clip n="arch_hand" a={31.72} b={33.85} skip={.42} z={[1,1]} f="contrast(1.25) saturate(1.2)"/></div>
  <Shade o={.95}/><Col y={1250}><W at={31.76} size={190}>YAKKAXON</W><W at={32.6} size={190} c={C.gold}>XONANDA</W></Col><ArchCredit/></AbsoluteFill>;};

/* 7. Silliq kechmadi */
export const Rough=()=>{const t=useT(),brk=35.25,g=t>brk&&t<brk+.5?1:0,k=p(t,33.95,2.1,Easing.linear);
  const pts=Array.from({length:100},(_,i)=>{const x=i*11,q=i/100,n=q>.58?Math.sin(i*12.9898)*43758.5%1:0;return `${x},${330-q*230+Math.sin(q*9)*22+(q>.58?n*150+(q-.58)*640:0)}`;});
  const n=Math.floor(k*100);
  return <Shake at={[brk,35.68]} amp={34}><Clip n="vinyl" a={33.85} b={36.28} z={[1.1,1.35]} f={g?'contrast(1.5) hue-rotate(300deg) saturate(3) brightness(.7)':'contrast(1.2) brightness(.62) sepia(.35)'}/><AbsoluteFill style={{background:t>brk?'rgba(150,0,20,.38)':'rgba(10,6,10,.25)'}}/>
    <svg viewBox="0 0 1080 640" style={{position:'absolute',top:520,width:1080}}><polyline points={pts.slice(0,Math.max(2,Math.min(n,58))).join(' ')} fill="none" stroke={C.gold} strokeWidth={12} strokeLinecap="round"/>{n>58?<polyline points={pts.slice(57,n).join(' ')} fill="none" stroke={C.red} strokeWidth={14} strokeLinejoin="bevel" style={{filter:'drop-shadow(0 0 16px #ff2040)'}}/>:null}</svg>
    <Col y={1190}><W at={33.92} out={35.05} size={210}>LEKIN…</W></Col>
    {t>brk?<Col y={1130}>{[0,1].map(i=><div key={i} style={{position:i?'absolute':'relative',clipPath:i?'polygon(0 56%,30% 48%,55% 60%,100% 45%,100% 110%,0 110%)':'polygon(0 -10%,100% -10%,100% 45%,55% 60%,30% 48%,0 56%)',transform:`translate(${(i?1:-1)*16*p(t,35.7,.12)}px,${i?10*p(t,35.7,.12):0}px) rotate(${i?1.5*p(t,35.7,.12):0}deg)`}}><W at={brk} size={215}>SILLIQ</W><W at={35.64} size={215} c="#ff4a5e">KECHMADI</W></div>)}</Col>:null}
    {g?<AbsoluteFill style={{background:`repeating-linear-gradient(transparent 0 ${20+(t*900)%40}px,rgba(255,40,70,.35) ${22+(t*900)%40}px ${30+(t*900)%40}px)`,mixBlendMode:'screen'}}/>:null}</Shake>;};

/* 8. Litsenziya */
export const License=()=>{const t=useT(),e=sp(t,37.9,14,110),y=p(t,41.72,.5,inExpo);
  return <Shake at={[41.02]} amp={38}><Clip n="sign" a={36.28} b={37.95} z={[1.05,1.22]} f="contrast(1.15) saturate(.8) brightness(.8)"/>
    <Shade/>{t<37.95?<Col y={1130}><div style={{fontFamily:'Anton',fontSize:300,lineHeight:.7,color:C.gold,height:150}}>“</div><W at={36.34} size={134} from="up">UNING AYTISHICHA</W></Col>:
    <Enter at={37.95} type="whipU"><AbsoluteFill style={{background:'radial-gradient(70% 50% at 50% 42%,#3b2a24,#0d090a)'}}/>
      <Col y={225}><W at={38.32} size={165} c={C.gold}>OʻZBEKNAVO</W></Col>
      <div style={{position:'absolute',left:110,top:500,width:860,height:640,background:'linear-gradient(135deg,#fff8e8,#ead9b8)',borderRadius:18,boxShadow:'0 70px 130px rgba(0,0,0,.7)',transform:`perspective(1500px) translate(${y*1300}px,${(1-e)*900-y*500}px) rotateX(${mix(50,8,e)}deg) rotateY(${mix(-24,10,p(t,37.95,3.8,Easing.linear))}deg) rotateZ(${mix(-10,-2,e)+y*35}deg)`}}>
        <div style={{position:'absolute',inset:22,border:`5px double #a07b36`,borderRadius:10}}/><div style={{position:'absolute',top:66,width:'100%',textAlign:'center',fontFamily:'Anton',fontSize:112,color:'#3b2510'}}>LITSENZIYA</div>
        <div style={{position:'absolute',left:80,top:270,width:190,height:220,background:'#c9b68d',display:'grid',placeItems:'center'}}><svg width={150} viewBox="0 0 24 24"><path fill="#6b4c20" d="M12 14a3 3 0 0 0 3-3V5a3 3 0 0 0-6 0v6a3 3 0 0 0 3 3zm5-3a5 5 0 0 1-10 0H5a7 7 0 0 0 6 6.9V21h2v-3.100a7 7 0 0 0 6-6.900z"/></svg></div>
        {[0,1,2,3].map(i=><div key={i} style={{position:'absolute',left:320,top:284+i*54,height:20,width:[440,380,420,250][i]*p(t,38.4+i*.1,.5),background:'#b39d72'}}/>)}
        <div style={{position:'absolute',left:80,bottom:58,fontFamily:'Manrope',fontWeight:800,fontSize:34,color:'#6b4c20'}}>Qoʻshiq aytish huquqi</div>
        <div style={{position:'absolute',right:70,bottom:44,width:104,height:104,borderRadius:52,border:'7px dashed #a07b36'}}/>
        {t>41?<div style={{position:'absolute',left:60,top:225,width:740,textAlign:'center',border:`14px solid ${C.red}`,color:C.red,fontFamily:'Anton',fontSize:124,lineHeight:1.35,transform:`rotate(-13deg) scale(${mix(2.4,1,p(t,40.94,.12,inExpo))})`,background:'rgba(255,240,220,.55)',borderRadius:14}}>OLIB QOʻYILGAN</div>:null}</div>
      <Col y={1225}>{t<40.4?<W at={39.55} size={130}>LITSENZIYASINI</W>:<W at={40.42} size={130} c="#ff5468">SUNʼIY RAVISHDA</W>}</Col>
      <div style={{position:'absolute',left:64,top:150,fontFamily:'Manrope',fontWeight:500,fontSize:25,color:'rgba(255,255,255,.62)'}}>Ramziy tasvir</div></Enter>}</Shake>;};

/* 9–10. Taqdir -> birinchi o'rinbosar */
export const Fate=()=>{const t=useT(),z=p(t,44.55,.85,inExpo);return <Shake at={[43.6]} amp={14}><AbsoluteFill style={{transform:`scale(${1+z*3.2})`,transformOrigin:'50% 42%'}}><Clip n="maq_door" a={42.35} b={45.32} z={[1.02,1.25]} f="contrast(1.2) brightness(1.05)"/></AbsoluteFill><Shade o={.9*(1-z)}/>
  <Col y={1130}><W at={42.42} out={44.9} size={250} c={C.gold}>TAQDIR</W></Col><Col y={1420}><W at={43.58} out={44.9} size={120} from="up">KUTILMAGAN JOYGA</W></Col><AbsoluteFill style={{background:'#fff6e2',opacity:p(t,44.95,.35,inExpo)}}/></Shake>;};
const Face:React.FC<{a:number;b:number;clip?:string}>=({a,b,clip='arch_c'})=>PORTRAIT?<Img src={staticFile(PORTRAIT)} style={{width:'100%',height:'100%',objectFit:'cover',objectPosition:'50% 15%'}}/>:<Clip n={clip} a={a} b={b} f="contrast(1.2) grayscale(1)"/>;
export const Deputy=()=>{const t=useT(),k=p(t,46.35,.5);return <Shake at={[47.12]} amp={20}><Clip n="city_arch" a={45.3} b={48.72} z={[1.25,1.05]} f="brightness(.55) contrast(1.15) saturate(1.2)"/><AbsoluteFill style={{background:'rgba(10,14,28,.35)'}}/>
  <div style={{position:'absolute',left:150,right:150,top:350,height:190,display:'grid',placeItems:'center',background:'rgba(243,234,219,.96)',transform:`scale(${sp(t,45.8,12)})`,fontFamily:'Anton',fontSize:92,color:C.ink,boxShadow:'0 30px 60px rgba(0,0,0,.5)'}}>MADANIYAT VAZIRI</div>
  <svg width={1080} height={1920} style={{position:'absolute'}}><path d="M540 540V700" stroke={C.gold} strokeWidth={10} pathLength={1} strokeDasharray={1} strokeDashoffset={1-k}/></svg>
  <div style={{position:'absolute',left:230,top:700,width:620,height:620,border:`14px solid ${C.gold}`,overflow:'hidden',transform:`scale(${sp(t,46.5,11)})`,boxShadow:`0 0 ${90*sp(t,47.1,11)}px rgba(243,182,63,.75)`}}><Face a={45.3} b={48.72}/></div>
  <Col y={1285}><W at={47.08} size={150} c={C.gold} style={{background:C.ink,padding:'0 .25em'}}>BIRINCHI</W><W at={47.6} size={150} style={{background:C.red,padding:'0 .25em'}}>OʻRINBOSARI</W></Col></Shake>;};

/* 11. Savol: maosh vs eng qimmat xonanda */
export const Salary=()=>{const t=useT(),b=p(t,50.95,.5),q=sp(t,53.55,9),out=p(t,54.2,.35,inOut);
  const Bar=({k,c}:{k:number;c:string})=><div style={{width:820,height:44,background:'rgba(255,255,255,.2)',marginTop:26}}><div style={{height:'100%',width:`${k*100}%`,background:c}}/></div>;
  return <Shake at={[53.55]} amp={26}><AbsoluteFill style={{background:C.ink}}>
    <div style={{position:'absolute',top:0,width:1080,height:1920-960*b,overflow:'hidden'}}><Clip n="money" a={48.7} b={55.2} f="contrast(1.2) brightness(.62) sepia(.2)"/><Col y={mix(850,480,b)}><W at={49.92} size={138}>VAZIRLIK MAOSHI</W>{t>50.2?<Bar k={p(t,50.25,.9)*.3} c={C.ivory}/>:null}</Col></div>
    <div style={{position:'absolute',top:960,width:1080,height:960,overflow:'hidden',transform:`translateX(${(1-b)*100}%)`}}><Clip n="crowd_top" a={51} b={55.2} f="contrast(1.15) brightness(.85)"/><Col y={210}><W at={52.08} size={150} c={C.gold}>ENG QIMMAT</W><W at={53.02} size={150}>XONANDA</W>{t>52.2?<Bar k={p(t,52.3,1.1)*.94} c={C.gold}/>:null}</Col></div>
    <div style={{position:'absolute',top:954,width:1080,height:12,background:C.gold,transform:`scaleX(${b})`}}/>
    {t>53.5?<><AbsoluteFill style={{background:C.red,clipPath:`circle(${out*120}% at 50% 50%)`}}/><div style={{position:'absolute',left:540,top:960,width:330,height:330,borderRadius:165,background:C.red,display:'grid',placeItems:'center',transform:`translate(-50%,-50%) scale(${q*(1+out*1.9)})`,fontFamily:'Anton',fontSize:260,color:'#fff',boxShadow:out>.4?undefined:'0 20px 60px rgba(0,0,0,.6)'}}>?</div></>:null}</AbsoluteFill></Shake>;};

/* 12. Javob */
export const Art=()=>{const t=useT(),g=p(t,58.62,.5),f=`contrast(1.12) grayscale(${1-g}) saturate(${1+g*.3}) brightness(${mix(.82,1.02,g)})`;
  return <Shake at={[58.62,59.34]} amp={18}><Clip n="gala_dance" a={55.2} b={56.6} f={f} z={[1.3,1.1]}/><Enter at={56.6} type="whipR"><Clip n="maq_trio" a={56.6} b={57.7} f={f}/></Enter><Enter at={57.7} type="whipL"><Clip n="gala_spin" a={57.7} b={58.62} f={f} z={[1.2,1.4]}/></Enter><Enter at={58.62} type="flash"><Clip n="gala_blue" a={58.62} b={59.7} z={[1.25,1.08]} f={f}/></Enter><Enter at={59.7} type="zoom" d={.3}><Clip n="gala_pink" a={59.7} b={60.92} f={f}/></Enter>
    <Shade o={.92}/><Col y={1040}><W at={57.1} size={100} from="up">BUTUN</W><W at={57.68} size={158}>OʻZBEK SANʼATI</W>{t>58.5?<W at={58.6} size={158} c={C.gold}>OʻZGARTIRISH</W>:null}{t>59.3?<Tag at={59.34} size={64} style={{marginTop:14}}>VAKOLATI BERILGAN</Tag>:null}</Col></Shake>;};
export const Balance=()=>{const t=useT(),a=sp(t,61.42,9,120),b=sp(t,63.3,9,120),tilt=mix(0,-15,a)+mix(0,5,b)-p(t,63.95,.6)*6,rec=p(t,63.95,1.2,inOut);
  const pan=(s:number,ch:React.ReactNode,op=1,sc=1,bl=0)=>{const r=tilt*Math.PI/180,x=540+s*360*Math.cos(r),y=700+s*360*Math.sin(r);return <div style={{position:'absolute',left:x-190,top:y,width:380,opacity:op,transform:`scale(${sc})`,transformOrigin:'50% 0',filter:bl?`blur(${bl}px)`:undefined}}><svg width={380} height={330} viewBox="0 0 380 330"><path d="M190 0L40 260M190 0L340 260" stroke={C.ink} strokeWidth={6}/><path d="M10 260H370A180 70 0 0 1 10 260Z" fill={C.ink}/></svg><div style={{position:'absolute',top:0,width:380,height:262,display:'flex',alignItems:'flex-end',justifyContent:'center'}}>{ch}</div></div>;};
  return <AbsoluteFill style={{background:C.ivory}}><AbsoluteFill style={{backgroundImage:'radial-gradient(rgba(11,10,13,.13) 2px,transparent 2.4px)',backgroundSize:'22px 22px'}}/>
    <div style={{position:'absolute',left:527,top:690,width:26,height:700,background:C.ink}}/><div style={{position:'absolute',left:340,top:1380,width:400,height:34,background:C.ink,borderRadius:10}}/>
    {pan(1,<div style={{transform:`translateY(${(1-b)*-900}px)`,display:'flex',flexDirection:'column-reverse',opacity:t>62.6?1:0}}>{[0,1,2,3].map(i=><div key={i} style={{width:150,height:38,borderRadius:'50%/50%',background:'#c9a23c',border:'5px solid #7d6016',marginTop:-14}}/>)}</div>,1-rec*.62,1-rec*.45,rec*7)}
    {pan(-1,<div style={{transform:`translateY(${(1-a)*-900}px) scale(${1+.05*Math.sin(t*7)})`,opacity:t>61.2?1:0}}><svg width={220} viewBox="0 0 24 24"><path fill={C.red} d="M12 21S3 14.500 3 8.500A4.800 4.800 0 0 1 12 6a4.800 4.800 0 0 1 9 2.500C21 14.500 12 21 12 21z"/><path fill="#fff" d="M11 8v5.200a1.700 1.700 0 1 0 1 1.500V10h2.500V8z"/></svg></div>)}
    <div style={{position:'absolute',left:180,top:690,width:720,height:24,borderRadius:12,background:C.red,transform:`rotate(${tilt}deg)`}}/><div style={{position:'absolute',left:510,top:672,width:60,height:60,borderRadius:30,background:C.gold,border:`8px solid ${C.ink}`,boxSizing:'border-box'}}/>
    <Col y={245}><W at={61.05} size={165} c={C.red} style={{textShadow:'none'}}>MAʼNAVIY</W><W at={61.48} size={120} c={C.ink} from="up" style={{textShadow:'none'}}>MANFAAT</W></Col>
    <Col y={1440}><div style={{opacity:1-rec*.65,transform:`scale(${1-rec*.35})`,filter:rec>.05?`blur(${rec*4}px)`:undefined}}><W at={62.76} size={130} c={C.ink} style={{textShadow:'none'}}>MODDIY MANFAAT</W></div></Col></AbsoluteFill>;};

/* 13. San'atkor -> vazir */
export const Minister=()=>{const t=useT(),k=p(t,67.7,.55,inOut),s=mix(100,46,k);
  return <Shake at={[68.5]} amp={26}><AbsoluteFill style={{background:C.ink}}><AbsoluteFill style={{background:'radial-gradient(75% 50% at 45% 45%,#12070b 45%,#6d1022 100%)'}}/><div style={{position:'absolute',top:330,left:0,width:1080,height:1080,transform:`translateX(${-k*290}px) scale(${mix(1.25,1,k)})`,maskImage:'radial-gradient(50% 50% at 50% 50%,#000 60%,transparent)',WebkitMaskImage:'radial-gradient(50% 50% at 50% 50%,#000 60%,transparent)'}}><Clip n="arch_c" a={65.35} b={69.05} f="contrast(1.2) saturate(1.1)"/></div>
    <AbsoluteFill style={{clipPath:`polygon(${s+12}% 0,100% 0,100% 100%,${s-12+k*22}% 100%)`,background:'#0f2038'}}>{PORTRAIT?<Img src={staticFile(PORTRAIT)} style={{position:'absolute',left:300,top:380,width:900,height:1000,objectFit:'cover',objectPosition:'50% 10%'}}/>:<><div style={{position:'absolute',inset:0,background:'linear-gradient(#0b86b8 0 32%,#d8203a 32% 33%,#eef2f4 33% 65%,#d8203a 65% 66%,#1f9c4a 66%)',transform:`scale(1.2) skewY(${-5+Math.sin(t*3)*1.2}deg)`,filter:'brightness(.8)'}}/><svg viewBox="0 0 200 260" style={{position:'absolute',left:500,top:520,width:640,transform:`translateY(${(1-sp(t,67.85,13))*500}px)`}}><circle cx={100} cy={52} r={42} fill="#0b0a0d"/><path d="M8 260V170a62 58 0 0 1 62-58h60a62 58 0 0 1 62 58v90z" fill="#0b0a0d"/><path d="M76 112L100 168L124 112z" fill="#fff"/><path d="M94 116h12l5 38l-11 16l-11-16z" fill="#d8203a"/></svg></>}</AbsoluteFill>
    <Shade o={.95}/><Col y={1130} align="flex-start"><W at={66.38} size={190}>SANʼATKOR</W></Col><Col y={1350} align="flex-end"><W at={67.78} size={100} from="right">MADANIYAT</W><W at={68.5} size={250} c={C.gold}>VAZIRI</W></Col><ArchCredit/></AbsoluteFill></Shake>;};

/* 14. Raqobat, Yulduz Usmonova */
export const Rivals=()=>{const t=useT(),x=p(t,71.72,.18);return <Shake at={[71.72]}><Clip n="smoke" a={69.05} b={70.95} z={[1.05,1.25]}/><Enter at={70.95} type="whipL"><Clip n="gala_clap" a={70.95} b={72.38} z={[1.05,1.2]}/></Enter><Shade o={.93}/>
    {t<70.95?<>{[0,1].map(i=><div key={i} style={{position:'absolute',top:640,left:i?600:140,transform:`translateX(${(1-sp(t,69.7,12))*(i?500:-500)}px) rotate(${i?-22:22}deg)`}}><svg width={330} height={620} viewBox="0 0 60 113"><rect x={14} y={2} width={32} height={40} rx={16} fill={i?C.blue:C.gold}/><path d="M14 18h32M14 26h32M22 3v38M30 2v40M38 3v38" stroke="rgba(0,0,0,.35)" strokeWidth={1.4}/><rect x={12} y={40} width={36} height={8} rx={3} fill="#f3eadb"/><path d="M18 48h24l-5 62H23z" fill="#17131a"/></svg></div>)}<Col y={1290}><W at={70.26} size={168}>RAQOBATCHILARI</W></Col></>:
    <Col y={1160}><div style={{position:'relative'}}><W at={71.45} size={290}>XAFA</W><div style={{position:'absolute',left:-40,top:'48%',height:30,width:`calc(${x*100}% + ${x*80}px)`,background:C.red}}/></div>{t>71.7?<W at={71.76} size={150} c={C.gold}>QILMAYDI</W>:null}</Col>}</Shake>;};
export const Yulduz=()=>{const t=useT(),me=p(t,76.4,.6),yu=p(t,77.2,1),K=(k:number,H:number)=>H*k;
  return <Shake at={[73.5,77.42]} amp={16}><Clip n="yul_b" a={72.38} b={74.75} z={[1.16,1.05]}/><Enter at={74.75} type="whipU"><Clip n="yul_c" a={74.75} b={75.85} z={[1.05,1.15]}/></Enter><Enter at={75.85} type="flash"><Clip n="yul_dance" a={75.85} b={79.55} z={[1.1,1.25]} f="brightness(.5) saturate(1.3) blur(5px)"/></Enter><Shade o={.88}/>
    {t<74.75?<Col y={1180} align="flex-start"><W at={73.48} size={215} c={C.gold} from="left">YULDUZ</W><W at={74.05} size={180} from="left">USMONOVA</W></Col>:t<75.85?<Col y={1280}><W at={74.8} size={240}>KONSERTI</W></Col>:
    <><Col y={270}><W at={75.95} size={130}>QUVONCH</W></Col>
      {([[190,300,me,'OʻZ KONSERTI',C.ivory],[590,760,yu,'YULDUZ KONSERTI',C.gold]] as const).map(([x,H,k,l,c],i)=><div key={i} style={{position:'absolute',left:x,bottom:560,width:300,height:K(k,H),background:`linear-gradient(${c},${i?'#c4571d':'#8d8375'})`,borderRadius:'18px 18px 0 0',boxShadow:i?'0 0 80px rgba(243,182,63,.55)':undefined}}>
        <div style={{position:'absolute',top:-150,width:'100%',textAlign:'center',opacity:p(k,.7,.3)}}><svg width={120} viewBox="0 0 24 24" style={{transform:`scale(${1+(i?.12:.03)*Math.sin(t*10)})`}}><path fill={C.red} d="M12 21S3 14.500 3 8.500A4.800 4.800 0 0 1 12 6a4.800 4.800 0 0 1 9 2.500C21 14.500 12 21 12 21z"/></svg></div></div>)}
      <div style={{position:'absolute',top:1360,left:110,right:110,height:10,background:'#fff'}}/>
      {t>76.35?<div style={{position:'absolute',top:1392,left:130,width:420,textAlign:'center'}}><W at={76.35} size={62} from="up">OʻZ KONSERTI</W></div>:null}{t>77.2?<div style={{position:'absolute',top:1392,left:530,width:420,textAlign:'center'}}><W at={77.2} size={62} c={C.gold} from="up">YULDUZ KONSERTI</W></div>:null}</>}
    {t<79.5?<Credit>Lavha: MARALUZ</Credit>:null}</Shake>;};

/* 15. Savol + CTA */
export const Ask=()=>{const t=useT(),c=sp(t,83.18,10),n=Math.floor(p(t,83.35,.6,Easing.linear)*16);
  return <Shake at={[81.36]} amp={14}><AbsoluteFill style={{background:'radial-gradient(75% 50% at 50% 42%,#7a1226,#14060b 75%)'}}/>
    {Array.from({length:60},(_,i)=>{const h=(40+130*(.2+.8*Math.abs(Math.sin(i*Math.PI/30))))*Math.abs(Math.sin(t*6.1+i*1.7)*Math.sin(t*3.3+i*.61));return <div key={i} style={{position:'absolute',left:535,top:790,width:10,height:h,background:i%3?C.gold:C.ivory,transformOrigin:'50% 0',transform:`rotate(${i*6}deg) translateY(395px)`,borderRadius:5}}/>;})}
    <div style={{position:'absolute',left:160,top:410,width:760,height:760,borderRadius:'50%',background:'repeating-radial-gradient(#0c0b0d 0 6px,#232026 7px 9px)',boxShadow:'0 40px 90px rgba(0,0,0,.6)',transform:`scale(${sp(t,79.5,13)}) rotate(${t*70}deg)`}}><div style={{position:'absolute',inset:0,borderRadius:'50%',background:'conic-gradient(transparent 0 8%,rgba(255,255,255,.16) 13%,transparent 18% 58%,rgba(255,255,255,.16) 63%,transparent 68%)'}}/></div>
    <div style={{position:'absolute',left:315,top:565,width:450,height:450,borderRadius:'50%',overflow:'hidden',border:`12px solid ${C.gold}`,boxSizing:'border-box',transform:`scale(${sp(t,79.6,12)})`}}><Clip n="arch_face" a={79.5} b={84.5} skip={.5} f="contrast(1.2) saturate(1.1)"/></div>
    <Col y={192}><W at={80.2} size={118} from="up">OZODBEKNING</W></Col>
    <Col y={1262}><W at={81.1} size={120} c={C.gold}>ENG ZOʻR QOʻSHIGʻI</W>{t<83.1?<W at={82.28} size={215}>QAYSI?</W>:null}</Col>
    {t>83.1?<div style={{position:'absolute',left:110,top:1440,width:780,height:140,borderRadius:70,background:'#fff',transform:`scale(${c})`,display:'flex',alignItems:'center',padding:'0 30px 0 26px',boxSizing:'border-box',boxShadow:'0 24px 60px rgba(0,0,0,.5)'}}><div style={{width:90,height:90,borderRadius:45,background:C.red,display:'grid',placeItems:'center'}}><svg width={52} viewBox="0 0 24 24"><path fill="#fff" d="M4 3h16a2 2 0 0 1 2 2v11a2 2 0 0 1-2 2h-8l-6 4v-4H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2z"/></svg></div><div style={{fontFamily:'Manrope',fontWeight:800,fontSize:62,color:C.ink,marginLeft:28}}>{'Izohlarda yozing'.slice(0,n)}<span style={{color:C.red,opacity:Math.floor(t*5)%2}}>|</span></div></div>:null}<ArchCredit/></Shake>;};
