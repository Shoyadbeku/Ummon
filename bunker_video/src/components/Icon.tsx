import React from 'react';
// Minimal line-icon set (original drawings, feather-like style)
const P: Record<string, React.ReactNode> = {
  wifi: <><path d="M5 12.5a10 10 0 0 1 14 0"/><path d="M8.5 16a5 5 0 0 1 7 0"/><path d="M2 9a15 15 0 0 1 20 0"/><circle cx="12" cy="19.5" r="1"/></>,
  bank: <><path d="M3 10l9-6 9 6"/><path d="M5 10v8M9.5 10v8M14.5 10v8M19 10v8"/><path d="M3 20h18"/></>,
  cart: <><circle cx="9" cy="20" r="1.4"/><circle cx="18" cy="20" r="1.4"/><path d="M2 3h3l2.6 12.4a2 2 0 0 0 2 1.6h8.2a2 2 0 0 0 2-1.5L21.5 8H6"/></>,
  alert: <><path d="M10.3 3.9L1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/><path d="M12 9v4"/><circle cx="12" cy="17" r=".6"/></>,
  water: <><path d="M12 2.7l5.7 5.7a8 8 0 1 1-11.4 0z"/></>,
  food: <><path d="M3 11h18"/><path d="M5 11a7 7 0 0 0 14 0"/><path d="M12 4v3M8 5l1 2.5M16 5l-1 2.5"/></>,
  med: <><rect x="3" y="3" width="18" height="18" rx="3"/><path d="M12 7.5v9M7.5 12h9"/></>,
  bolt: <><path d="M13 2L4 14h7l-1 8 9-12h-7z"/></>,
  hands: <><path d="M7 11l3-3 3 2 4-4"/><path d="M3 14l4-4 3 3 3-3 4 4-5 5a2 2 0 0 1-3 0z"/><path d="M17 6l4 4"/></>,
  atom: <><circle cx="12" cy="12" r="1.6"/><ellipse cx="12" cy="12" rx="10" ry="4"/><ellipse cx="12" cy="12" rx="10" ry="4" transform="rotate(60 12 12)"/><ellipse cx="12" cy="12" rx="10" ry="4" transform="rotate(120 12 12)"/></>,
  virus: <><circle cx="12" cy="12" r="5"/><path d="M12 2v5M12 17v5M2 12h5M17 12h5M4.9 4.9l3.5 3.5M15.6 15.6l3.5 3.5M4.9 19.1l3.5-3.5M15.6 8.4l3.5-3.5"/></>,
  chartDown: <><path d="M3 3v18h18"/><path d="M7 8l4 4 3-3 6 7"/><path d="M20 12v4h-4"/></>,
  fire: <><path d="M12 22a7 7 0 0 0 7-7c0-4-3-6-4-9-1 2-2 3-3 3 0-2-1-5-3-7 0 4-4 7-4 13a7 7 0 0 0 7 7z"/></>,
  plane: <><path d="M2 16l20-8-6 12-3-6z"/><path d="M13 14l-4 4"/></>,
  house: <><path d="M3 11l9-7 9 7"/><path d="M5 9.5V20h14V9.5"/><path d="M10 20v-6h4v6"/></>,
  shield: <><path d="M12 2l8 3v6c0 5-3.5 9-8 11-4.5-2-8-6-8-11V5z"/></>,
  bunker: <><path d="M2 20h20"/><path d="M4 20v-6a8 8 0 0 1 16 0v6"/><path d="M9 20v-5h6v5"/></>,
  watch: <><circle cx="12" cy="12" r="6"/><path d="M9 2h6l1 4M9 22h6l1-4M8 2L8 6M12 9v3l2 1"/></>,
  car: <><path d="M3 16v-4l2-5h14l2 5v4z"/><circle cx="7" cy="17" r="2"/><circle cx="17" cy="17" r="2"/></>,
  gold: <><path d="M2 20l3-6h6l3 6z"/><path d="M10 14l3-6h6l3 6"/><path d="M8 14l2-4"/></>,
  road: <><path d="M6 22L10 2M18 22L14 2"/><path d="M12 6v2M12 12v2M12 18v2"/></>,
  hospital: <><path d="M3 21V7l9-4 9 4v14z"/><path d="M12 9v6M9 12h6"/></>,
  field: <><path d="M2 20h20"/><path d="M5 20c0-6 2-9 2-9s2 3 2 9M12 20c0-7 2-11 2-11s2 4 2 11"/></>,
  people: <><circle cx="8" cy="8" r="3"/><circle cx="17" cy="9" r="2.5"/><path d="M2 20c0-3.5 2.7-6 6-6s6 2.5 6 6M14 20c0-2.5 1.5-4.5 3.5-4.5S21 17.5 21 20"/></>,
  ship: <><path d="M3 15l2 5h14l2-5z"/><path d="M6 15V9h12v6M12 9V4"/></>,
  truck: <><path d="M1 6h13v10H1zM14 10h4l3 3v3h-7z"/><circle cx="5" cy="18" r="2"/><circle cx="17" cy="18" r="2"/></>,
  fuel: <><path d="M4 21V5a2 2 0 0 1 2-2h6a2 2 0 0 1 2 2v16z"/><path d="M3 21h12M14 9h2a2 2 0 0 1 2 2v6a1.5 1.5 0 0 0 3 0V8l-3-3"/><path d="M7 8h4"/></>,
  wrench: <><path d="M14.7 6.3a4 4 0 0 0 5 5L22 14l-8 8-2.3-2.3-7.4-7.4A4 4 0 0 0 9.3 2.3z"/></>,
  seed: <><path d="M12 22V12"/><path d="M12 12c0-5 4-8 9-8 0 5-4 8-9 8zM12 14C12 10 9 8 4 8c0 4 3 6 8 6z"/></>,
  lock: <><rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/></>,
  question: <><circle cx="12" cy="12" r="10"/><path d="M9.1 9a3 3 0 0 1 5.8 1c0 2-3 3-3 3"/><circle cx="12" cy="17" r=".6"/></>,
};
export const Icon: React.FC<{name: string; size?: number; color?: string; stroke?: number}> = ({name, size = 96, color = '#fff', stroke = 1.6}) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke={color} strokeWidth={stroke} strokeLinecap="round" strokeLinejoin="round">{P[name]}</svg>
);
