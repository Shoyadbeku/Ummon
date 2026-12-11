import { Composition } from "remotion";
import { ZohidUmmon } from "./ZohidUmmon";
import { FPS, TOTAL_FRAMES } from "./timing";

export const RemotionRoot: React.FC = () => (
  <Composition
    id="ZohidUmmon"
    component={ZohidUmmon}
    durationInFrames={TOTAL_FRAMES}
    fps={FPS}
    width={1080}
    height={1920}
  />
);
