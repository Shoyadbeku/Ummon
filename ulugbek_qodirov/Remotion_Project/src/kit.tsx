import React,{createContext,useContext} from 'react';
import {AbsoluteFill,Easing,Img,OffthreadVideo,Sequence,interpolate,spring,staticFile,useCurrentFrame,random} from 'remotion';
export const FPS=30;
export const C={ink:'#0B0908',ivory:'#F4EBDA',hot:'#FF4A1C',gold:'#F2B544',cold:'#9DB6C9'};
export const HEAD='Anton';export const SERIF='InstrSerif';
const Base=createContext(0);
/** Global time in seconds: every scene is written against the voice-over clock. */
export const useT=()=>useContext(Base)+useCurrentFrame()/FPS;
export const S:React.FC<{a:number;b:number;children:React.ReactNode}>=({a,b,children})=>{
  const base=useContext(Base);const f=Math.round(a*FPS),e=Math.round(b*FPS);
  return <Sequence from={f-Math.round(base*FPS)} durationInFrames={e-f}><Base.Provider value={f/FPS}>{children}</Base.Provider></Sequence>;
};
const clamp={extrapolateLeft:'clamp',extrapolateRight:'clamp'} as const;
export const out=Easing.bezier(.16,1,.3,1),inn=Easing.bezier(.7,0,.84,0),io=Easing.bezier(.76,0,.24,1);
export const ip=(t:number,x:number[],y:number[],easing=out)=>interpolate(t,x,y,{...clamp,easing});
export const lin=(t:number,x:number[],y:number[])=>interpolate(t,x,y,clamp);
export const sp=(t:number,a:number,damping=13,stiffness=170,mass=.7)=>spring({frame:Math.max(0,(t-a)*FPS),fps:FPS,config:{damping,stiffness,mass}});
export const shake=(t:number,at:number,amp=22,dur=.35)=>{const k=t<at||t>at+dur?0:1-(t-at)/dur;const i=Math.round(t*30);return {x:(random('x'+i)-.5)*2*amp*k*k,y:(random('y'+i)-.5)*2*amp*k*k}};

/** Directional motion blur, used on whips only. */
export const MB:React.FC<{x?:number;y?:number;children:React.ReactNode;style?:React.CSSProperties}>=({x=0,y=0,children,style})=>{
  const id=`mb${Math.round(x)}_${Math.round(y)}`;const on=x>.6||y>.6;
  return <AbsoluteFill style={{...style,filter:on?`url(#${id})`:undefined}}>
    {on&&<svg width={0} height={0} style={{position:'absolute'}}><filter id={id} x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation={`${Math.round(x)} ${Math.round(y)}`}/></filter></svg>}
    {children}</AbsoluteFill>;
};
export type In='l'|'r'|'u'|'d'|'punch'|'cut';
/** Shot: entrance whip / punch-in with motion blur, then a constant drift. */
export const Shot:React.FC<{a:number;dir?:In;z?:[number,number];b:number;children:React.ReactNode;rot?:number;origin?:string}>=({a,b,dir='punch',z=[1.02,1.1],children,rot=0,origin='50% 45%'})=>{
  const t=useT();const p=ip(t,[a,a+.3],[0,1]);const q=1-p;
  const tx=dir==='l'?-q*900:dir==='r'?q*900:0,ty=dir==='u'?-q*1300:dir==='d'?q*1300:0;
  const s=lin(t,[a,b],z)*(dir==='punch'?1+q*.28:1);
  const v=q*60;
  return <MB x={dir==='l'||dir==='r'?v:dir==='punch'?q*10:0} y={dir==='u'||dir==='d'?v:dir==='punch'?q*10:0}>
    <AbsoluteFill style={{transform:`translate(${tx}px,${ty}px) scale(${s}) rotate(${rot*lin(t,[a,b],[-1,1])}deg)`,transformOrigin:origin}}>{children}</AbsoluteFill></MB>;
};
export const Vid:React.FC<{n:string;filter?:string;style?:React.CSSProperties;rate?:number}>=({n,filter,style,rate=1})=>
  <AbsoluteFill style={{background:C.ink}}><OffthreadVideo muted src={staticFile(`v/${n}.mp4`)} playbackRate={rate} style={{width:'100%',height:'100%',objectFit:'cover',filter,...style}}/></AbsoluteFill>;
