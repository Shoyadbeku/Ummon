import React from "react";
import {AbsoluteFill,Audio,staticFile} from 'remotion';
import {C,Enter,Film,S} from './lib';
import {Birth,Family,Hook,Love,MapS,Name,Tv,Years} from './scenesA';
import {Art,Ask,Balance,Deputy,Fate,License,Minister,Navo,Rivals,Rough,Salary,Timeline,Yulduz} from './scenesB';
type T='whipL'|'whipR'|'whipU'|'zoom'|'flash'|'none';
/** [komponent, boshlanish, tugash, kirish o'tishi] */
export const SCENES:[React.FC,number,number,T][]=[
 [Hook,0,3.35,'none'],[Years,3.35,7.75,'whipU'],[Name,7.75,9.3,'whipL'],[Birth,9.3,12.15,'whipU'],[MapS,12.15,15.6,'zoom'],[Family,15.6,17.5,'whipR'],[Love,17.5,21.55,'flash'],
 [Tv,21.55,25.55,'none'],[Timeline,25.55,29,'whipL'],[Navo,29,33.85,'flash'],[Rough,33.85,36.27,'none'],[License,36.27,42.35,'whipR'],[Fate,42.35,45.3,'none'],[Deputy,45.3,48.7,'flash'],
 [Salary,48.7,55.18,'whipL'],[Art,55.18,60.9,'zoom'],[Balance,60.9,65.35,'whipU'],[Minister,65.35,69.05,'zoom'],[Rivals,69.05,72.37,'whipR'],[Yulduz,72.37,79.5,'flash'],[Ask,79.5,84.44,'zoom']];
export const Video=()=><AbsoluteFill style={{background:C.ink}}>
  {SCENES.map(([X,a,b,ty],i)=>{const nx=SCENES[i+1];return <S key={i} a={a} b={nx&&nx[3].startsWith('whip')?b+.25:b}><Enter at={a} type={ty}><X/></Enter></S>;})}
  <Film leaks={SCENES.slice(1).filter((_,i)=>i%2===0).map(s=>s[1])}/><Audio src={staticFile('audio/mix.wav')}/></AbsoluteFill>;
