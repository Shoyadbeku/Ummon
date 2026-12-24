import React,{createContext,useContext} from 'react';
import {AbsoluteFill,Easing,OffthreadVideo,Sequence,interpolate,spring,staticFile,useCurrentFrame,delayRender,continueRender} from 'remotion';

export const C={ink:'#0b0a0d',red:'#d8203a',gold:'#f3b63f',ivory:'#f3eadb',blue:'#2ea6d8'};
const h=delayRender('fonts');
Promise.all([new FontFace('Anton',`url(${staticFile('fonts/Anton.ttf')})`),new FontFace('Manrope',`url(${staticFile('fonts/Manropewght800.ttf')})`,{weight:'800'}),new FontFace('Manrope',`url(${staticFile('fonts/Manropewght500.ttf')})`,{weight:'500'})]
  .map(f=>f.load().then(x=>(document.fonts as any).add(x)))).then(()=>continueRender(h));

export const outExpo=Easing.bezier(0.16,1,0.3,1), inExpo=Easing.bezier(0.7,0,0.84,0), inOut=Easing.bezier(0.76,0,0.24,1);
const Off=createContext(0);
/** Absolyut vaqt (soniya) — hamma animatsiya ovozdagi so'z vaqtiga bog'lanadi */
export const useT=()=>useCurrentFrame()/30+useContext(Off);
export const p=(t:number,at:number,d:number,e=outExpo)=>interpolate(t,[at,at+d],[0,1],{extrapolateLeft:'clamp',extrapolateRight:'clamp',easing:e});
export const sp=(t:number,at:number,damping=13,stiffness=170,mass=.7)=>spring({frame:(t-at)*30,fps:30,config:{damping,stiffness,mass}});
export const mix=(a:number,b:number,k:number)=>a+(b-a)*k;
export const S:React.FC<{a:number;b:number;children:React.ReactNode}>=({a,b,children})=>{
  const base=Math.round(useContext(Off)*30),f=Math.round(a*30);return <Sequence from={f-base} durationInFrames={Math.round(b*30)-f}><Off.Provider value={f/30}>{children}</Off.Provider></Sequence>;};

type In='whipL'|'whipR'|'whipU'|'zoom'|'flash'|'none';
/** Sahnaga kirish: harakat + xiralik (motion blur) */
export const Enter:React.FC<{at:number;type:In;d?:number;children:React.ReactNode}>=({at,type,d=.36,children})=>{
  const t=useT(),k=p(t,at,d),r=1-k;if(t<at-.001)return null;
  const tr=type==='whipL'?`translateX(${r*70}%)`:type==='whipR'?`translateX(${-r*70}%)`:type==='whipU'?`translateY(${r*60}%)`:type==='zoom'?`scale(${1+r*.7})`:'none';
  return <AbsoluteFill style={{transform:tr,filter:type!=='none'&&type!=='flash'&&r>.03?`blur(${r*26}px)`:undefined}}>{children}
    {type==='flash'&&r>.01?<AbsoluteFill style={{background:'#fff4dc',opacity:r*.85}}/>:null}</AbsoluteFill>;};

export const Shake:React.FC<{at:number[];amp?:number;children:React.ReactNode}>=({at,amp=22,children})=>{
  const t=useT();let x=0,y=0;for(const a of at){const q=t-a;if(q>=0&&q<.45){const e=amp*Math.exp(-q*9);x+=e*Math.sin(q*95);y+=e*Math.cos(q*78);}}
  return <AbsoluteFill style={{transform:`translate(${x}px,${y}px) scale(${x||y?1.03:1})`}}>{children}</AbsoluteFill>;};

/** To'liq kadr lavha. from/to — sekin zoom */
export const Clip:React.FC<{n:string;a:number;b:number;z?:[number,number];f?:string;o?:string;style?:React.CSSProperties;rate?:number;skip?:number}>=({n,a,b,z=[1.04,1.14],f='contrast(1.1) saturate(1.08)',o='50% 50%',style,rate=1,skip=0})=>{
  const t=useT();return <S a={a} b={b}><AbsoluteFill style={{overflow:'hidden',background:C.ink}}><OffthreadVideo muted src={staticFile(`clips/${n}.mp4`)} trimBefore={Math.round(skip*30)} playbackRate={rate} style={{width:'100%',height:'100%',objectFit:'cover',transformOrigin:o,transform:`scale(${interpolate(t,[a,b],z,{extrapolateLeft:'clamp',extrapolateRight:'clamp'})})`,filter:f,...style}}/></AbsoluteFill></S>;};

