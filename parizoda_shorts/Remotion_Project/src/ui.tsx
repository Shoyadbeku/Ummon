import React from 'react';
import {AbsoluteFill,Easing,Img,OffthreadVideo,Sequence,continueRender,delayRender,interpolate,random,spring,staticFile,useCurrentFrame} from 'remotion';
export const C={ink:'#0B0708',red:'#E0182D',gold:'#F5C451',ivory:'#FFF6E6',ice:'#7FD4FF'};
export const f=(s:number)=>Math.round(s*30);
const h=delayRender('fonts');
Promise.all([['U',700,'u700'],['U',800,'u800'],['M',700,'m700'],['M',800,'m800']].map(async([n,w,x])=>{const q=new FontFace(n as string,`url(${staticFile(`fonts/${x}.woff2`)})`,{weight:String(w)});await q.load();(document.fonts as unknown as {add:(f:FontFace)=>void}).add(q)})).then(()=>continueRender(h));
export const cl={extrapolateLeft:'clamp',extrapolateRight:'clamp'} as const;
export const ease=Easing.bezier(.16,1,.3,1);
export const At:React.FC<{a:number;b:number;children:React.ReactNode}>=({a,b,children})=><Sequence from={f(a)} durationInFrames={f(b)-f(a)}>{children}</Sequence>;
export const GR:Record<string,string>={warm:'contrast(1.08) saturate(1.12)',cold:'contrast(1.12) saturate(.55) hue-rotate(-8deg) brightness(.82)',sad:'contrast(1.12) saturate(.62) brightness(.86)',red:'grayscale(.75) contrast(1.35) brightness(.72)'};
export const Vid:React.FC<{id:string;style?:React.CSSProperties}>=({id,style})=><OffthreadVideo muted src={staticFile(`s/${id}.mp4`)} style={{width:'100%',height:'100%',objectFit:'cover',...style}}/>;
// Shot: motion-blurred whip / zoom / spin entrances and exits + continuous camera drift
export const Shot:React.FC<{id:string;d:number;fx:string;out?:string;grade:string}>=({id,d,fx,out,grade})=>{
  const t=useCurrentFrame(); const p=interpolate(t,[0,8],[0,1],{...cl,easing:ease}); const q=1-p;
  const e=interpolate(t,[d-4,d],[0,1],{...cl,easing:Easing.in(Easing.cubic)});
  let x=0,s=1+.07*(t/Math.max(d,1)),r=0,bx=0,by=0,op=1;
  if(fx==='whipL'){x+=q*620;bx+=q*70} if(fx==='whipR'){x-=q*620;bx+=q*70}
  if(fx==='zoom'){s+=q*.55;bx+=q*14;by+=q*14} if(fx==='flash'){s+=q*.32;bx+=q*8;by+=q*8}
  if(fx==='spin'){r+=q*24;s+=q*.6;bx+=q*24;by+=q*24} if(fx==='fade')op=interpolate(t,[0,7],[0,1],cl);
  if(out==='whipL'){x-=e*520;bx+=e*60} if(out==='whipR'){x+=e*520;bx+=e*60}
  if(out==='zoom'){s+=e*.35;bx+=e*12;by+=e*12} if(out==='spin'){r-=e*16;s+=e*.4;bx+=e*16;by+=e*16}
  s+=Math.abs(x)/1080*1.2; const id2=`b${id}`; const on=bx+by>.6;
  return <AbsoluteFill style={{opacity:op,overflow:'hidden'}}>
    <svg width="0" height="0" style={{position:'absolute'}}><filter id={id2} x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation={`${bx} ${by}`} edgeMode="duplicate"/></filter></svg>
    <AbsoluteFill style={{transform:`translateX(${x}px) rotate(${r}deg) scale(${s})`,filter:`${GR[grade]}${on?` url(#${id2})`:''}`}}><Vid id={id}/></AbsoluteFill></AbsoluteFill>};
export const Flash:React.FC<{at:number;c?:string;o?:number;n?:number}>=({at,c='#fff',o=.75,n=7})=>{const t=useCurrentFrame()-f(at);if(t<0||t>n)return null;return <AbsoluteFill style={{background:c,opacity:o*(1-t/n)**2,mixBlendMode:'screen'}}/>};
export const shake=(t:number,hits:number[],amp=26)=>{let x=0,y=0;for(const h of hits){const k=t-f(h);if(k>=0&&k<14){const a=amp*Math.exp(-k/4);x+=a*(random(`x${h}${k}`)*2-1);y+=a*(random(`y${h}${k}`)*2-1)}}return[x,y]};
// Fit text to the mobile safe width
let cx:CanvasRenderingContext2D|null=null;
export const fit=(txt:string,size:number,max:number,font:string,track:number)=>{cx=cx||document.createElement('canvas').getContext('2d')!;cx.font=`${font==='A'?400:800} 100px ${font}`;const w=(cx.measureText(txt).width+txt.length*(track*100+1.5))/100;return Math.min(size,max/w)};
// Kinetic word: letters rise out of a mask on staggered springs, leave together
export const Word:React.FC<{children:string;size:number;color?:string;d:number;font?:string;track?:number;delay?:number;max?:number;style?:React.CSSProperties}>=({children,size:sz,color=C.ivory,d,font='U',track=-.03,delay=0,max=860,style})=>{const size=fit(children,sz,max,font,track);
  const t=useCurrentFrame()-delay; const o=interpolate(t,[d-delay-5,d-delay],[0,1],cl); let i=0;
  return <div style={{fontFamily:font,fontWeight:font==='A'?400:800,fontSize:size,lineHeight:1.08,letterSpacing:`${track}em`,color,whiteSpace:'nowrap',display:'flex',justifyContent:'center',textShadow:'0 6px 34px rgba(0,0,0,.65),0 2px 5px rgba(0,0,0,.5)',opacity:1-o,transform:`scale(${1+.05*t/30}) translateY(${-o*26}px)`,...style}}>
    {[...children].map((c,k)=>{const s=spring({frame:t-(i++)*1.1,fps:30,config:{damping:15,stiffness:210,mass:.7}});return <span key={k} style={{display:'inline-block',whiteSpace:'pre',opacity:Math.min(1,Math.max(0,s*1.6)),transform:`translateY(${(1-s)*size*.75}px) rotate(${(1-s)*9}deg) scale(${.7+.3*s})`}}>{c}</span>})}</div>};
export const Center:React.FC<{top:number;children:React.ReactNode}>=({top,children})=><div style={{position:'absolute',left:0,right:0,top,display:'flex',flexDirection:'column',alignItems:'center'}}>{children}</div>;
export const Shade:React.FC<{from?:number;o?:number}>=({from=50,o=.7})=><AbsoluteFill style={{background:`linear-gradient(180deg,transparent ${from}%,rgba(8,3,5,${o}) 88%)`}}/>;
export const Finish:React.FC=()=>{const t=useCurrentFrame();const k=Math.floor(t/2);return <>
  <AbsoluteFill style={{background:'radial-gradient(ellipse 85% 70% at 50% 46%,transparent 55%,rgba(5,0,3,.55) 100%)'}}/>
  <AbsoluteFill style={{opacity:.075,mixBlendMode:'overlay',overflow:'hidden'}}><Img src={staticFile('grain.png')} style={{width:1400,height:2300,marginLeft:-300*random(`a${k}`),marginTop:-300*random(`b${k}`)}}/></AbsoluteFill></>};
export const Leak:React.FC<{at:number;n?:number}>=({at,n=26})=>{const t=useCurrentFrame()-f(at)+6;if(t<0||t>n)return null;const p=t/n;return <AbsoluteFill style={{mixBlendMode:'screen',opacity:Math.sin(p*Math.PI)*.75,background:`radial-gradient(circle 760px at ${-20+p*140}% ${25+p*30}%,#ff9a3c,#d4142a55 45%,transparent 72%)`}}/>};
export const Burst:React.FC<{n?:number;c?:string;y?:number}>=({n=26,c=C.gold,y=960})=>{const t=useCurrentFrame();return <AbsoluteFill>{Array.from({length:n},(_,i)=>{const a=random(`q${i}`)*6.283,v=420+random(`v${i}`)*900,p=1-Math.exp(-t/9);return <div key={i} style={{position:'absolute',left:540+Math.cos(a)*v*p,top:y+Math.sin(a)*v*p+t*t*.6,width:8+random(`w${i}`)*14,height:8+random(`w${i}`)*14,background:i%3?c:C.ivory,transform:`rotate(${t*20*random(`r${i}`)}deg)`,opacity:interpolate(t,[4,26],[1,0],cl)}}/>})}</AbsoluteFill>};
