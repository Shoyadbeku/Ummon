import React,{useMemo} from 'react'; import {ThreeCanvas} from '@remotion/three'; import * as THREE from 'three'; import {Easing,interpolate,random,spring,useCurrentFrame} from 'remotion'; import {cl,f} from './ui';
// X-ray (fresnel) shader over procedural vertebrae
const xray=(c:string,g=1)=>new THREE.ShaderMaterial({transparent:true,depthWrite:false,side:THREE.DoubleSide,blending:THREE.AdditiveBlending,uniforms:{c:{value:new THREE.Color(c)},g:{value:g}},
 vertexShader:'varying vec3 n;varying vec3 v;varying vec3 o;void main(){o=position;vec4 p=modelViewMatrix*vec4(position,1.);n=normalize(normalMatrix*normal);v=normalize(-p.xyz);gl_Position=projectionMatrix*p;}',
 fragmentShader:'uniform vec3 c;uniform float g;varying vec3 n;varying vec3 v;varying vec3 o;void main(){float r=1.-abs(dot(normalize(n),v));float t=.92+.08*sin(o.x*31.+o.y*43.)*sin(o.z*37.);gl_FragColor=vec4(c*t,(.10+.95*pow(r,1.9))*g);}'});
const bodyG=(()=>{const p=[];for(let i=0;i<=16;i++){const u=i/16,y=u-.5;p.push(new THREE.Vector2(.78-.13*Math.cos(y*Math.PI)**1.2+(i===0||i===16?-.12:0),y*.82))}p.unshift(new THREE.Vector2(0,-.41));p.push(new THREE.Vector2(0,.41));return new THREE.LatheGeometry(p,40)})();
const discG=new THREE.CylinderGeometry(.7,.7,.2,36); const cap=(r:number,l:number)=>new THREE.CapsuleGeometry(r,l,8,16); const trG=cap(.13,.75),spG=cap(.15,.8),arG=cap(.17,.34),laG=new THREE.TorusGeometry(.36,.13,12,28);
const Vert:React.FC<{m:THREE.Material;crack?:number}>=({m,crack=0})=><group>
  {crack>0?[1,-1].map(k=><group key={k} position={[k*crack*.13,k*crack*.05,0]} rotation={[0,0,-k*crack*.11]}><mesh geometry={bodyG} material={m} scale={[.985,1,.8]}/></group>):<mesh geometry={bodyG} material={m} scale={[1,1,.8]}/>}
  <mesh geometry={laG} material={m} position={[0,0,-.85]} rotation={[1.35,0,0]}/>
  {[1,-1].map(k=><group key={k}><mesh geometry={trG} material={m} position={[k*.88,.05,-.85]} rotation={[0,k*.35,1.45*k]}/><mesh geometry={arG} material={m} position={[k*.42,.3,-1]} rotation={[.25,0,k*.2]}/></group>)}
  <mesh geometry={spG} material={m} position={[0,-.2,-1.5]} rotation={[1.15,0,0]}/></group>;
export const Spine:React.FC<{mode:'crack'|'rods';hit:number}>=({mode,hit})=>{
  const t=useCurrentFrame(); const h=f(hit); const blue=useMemo(()=>xray('#58b7ff',.95),[]),red=useMemo(()=>xray('#ff2a3a',1.5),[]),disc=useMemo(()=>xray('#2f6db5',.55),[]);
  const steel=useMemo(()=>new THREE.MeshStandardMaterial({color:'#dfe7f0',metalness:.55,roughness:.28}),[]);
  const ck=mode==='crack'?spring({frame:t-h,fps:30,config:{damping:7,stiffness:260,mass:.6}}):.55;
  const z=mode==='crack'?interpolate(t,[0,h-4,h+6,h+40],[12.5,9.2,5.6,5.2],{...cl,easing:Easing.inOut(Easing.cubic)}):interpolate(t,[0,95],[9.6,8.3],cl);
  const ry=mode==='crack'?interpolate(t,[0,h+40],[-2.2,.38],{...cl,easing:Easing.out(Easing.cubic)}):interpolate(t,[0,100],[2.5,3.55],cl);
  const j=t>=h&&t<h+10?(random(`j${t}`)-.5)*.16*Math.exp(-(t-h)/4):0;
  return <ThreeCanvas width={1080} height={1920} camera={{fov:44,position:[0,0,z]}} gl={{antialias:true}}>
    <Cam z={z} x={j}/><ambientLight intensity={1.1}/><directionalLight position={[4,6,8]} intensity={3.2}/><directionalLight position={[-6,-2,5]} intensity={1.6} color="#8ec9ff"/>
    <group rotation={[.1,ry,0]}>{Array.from({length:11},(_,i)=>{const k=i-5,y=-k*1.16,zz=.28*Math.sin(k*.55),s=1+k*.03;const bad=k===0;return <group key={i} position={[0,y,zz]} rotation={[.16*Math.cos(k*.55),0,0]} scale={s}><Vert m={bad&&(mode==='rods'||t>=h)?red:blue} crack={bad?Math.max(0,ck):0}/><mesh geometry={discG} material={disc} position={[0,-.58,0]} scale={[1,1,.8]}/></group>})}
    {mode==='rods'&&[1,-1].map(k=>{const p=spring({frame:t-h-(k>0?0:7),fps:30,config:{damping:16,stiffness:90}});return <group key={k}><mesh material={steel} position={[k*.55,(1-p)*9,-1.5]}><cylinderGeometry args={[.1,.1,4.3,20]}/></mesh>
      {[1.16,-1.16].map((y,i)=>{const q=interpolate(t,[h+16+i*5+(k>0?0:2.5),h+24+i*5+(k>0?0:2.5)],[0,1],{...cl,easing:Easing.out(Easing.cubic)});return <group key={i} position={[k*.55,y,-1.62-(1-q)*1.5]} rotation={[Math.PI/2,0,0]}><group rotation={[0,(1-q)*14,0]}><mesh material={steel}><cylinderGeometry args={[.21,.21,.24,6]}/></mesh><mesh material={steel} position={[0,.75,0]}><cylinderGeometry args={[.08,.03,1.4,10]}/></mesh></group></group>})}</group>})}</group></ThreeCanvas>};
import {useThree} from '@react-three/fiber';
const Cam:React.FC<{z:number;x:number}>=({z,x})=>{const c=useThree(s=>s.camera);c.position.set(x,x*.6,z);c.lookAt(x,x*.6,0);c.updateProjectionMatrix();return null};
