import React from "react";
import { Composition } from "remotion";
import { Documentary } from "./Documentary";
import timeline from "./data/timeline.json";

export const FPS = 30;
export const Root: React.FC = () => (
  <Composition
    id="Documentary"
    component={Documentary}
    durationInFrames={Math.ceil((timeline as { duration: number }).duration * FPS)}
    fps={FPS}
    width={1920}
    height={1080}
  />
);
