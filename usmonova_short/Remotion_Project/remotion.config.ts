import {Config} from '@remotion/cli/config';
Config.setVideoImageFormat('jpeg');
Config.setJpegQuality(94);
Config.setBrowserExecutable('/opt/pw-browsers/chromium_headless_shell');
Config.setChromiumMultiProcessOnLinux(true);
Config.setOverwriteOutput(true);