/** Kinetik so'z: vaqti kelganda zarb bilan tushadi */
export const W:React.FC<{at:number;out?:number;size?:number;c?:string;children:React.ReactNode;from?:'big'|'up'|'left'|'right';style?:React.CSSProperties;font?:string}>=({at,out,size=150,c=C.ivory,children,from='big',style,font='Anton'})=>{
  const t=useT();if(t<at-.001)return null;const k=sp(t,at),e=p(t,at,.2),x=out?p(t,out,.22,inExpo):0;
  const tr=from==='big'?`scale(${mix(1.75,1,k)})`:from==='up'?`translateY(${(1-k)*110}%)`:`translateX(${(1-k)*(from==='left'?-120:120)}px) skewX(${(1-k)*(from==='left'?14:-14)}deg)`;
  return <div style={{fontFamily:font,fontSize:size,lineHeight:1.12,color:c,whiteSpace:'nowrap',letterSpacing:font==='Anton'?'.01em':'-.01em',fontWeight:font==='Anton'?400:800,opacity:e*(1-x),transform:`${tr} translateY(${-x*60}px)`,filter:(1-e)>.05||x>.05?`blur(${(1-e)*16+x*12}px)`:undefined,textShadow:'0 6px 30px rgba(0,0,0,.45)',...style}}>{children}</div>;};

export const Col:React.FC<{y:number;children:React.ReactNode;align?:'center'|'flex-start'|'flex-end';x?:number}>=({y,children,align='center',x=80})=>
  <div style={{position:'absolute',top:y,left:x,right:x,display:'flex',flexDirection:'column',alignItems:align}}>{children}</div>;

export const Shade:React.FC<{dir?:string;o?:number}>=({dir='to top',o=.85})=><AbsoluteFill style={{background:`linear-gradient(${dir},rgba(8,6,10,${o}) 0%,rgba(8,6,10,${o*.55}) 28%,rgba(8,6,10,0) 60%)`}}/>;
export const Credit:React.FC<{children:React.ReactNode;c?:string}>=({children,c='rgba(255,255,255,.62)'})=><div style={{position:'absolute',left:64,top:150,fontFamily:'Manrope',fontWeight:500,fontSize:28,color:c,textShadow:'0 1px 6px rgba(0,0,0,.7)'}}>{children}</div>;
export const Tag:React.FC<{at:number;children:React.ReactNode;bg?:string;c?:string;size?:number;style?:React.CSSProperties}>=({at,children,bg=C.gold,c=C.ink,size=46,style})=>{
  const t=useT(),k=p(t,at,.35);if(t<at)return null;return <div style={{clipPath:`inset(0 ${100-k*100}% 0 0)`,background:bg,color:c,fontFamily:'Manrope',fontWeight:800,fontSize:size,padding:'.28em .6em',whiteSpace:'nowrap',...style}}>{children}</div>;};

/** Slot-mashina raqamlari */
export const Roll:React.FC<{v:string;at:number;d?:number;size:number;c?:string}>=({v,at,d=1,size,c=C.ivory})=>{
  const t=useT();return <div style={{display:'flex',fontFamily:'Anton',fontSize:size,lineHeight:1,color:c}}>{v.split('').map((ch,i)=>{
    const k=p(t,at,d+i*.16,Easing.bezier(.12,.8,.2,1)),n=+ch+20,pos=k*n,sd=(1-k)*10;
    return <div key={i} style={{height:'1.16em',overflow:'hidden',width:'.5em',textAlign:'center',position:'relative'}}><div style={{position:'absolute',left:0,right:0,transform:`translateY(${-pos*1.16}em)`,filter:sd>.6?`blur(${Math.min(5,sd)}px)`:undefined}}>
      {Array.from({length:n+2},(_,j)=><div key={j} style={{height:'1.16em',lineHeight:'1.16em'}}>{j%10}</div>)}</div></div>;})}</div>;};

/** Ustki kino qatlami: don, vinyetka, yorug'lik sizishi */
export const Film:React.FC<{leaks:number[]}>=({leaks})=>{
  const f=useCurrentFrame(),t=f/30;let l=0,s=0;leaks.forEach((a,i)=>{const q=t-a+.12;if(q>0&&q<.6){l=Math.max(l,Math.sin(q/.6*Math.PI));s=i;}});
  return <AbsoluteFill style={{pointerEvents:'none'}}>
    {l>.02?<AbsoluteFill style={{mixBlendMode:'screen',opacity:l*.75,background:`radial-gradient(60% 45% at ${s%2?100:0}% ${20+(s*37)%60}%,rgba(255,150,50,.95),rgba(230,40,50,.45) 45%,transparent 75%)`}}/>:null}
    <AbsoluteFill style={{backgroundImage:`url(${staticFile('img/grain.png')})`,backgroundPosition:`${(f*137)%512}px ${(f*211)%512}px`,mixBlendMode:'overlay',opacity:.30}}/>
    <AbsoluteFill style={{background:'radial-gradient(75% 62% at 50% 48%,transparent 60%,rgba(0,0,0,.5) 100%)'}}/></AbsoluteFill>;};
