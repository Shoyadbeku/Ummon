import React from 'react';
import {AbsoluteFill,Easing} from 'remotion';
import {C,Clip,Col,Credit,Enter,Roll,S,Shade,Shake,Tag,W,inOut,mix,outExpo,p,sp,useT} from './lib';
import map from './data/map.json';

/** Lavha muallifi — kadr burchagida */
export const Src:React.FC<{a:number;b:number;children:string}>=({a,b,children})=>{const t=useT();return t>=a&&t<b?<Credit>{children}</Credit>:null;};

/* 1. HOOK — "Bir paytlar uning qo'shiq aytish huquqini tortib olishgan" */
const Tape:React.FC<{at:number;y:number;r:number;text:string}>=({at,y,r,text})=>{const t=useT(),k=p(t,at,.2);if(t<at)return null;
  return <div style={{position:'absolute',left:-160,width:1400,top:y,transform:`rotate(${r}deg) translateX(${(1-k)*(r>0?-110:110)}%)`,background:C.red,color:'#fff',fontFamily:'Anton',fontSize:92,lineHeight:1.45,textAlign:'center',whiteSpace:'nowrap',boxShadow:'0 18px 50px rgba(0,0,0,.6)'}}>{text}</div>;};
export const Hook=()=>{const t=useT(),cut=2.3,g=p(t,cut,.12),ring=t<cut?1:0;
  return <Shake at={[0,2.3,2.72]} amp={30}><AbsoluteFill style={{background:C.ink}}>
    <AbsoluteFill style={{background:`radial-gradient(70% 45% at 50% 38%,${g>.5?'#3a0a12':'#6b1020'} 0%,#1a070d 60%,${C.ink} 100%)`}}/>
    <AbsoluteFill style={{transform:`scale(${mix(1.55,1.02,p(t,-.03,.6))+t*.02})`,transformOrigin:'50% 32%'}}><Clip n="oz_sing" a={0} b={cut} z={[1,1]} f="contrast(1.15) saturate(1.2) brightness(1.15)"/></AbsoluteFill>
    <AbsoluteFill style={{transform:`scale(${mix(1.3,1.04,g)+(t-cut)*.05})`,transformOrigin:'50% 34%'}}><Clip n="oz_shush" a={cut} b={3.35} z={[1,1]} f="contrast(1.25) grayscale(1) brightness(.85)"/></AbsoluteFill>
    {ring?[0,1,2,3].map(i=>{const q=((t*1.1+i/4)%1);return <div key={i} style={{position:'absolute',left:540,top:800,width:1500*q,height:1500*q,transform:'translate(-50%,-50%)',borderRadius:'50%',border:`${8*(1-q)}px solid ${C.gold}`,opacity:(1-q)*.75}}/>;}):null}
    <Shade o={.96}/>
    <Col y={1160}><W at={-.12} out={.72} size={150}>BIR PAYTLAR…</W></Col><Col y={1130}><W at={.92} size={215}>QOʻSHIQ</W><W at={1.36} size={150} c={C.gold}>AYTISH HUQUQI</W></Col>
    <Tape at={cut} y={1225} r={-7} text="TORTIB OLISHGAN  ✕  TORTIB OLISHGAN"/><Tape at={2.62} y={1390} r={5} text="✕  TORTIB OLISHGAN  ✕  TORTIB OLISHGAN"/>
    <Src a={0} b={9}>Klip: RizaNovaUZ</Src>
  </AbsoluteFill></Shake>;};

