import React from 'react';
// Minimal line icons (original drawings)
const P: Record<string, React.ReactNode> = {
  hotel: <><path d="M3 21V4h11v17M14 10h7v11M2 21h20"/><path d="M6.5 8h1M10 8h1M6.5 12h1M10 12h1M17 14h1.5M17 17.5h1.5"/><path d="M7 21v-4h3v4"/></>,
  food: <><path d="M6 2v7a2.5 2.5 0 0 0 5 0V2M8.5 2v20"/><path d="M17 22v-8h-2V7c0-3 1.5-5 3-5v20z"/></>,
  tissue: <><circle cx="8" cy="8" r="4.5"/><circle cx="16.5" cy="9.5" r="3.8"/><circle cx="11" cy="16.5" r="4.5"/><circle cx="8" cy="8" r="1"/><circle cx="16.5" cy="9.5" r="1"/><circle cx="11" cy="16.5" r="1"/><path d="M17 15l4 5M21 15l-4 5"/></>,
  clot: <><path d="M12 2.7l5.7 6.3a8 8 0 1 1-11.4 0z"/><path d="M8.5 14h2l1.5-2.5 1.5 5 1.2-2.5h1.3"/></>,
  bleed: <><path d="M9 3l4 4.6a5.4 5.4 0 1 1-8 0z"/><path d="M18 11l2.4 2.9a3.2 3.2 0 1 1-4.8 0z"/><path d="M4 21h15"/></>,
  mouse: <><path d="M3 16c0-5 4-8 9-8 4 0 6 2.5 8.5 6.2.8 1.2 0 2.8-1.5 2.8H6"/><circle cx="12.5" cy="7" r="2.6"/><circle cx="16.7" cy="12.6" r=".5"/><path d="M3 16c-2 0-2 3 0 3h6"/></>,
  play: <><rect x="2" y="5" width="20" height="14" rx="3"/><path d="M10 9l5 3-5 3z"/></>,
  bell: <><path d="M6 9a6 6 0 0 1 12 0c0 6 2.5 7 2.5 8h-17C3.500 16 6 15 6 9z"/><path d="M10 20.500a2.200 2.200 0 0 0 4 0"/></>,
  chat: <><path d="M21 11.500a8 8 0 0 1-8.500 7.500L6 21.500 7 17.500a7.500 7.500 0 0 1-3-6A8.200 8.200 0 0 1 12.500 4 8.200 8.200 0 0 1 21 11.500z"/><path d="M8.500 10.500h8M8.500 13.500h5"/></>,
  light: <><path d="M9 9l-2 12h10L15 9zM8 9h8M9.500 9V5.500h5V9M12 3v2.500"/><path d="M5 5l-3-1M5 7.500H2M19 5l3-1M19 7.500h3"/><path d="M8.200 14h7.600"/></>,
  gear: <><circle cx="12" cy="12" r="3.200"/><path d="M12 2.500v3M12 18.500v3M2.500 12h3M18.500 12h3M5.300 5.300l2.100 2.100M16.600 16.600l2.100 2.100M5.300 18.700l2.100-2.100M16.600 7.400l2.100-2.100"/><circle cx="12" cy="12" r="6.500"/></>,
  leave: <><circle cx="9" cy="6" r="2.800"/><path d="M4 21v-4.500a5 5 0 0 1 8-4"/><path d="M13 17h8M18 13.500l3.500 3.500-3.500 3.500"/></>,
  snake: <><path d="M4 19h9a3.500 3.500 0 0 0 0-7H9a3.500 3.500 0 0 1 0-7h7"/><path d="M16 3.500h2.500a2.500 2.500 0 0 1 0 5H16z"/><path d="M21 6h2"/></>,
};
export const Icon: React.FC<{name: string; size?: number; color?: string; stroke?: number}> = ({name, size = 96, color = '#fff', stroke = 1.5}) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke={color} strokeWidth={stroke} strokeLinecap="round" strokeLinejoin="round">{P[name]}</svg>
);
