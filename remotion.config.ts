import {Config} from '@remotion/cli/config';

// Statik fayllar (personajlar, modellar, audio) `assets/` papkasidan olinadi:
// kodda staticFile('characters/01_oddiy_erkak.png') deb chaqiriladi.
Config.setPublicDir('./assets');
Config.setEntryPoint('./src/index.ts');
Config.setOverwriteOutput(true);
Config.setVideoImageFormat('jpeg');
Config.setJpegQuality(92);
// WebGL renderer. GPU bo'lmagan serverda REMOTION_GL=swangle qiling.
Config.setChromiumOpenGlRenderer(
  (process.env.REMOTION_GL as 'angle' | 'swangle' | 'egl' | 'swiftshader' | 'vulkan' | undefined) ?? 'angle',
);