/* 2. Yillar o'tib — rahbar */
export const Years=()=>{const t=useT(),k=p(t,3.65,1.5,inOut),y=Math.round(mix(2002,2020,k));
  return <Shake at={[6.68]} amp={26}><Clip n="city_night" a={3.35} b={4.75} z={[1.3,1.05]}/><Enter at={4.75} type="zoom"><Clip n="city_top" a={4.75} b={6.05} z={[1.05,1.3]}/></Enter><Enter at={6.05} type="whipU"><Clip n="oz_talk" a={6.05} b={7.75} z={[1.2,1.05]}/></Enter>
    <Shade o={.9}/><Src a={6.05} b={9}>Lavha: Kun.uz</Src>
    {t<5.15?<Col y={700}><div style={{fontFamily:'Anton',fontSize:440,lineHeight:1,color:C.ivory,opacity:1-p(t,4.95,.2),filter:k>.02&&k<.95?'blur(3px)':undefined,textShadow:'0 10px 60px rgba(0,0,0,.7)',transform:`scale(${1+k*.08})`}}>{y}</div><div style={{width:760,height:12,background:'rgba(255,255,255,.22)',marginTop:36}}><div style={{width:`${k*100}%`,height:'100%',background:C.gold}}/></div></Col>:null}
    {t>=5&&t<6.75?<svg viewBox="-20 -20 1040 700" style={{position:'absolute',top:560,left:40,width:1000,opacity:p(t,5,.2)*(1-p(t,6.5,.2))}}>{map.regions.map((r,i)=><path key={i} d={r.d} fill={C.gold} fillOpacity={.35*p(t,5.15+i*.05,.4)} stroke={C.gold} strokeWidth={3} pathLength={1} strokeDasharray={1} strokeDashoffset={1-p(t,5+i*.03,.8)}/>)}</svg>:null}
    <Col y={1150}><W at={6.02} from="up" size={118}>MADANIYATIGA</W><W at={6.68} size={270} c={C.gold}>RAHBAR</W></Col>
  </Shake>;};

/* 3. Ism, sana, joy */
export const Name=()=>{const t=useT();return <AbsoluteFill style={{background:C.ivory}}>
    <AbsoluteFill style={{backgroundImage:'radial-gradient(rgba(11,10,13,.13) 2px,transparent 2.4px)',backgroundSize:'22px 22px'}}/>
    <div style={{position:'absolute',top:470,left:110,width:860,height:860,transform:`rotate(${mix(-9,-2.5,sp(t,7.75,12))}deg) scale(${mix(.7,1,sp(t,7.75,12))})`,background:'#fff',padding:26,boxSizing:'border-box',boxShadow:'0 40px 90px rgba(30,10,10,.4)'}}><Clip n="oz_studio" a={7.75} b={9.3}/></div>
    <Col y={250}><W at={7.8} size={230} c={C.ink} from="left" style={{textShadow:'none'}}>OZODBEK</W></Col>
    <Col y={1330}><W at={8.5} size={196} c={C.red} from="right" style={{textShadow:'none'}}>NAZARBEKOV</W></Col></AbsoluteFill>;};
export const Birth=()=>{const t=useT(),day=Math.min(7,Math.max(1,1+Math.floor(p(t,11.0,.55,Easing.linear)*6.99))),fl=(p(t,11.0,.55,Easing.linear)*6.99)%1;
  return <AbsoluteFill style={{background:C.red}}><AbsoluteFill style={{background:'radial-gradient(60% 45% at 50% 45%,#f0405a,transparent)'}}/>
    <div style={{position:'absolute',left:140,top:470,width:800,height:930,background:'#fffaf0',borderRadius:28,boxShadow:'0 60px 120px rgba(60,0,10,.55)',transform:`perspective(1600px) rotateX(${mix(38,4,p(t,9.3,.6))}deg) rotateY(${mix(-22,3,p(t,9.3,2.8))}deg)`,overflow:'hidden'}}>
      <div style={{height:230,background:C.ink,display:'flex',alignItems:'center',justifyContent:'center',color:C.ivory,fontFamily:'Anton',fontSize:140}}>{t<11?<span style={{color:C.gold}}>1974</span>:'MAY · 1974'}</div>
      {[0,1].map(i=><div key={i} style={{position:'absolute',top:-24,left:200+i*370,width:30,height:84,borderRadius:15,background:'#b9b2a6'}}/>)}
      <div style={{height:700,display:'flex',alignItems:'center',justifyContent:'center',fontFamily:'Anton',color:C.red,perspective:900}}>
        {t<11?<div style={{transform:'translateY(-20px)'}}><Roll v="1974" at={9.32} d={.9} size={390} c={C.red}/></div>:<div style={{fontSize:640,lineHeight:1,transform:day<7?`rotateX(${-60*(1-fl)}deg)`:`scale(${mix(1.25,1,sp(t,11.5,9))})`}}>{day}</div>}</div></div></AbsoluteFill>;};
