import type {SceneConfig} from '../../src/lib/types';

// Namuna sahna: tizim ishlashini tekshirish uchun (10 soniya).
// Erkak paydo bo'ladi va gapiradi, o'g'ri yurib keladi, erkak hayratlanadi.
const scene: SceneConfig = {
  id: 'demo',
  durationSec: 10,
  environment: {
    sky: '#bcd7ee',
    floorColor: '#cdb894',
    wallColor: '#e9dcc4',
    // Realistik yorug'lik/aks uchun HDRI (npm run fetch-model -- --hdri "studio")
    hdri: 'models/brown_photostudio_02_1k.hdr',
  },
  // npm run fetch-model -- "wooden table" --name stol  (va h.k.)
  props: [
    {src: 'models/stol.glb', position: [-2.6, 0, -1.6], rotation: [0, 20, 0], height: 1.1},
    {src: 'models/stul.glb', position: [2.9, 0, -2.4], rotation: [0, -25, 0], height: 1.4},
    {src: 'models/gul.glb', position: [-3.6, 0, -3.2], height: 1.5},
  ],
  characters: [
    {
      id: 'ali',
      character: 'erkak',
      position: [-0.9, 0],
      timeline: [
        {at: 0.1, action: 'popIn'},
        {at: 1.0, action: 'talk'},
        {at: 3.6, action: 'idle'},
        {at: 5.0, action: 'shock'},
        {at: 6.2, action: 'talk'},
        {at: 8.0, action: 'walk', to: [-3.8, 0.6], duration: 1.6},
      ],
    },
    {
      id: 'ogri',
      character: 'ogri',
      position: [4.5, -0.6],
      facing: 'left',
      timeline: [
        {at: 0, action: 'idle'},
        {at: 2.2, action: 'walk', to: [1.0, 0], duration: 2.2},
        {at: 4.6, action: 'talk'},
        {at: 6.2, action: 'idle'},
        {at: 8.3, action: 'shock'},
        {at: 9.0, action: 'talk'},
      ],
    },
  ],
  // Har 1.5–2.5 s da yangi rakurs, har biri ichida silliq harakat.
  camera: [
    {type: 'zoom', duration: 2.0, target: [-0.9, 1.4, 0], fromDist: 6.5, toDist: 4.2, angle: 12},
    {type: 'pan', duration: 2.2, fromTarget: [3.5, 1.3, -0.4], toTarget: [1.5, 1.3, -0.1], dist: 5.5, angle: -15},
    {type: 'orbit', duration: 1.8, target: [0, 1.3, 0], dist: 5.4, fromAngle: -28, toAngle: 4},
    {type: 'zoom', duration: 2.0, target: [-0.9, 1.6, 0], fromDist: 4.5, toDist: 2.9, angle: 20},
    {type: 'pan', duration: 2.0, fromTarget: [0.8, 1.3, 0], toTarget: [-3.7, 1.3, 0.6], dist: 5.5, angle: 12},
  ],
  subtitles: [
    {text: 'Salom! Bugun sizga qiziq voqea aytaman', start: 1.0, end: 3.5},
    {text: 'Kim kelyapti?', start: 3.6, end: 4.9},
    {text: 'Voy! Bu o‘g‘ri-ku!', start: 5.0, end: 6.2},
    {text: 'Qochdik tezroq!', start: 6.3, end: 7.8},
    {text: 'Hey, to‘xta! Qayoqqa?', start: 8.2, end: 9.8},
  ],
  depthOfField: 2.5,
  previewAt: [0.6, 3.0, 5.4, 8.8],
};

export default scene;