export const Pic:React.FC<{n:string;style?:React.CSSProperties}>=({n,style})=><Img src={staticFile(`i/${n}`)} style={{width:'100%',height:'100%',objectFit:'cover',display:'block',...style}}/>;
/** 2.5D photo: subject and its own background move at different depths. `mid` sits between them. */
export const Para:React.FC<{n:string;a:number;b:number;pos?:string;bg?:[number,number];fg?:[number,number];pan?:[number,number];filter?:string;bgFilter?:string;mid?:React.ReactNode;origin?:string;dy?:number;fgStyle?:React.CSSProperties}>=
({n,a,b,pos='50% 50%',bg=[1.12,1.04],fg=[1.04,1.2],pan=[0,0],filter,bgFilter='',mid,origin='50% 60%',dy=0,fgStyle})=>{
  const t=useT();const x=lin(t,[a,b],pan);
  return <AbsoluteFill style={{filter}}>
    <AbsoluteFill style={{transform:`translateX(${-x*.5}px) scale(${lin(t,[a,b],bg)})`,transformOrigin:origin}}><Pic n={`${n}_bg.jpg`} style={{objectPosition:pos,filter:bgFilter||undefined}}/></AbsoluteFill>
    {mid}
    <AbsoluteFill style={{transform:`translate(${x}px,${dy}px) scale(${lin(t,[a,b],fg)})`,transformOrigin:origin,...fgStyle}}><Pic n={`${n}_fg.webp`} style={{objectPosition:pos}}/></AbsoluteFill>
  </AbsoluteFill>;
};
/** Letters rise out of a mask, staggered, with vertical motion blur. */
export const Rise:React.FC<{s:string;at:number;size:number;color?:string;font?:string;gap?:number;ls?:number;style?:React.CSSProperties;out?:number}>=({s,at,size,color=C.ivory,font=HEAD,gap=.022,ls=0,style,out:o})=>{
  const t=useT();
  return <div style={{display:'flex',justifyContent:'center',overflow:'hidden',lineHeight:1.12,fontFamily:font,fontSize:size,color,letterSpacing:ls,whiteSpace:'pre',padding:'0 .08em',...style}}>
    {[...s].map((c,i)=>{const p=sp(t,at+i*gap,15,190,.6);const e=o?ip(t,[o+i*.012,o+.22+i*.012],[0,1],inn):0;const v=Math.abs(1-p)*10;
      return <span key={i} style={{display:'inline-block',opacity:Math.min(1,p*2.2),transform:`translateY(${(1-p)*115-e*120}%) rotate(${(1-p)*9}deg)`,filter:v>.6&&v<10?`blur(${v*.5}px)`:undefined}}>{c}</span>})}
  </div>;
};
/** One word slammed towards camera. */
export const Slam:React.FC<{s:string;at:number;size:number;color?:string;style?:React.CSSProperties;from?:number}>=({s,at,size,color=C.ivory,style,from=2.6})=>{
  const t=useT();if(t<at)return null;const p=ip(t,[at,at+.22],[0,1]);
  return <div style={{fontFamily:HEAD,fontSize:size,lineHeight:1.05,color,textAlign:'center',whiteSpace:'pre',transform:`scale(${from+(1-from)*p})`,opacity:lin(t,[at,at+.07],[0,1]),filter:p<.96?`blur(${(1-p)*16}px)`:undefined,...style}}>{s}</div>;
};
export const At:React.FC<{y:number;x?:number;children:React.ReactNode;style?:React.CSSProperties}>=({y,x=0,children,style})=><div style={{position:'absolute',left:x,right:-x,top:y,...style}}>{children}</div>;
export const Shade:React.FC<{top?:number;bottom?:number;all?:number}>=({top=.55,bottom=.7,all=0})=><AbsoluteFill style={{background:`linear-gradient(180deg,rgba(8,6,5,${top}) 0%,rgba(8,6,5,${all}) 32%,rgba(8,6,5,${all}) 58%,rgba(8,6,5,${bottom}) 100%)`}}/>;
/** Light leak that blooms across a cut. */
export const Leak:React.FC<{at:number;c?:string;d?:number}>=({at,c='255,120,40',d=.5})=>{const t=useT();if(t<at-.1||t>at+d)return null;const k=t<at?lin(t,[at-.1,at],[0,1]):1-lin(t,[at,at+d],[0,1]);const x=lin(t,[at-.1,at+d],[-20,120]);
  return <AbsoluteFill style={{mixBlendMode:'screen',opacity:k*.9,background:`radial-gradient(60% 90% at ${x}% 40%,rgba(${c},.95),rgba(${c},.25) 45%,transparent 72%)`}}/>};
export const Flash:React.FC<{at:number;o?:number}>=({at,o=.75})=>{const t=useT();const k=t<at||t>at+.16?0:1-(t-at)/.16;return k?<AbsoluteFill style={{background:'#fff3e0',opacity:k*o}}/>:null};
export const Finish:React.FC=()=>{const f=useCurrentFrame();const i=Math.floor(f/2);
  return <><AbsoluteFill style={{background:'radial-gradient(75% 62% at 50% 46%,transparent 55%,rgba(0,0,0,.5) 100%)'}}/>
  <AbsoluteFill style={{mixBlendMode:'overlay',opacity:.1,transform:`scale(${i%2?1:-1},${i%3?1:-1})`}}><Pic n={`grain${i%6}.png`}/></AbsoluteFill></>};