export const MapS=()=>{const t=useT(),sh=map.districts.find(d=>d.n==='Shakhrixan')!.c,an=map.andijan;
  const k1=p(t,12.35,.85,inOut),k2=p(t,13.25,.7,inOut),w=1160*Math.pow(118/1160,k1)*Math.pow(52/118,k2);
  const cx=mix(mix(500,an[0],k1),sh[0],k2),cy=mix(mix(328,an[1],k1),sh[1],k2),H=w*16/9,R=p(t,14.55,.45,inOut);
  const lab=(s:string,a:number,b:number,z:number,c=C.ivory)=>t>=a&&t<b?<Col y={330}><W at={a} out={b-.2} size={z} c={c}>{s}</W></Col>:null;
  return <AbsoluteFill style={{background:'#0c1220'}}>
    <AbsoluteFill style={{background:'radial-gradient(60% 40% at 50% 50%,#1c3356,transparent)'}}/>
    <svg viewBox={`${cx-w/2} ${cy-H/2} ${w} ${H}`} style={{position:'absolute',width:1080,height:1920}}>
      {map.regions.map((r,i)=>{const A=r.n.startsWith('Andijan');return <path key={i} d={r.d} fill={A?C.red:'#24426c'} fillOpacity={A?mix(.35,.9,k1)*(1-k2*.8):.9-.5*k1} stroke="#8fb7e6" strokeWidth={2.5} vectorEffect="non-scaling-stroke"/>;})}
      {k1>.4?map.districts.map((d,i)=>{const s=d.n==='Shakhrixan';return <path key={i} d={d.d} fill={s?C.gold:C.red} fillOpacity={(s?k2:.35)*p(t,13.0,.4)} stroke="#fff" strokeOpacity={.7*p(t,12.9,.4)} strokeWidth={s?5:2} vectorEffect="non-scaling-stroke"/>;}):null}</svg>
    {lab('OʻZBEKISTON',12.15,12.8,170)}{lab('ANDIJON',12.8,13.65,240,C.gold)}
    {t>13.6?<><div style={{position:'absolute',left:540,top:960,transform:`translate(-50%,-100%) translateY(${(1-sp(t,13.6,10))*-500}px)`}}><svg width={150} height={200} viewBox="0 0 60 80"><path d="M30 78C30 78 56 48 56 28A26 26 0 1 0 4 28C4 48 30 78 30 78Z" fill={C.red} stroke="#fff" strokeWidth={3}/><circle cx={30} cy={28} r={10} fill="#fff"/></svg></div>
      {[0,1].map(i=>{const q=(t-13.75+i*.4)%.8/.8;return t>13.75?<div key={i} style={{position:'absolute',left:540,top:960,width:420*q,height:180*q,transform:'translate(-50%,-50%)',borderRadius:'50%',border:'5px solid #fff',opacity:1-q}}/>:null;})}</>:null}
    <AbsoluteFill style={{clipPath:`circle(${R*115}% at 50% 48%)`}}><Clip n="andijon_b" a={14.55} b={15.62} z={[1.25,1.08]}/><Shade/></AbsoluteFill>
    {t>13.6?<Col y={1230}><W at={13.62} size={200} c={C.gold}>SHAHRIXON</W>{t>14.6?<W at={14.62} size={84} from="up" font="Manrope">tugʻilgan joyi</W>:null}</Col>:null}</AbsoluteFill>;};

