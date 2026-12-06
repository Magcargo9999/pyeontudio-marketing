import { Composition } from "remotion";
import { Overlay, OverlayProps } from "./Overlay";
import { ParOverlay, ParProps } from "./ParOverlay";
import { MobOverlay, MobProps } from "./MobOverlay";
import ep01 from "./ep01.json";
import ep02 from "./ep02.json";
import mob01 from "./mob01.json";
import { Cover, CoverProps } from "./Cover";

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition id="Ep01Overlay" component={Overlay} width={1080} height={1920} fps={30}
        durationInFrames={(ep01 as { total: number }).total} defaultProps={ep01 as unknown as OverlayProps} />
      <Composition id="Ep02Overlay" component={ParOverlay} width={1080} height={1920} fps={30}
        durationInFrames={(ep02 as { total: number }).total} defaultProps={ep02 as unknown as ParProps} />
      <Composition id="Mob01Overlay" component={MobOverlay} width={1080} height={1920} fps={30}
        durationInFrames={(mob01 as { total: number }).total} defaultProps={mob01 as unknown as MobProps} />
      <Composition id="Ep02Cover" component={Cover} width={1080} height={1920} fps={30} durationInFrames={1}
        defaultProps={{ top: "ep02/top.png", bottom: "ep02/bottom.png", topTag: "불길 오라", bottomTag: "지옥의 심장 (체력 +16)",
          lines: [{ text: "체력 올렸는데" }, { text: "먼저 죽음", color: "#ff4d5e" }] } as CoverProps} />
    </>
  );
};
