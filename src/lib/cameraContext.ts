import {createContext, useContext} from 'react';
import type {CameraPose} from './camera';

/** Joriy kadrdagi kamera holati — personajlar kameraga qarab burilishi (billboard) uchun. */
export const CameraPoseContext = createContext<CameraPose | null>(null);
export const useCameraPose = () => useContext(CameraPoseContext);