/* 4. Oila -> sahna mehri */
const Note:React.FC<{c?:string;s?:number}>=({c=C.gold,s=110})=><svg width={s} height={s} viewBox="0 0 24 24"><path fill={c} d="M9 3v11.2A4 4 0 1 0 11 17.6V8h7V3z"/></svg>;
export const Family=()=>{const t=useT(),N=[[300,640,0],[780,640,.1],[540,1080,.2]];
  return <AbsoluteFill style={{background:C.ivory}}><AbsoluteFill style={{backgroundImage:'radial-gradient(rgba(11,10,13,.13) 2px,transparent 2.4px)',backgroundSize:'22px 22px'}}/>
    <Col y={270}><W at={15.66} size={200} c={C.ink} style={{textShadow:'none'}}>OILASIDA</W></Col>
    <svg style={{position:'absolute'}} width={1080} height={1920}><path d="M300 810V930H780V810M540 930V960" fill="none" stroke={C.ink} strokeWidth={9} pathLength={1} strokeDasharray={1} strokeDashoffset={1-p(t,15.8,.6)}/></svg>
    {N.map(([x,y,d],i)=>{const k=sp(t,15.7+d,11),X=p(t,16.92+i*.09,.18);return <div key={i} style={{position:'absolute',left:x-130,top:y-130,width:260,height:300,transform:`scale(${k})`}}>
      <svg viewBox="0 0 100 115" width={260}><circle cx={50} cy={57} r={48} fill={i===2?C.red:C.ink}/><circle cx={50} cy={44} r={16} fill={C.ivory}/><path d="M20 90a30 27 0 0 1 60 0" fill={C.ivory}/></svg>
      <div style={{position:'absolute',right:-50,top:-40,width:130,height:130,borderRadius:65,background:'#fff',boxShadow:'0 10px 30px rgba(0,0,0,.25)',display:'grid',placeItems:'center',transform:`scale(${sp(t,16.3+i*.07,10)})`}}><Note s={74} c={X>0?'#b8b0a3':C.gold}/>
        <svg style={{position:'absolute'}} width={130} height={130} viewBox="0 0 130 130"><path d="M24 24L106 106" stroke={C.red} strokeWidth={15} strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1-X} opacity={X>0?1:0}/></svg></div></div>;})}
    <Col y={1310}><W at={16.36} size={150} c={C.ink} from="up" style={{textShadow:'none'}}>SANʼATKOR</W><W at={16.92} size={150} c={C.red} style={{textShadow:'none'}}>BOʻLMAGAN</W></Col></AbsoluteFill>;};
export const Love=()=>{const t=useT(),pts=Array.from({length:109},(_,i)=>{const q=(i%36)/36;return `${i*10},${120+(q>.42&&q<.47?-100:q>=.47&&q<.53?85:q>.3&&q<.38?-18:0)}`;}).join(' ');
  return <Shake at={[20.52]} amp={18}><Clip n="oz_stage" a={17.5} b={18.62} z={[1.25,1.05]}/><Enter at={18.62} type="whipL"><Clip n="maq_hand" a={18.62} b={19.55} z={[1.05,1.2]}/></Enter><Enter at={19.55} type="flash"><Clip n="maq_girl" a={19.55} b={20.5} z={[1.18,1.05]} f="contrast(1.15) saturate(1.35) sepia(.15)"/></Enter><Enter at={20.5} type="zoom"><Clip n="oz_mehr" a={20.5} b={21.55} z={[1.2,1.05]}/></Enter>
    <Shade o={.92}/><Src a={17.5} b={18.62}>Lavha: ZOʻR TV</Src><Src a={20.5} b={22}>Lavha: ZOʻR TV</Src><svg viewBox="0 0 1080 240" style={{position:'absolute',top:1180,width:1080,opacity:1-p(t,21.35,.2)}}><polyline points={pts} fill="none" stroke={C.gold} strokeWidth={7} strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1-p(t,17.6,3.4,Easing.linear)} style={{filter:`drop-shadow(0 0 14px ${C.gold})`}}/></svg>
    <Col y={1370}>{t<18.62?<W at={17.98} size={230}>SAHNA</W>:t<19.5?<W at={18.66} size={230}>MUSIQA</W>:t<20.5?<W at={19.86} size={170}>CHEKSIZ</W>:<W at={20.52} size={280} c={C.gold}>MEHR</W>}</Col></Shake>;};

