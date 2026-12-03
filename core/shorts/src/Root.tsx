import { Composition } from "remotion";
import { Overlay, OverlayProps } from "./Overlay";
import ep01 from "./ep01.json";

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="Ep01Overlay"
        component={Overlay}
        width={1080}
        height={1920}
        fps={30}
        durationInFrames={(ep01 as { total: number }).total}
        defaultProps={ep01 as unknown as OverlayProps}
      />
    </>
  );
};
