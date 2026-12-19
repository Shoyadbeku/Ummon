import React from 'react';
import {FONT_CSS} from './fontcss';

/** Inline @font-face rules (base64) — fonts are available synchronously in every render tab. */
export const Fonts: React.FC = () => <style dangerouslySetInnerHTML={{__html: FONT_CSS}} />;
