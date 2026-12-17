import { Config } from "@remotion/cli/config";
Config.setVideoImageFormat("jpeg");
Config.setJpegQuality(92);
Config.setConcurrency(4);
Config.setOffthreadVideoCacheSizeInBytes(2 * 1024 * 1024 * 1024);