/* 5. 1994 — eski televizor */
export const Tv=()=>{const t=useT(),k=p(t,21.55,3.9,Easing.linear),e=sp(t,21.55,14,120);
  return <Shake at={[24.0]}><AbsoluteFill style={{background:'linear-gradient(#3b0a14,#120509)'}}><AbsoluteFill style={{background:'repeating-linear-gradient(90deg,rgba(0,0,0,.35) 0 34px,rgba(255,80,90,.07) 60px,rgba(0,0,0,.35) 96px)'}}/>
    <div style={{position:'absolute',left:70,top:360,width:940,height:850,borderRadius:64,background:'linear-gradient(160deg,#6b4a30,#2c1b11 70%)',boxShadow:'0 60px 120px rgba(0,0,0,.75), inset 0 4px 0 rgba(255,220,170,.25)',transform:`perspective(1500px) rotateY(${mix(-16,5,k)}deg) scale(${mix(.6,1,e)+k*.06})`}}>
      <div style={{position:'absolute',left:42,top:42,width:856,height:690,borderRadius:'70px/90px',overflow:'hidden',background:'#000',boxShadow:'inset 0 0 0 14px #110c0a'}}>
        <Clip n="oz_1993" a={21.55} b={23.35} z={[1.04,1.12]} f="contrast(1.15) saturate(1.2)"/><Clip n="arch_hand" a={23.35} b={25.55} z={[1.05,1.12]} f="contrast(1.2) saturate(1.3)"/>
        <AbsoluteFill style={{background:'repeating-linear-gradient(rgba(0,0,0,.28) 0 3px,transparent 3px 7px)'}}/><AbsoluteFill style={{boxShadow:'inset 0 0 130px 30px rgba(0,0,0,.75)'}}/>
        <div style={{position:'absolute',left:0,right:0,height:90,top:`${(t*43)%120-15}%`,background:'rgba(255,255,255,.09)'}}/>{t<21.75?<AbsoluteFill style={{background:'#fff',transform:`scaleY(${1-p(t,21.55,.2)})`}}/>:null}
        <div style={{position:'absolute',left:64,top:52,fontFamily:'monospace',fontWeight:700,fontSize:40,color:'#fff'}}>▶ PLAY</div></div>
      <div style={{position:'absolute',bottom:26,left:64,right:64,display:'flex',justifyContent:'space-between',alignItems:'center'}}><div style={{width:480,height:44,background:'repeating-linear-gradient(90deg,#140c07 0 8px,transparent 8px 18px)'}}/><div style={{display:'flex',gap:26}}>{[0,1].map(i=><div key={i} style={{width:64,height:64,borderRadius:32,background:'conic-gradient(#d9c7a5,#6d5a3c,#d9c7a5)',transform:`rotate(${t*60*(i?1:-1)}deg)`}}/>)}</div></div></div>
    <Col y={205}><W at={22.28} size={112} from="up">IJODIY YOʻLI</W></Col>
    {t>22.9?<Col y={1265}><Roll v="1994" at={22.95} d={.85} size={380} c={C.gold}/></Col>:null}<Src a={21.5} b={23.35}>Arxiv, 1993: Shahrixon (Baxor ayyomi)</Src><Src a={23.35} b={26}>Arxiv: Abdu Malik Nur</Src></AbsoluteFill></Shake>;};
