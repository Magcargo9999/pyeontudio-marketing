import { Composition } from "remotion";
import { Overlay, OverlayProps } from "./Overlay";
import { ParOverlay, ParProps } from "./ParOverlay";
import { MobOverlay, MobProps } from "./MobOverlay";
import ep01 from "./ep01.json";
import ep02 from "./ep02.json";
import mob01 from "./mob01.json";
import ep02b from "./ep02b.json";
import ep03 from "./ep03.json";
import ep04 from "./ep04.json";
import dev1 from "./dev1.json";
import { SoundOverlay, SoundProps } from "./SoundOverlay";
import { NovelOverlay, NovelProps } from "./NovelOverlay";
import { NovelCover, NovelCoverProps } from "./NovelCover";
import { ShockCover, ShockCoverProps } from "./ShockCover";
import { BuildOverlay, BuildProps } from "./BuildOverlay";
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
      <Composition id="Ep02bOverlay" component={BuildOverlay} width={1080} height={1920} fps={30}
        durationInFrames={(ep02b as { total: number }).total} defaultProps={ep02b as unknown as BuildProps} />
      <Composition id="Ep03Overlay" component={NovelOverlay} width={1080} height={1920} fps={30}
        durationInFrames={(ep03 as { total: number }).total} defaultProps={ep03 as unknown as NovelProps} />
      <Composition id="Ep04Overlay" component={NovelOverlay} width={1080} height={1920} fps={30}
        durationInFrames={(ep04 as { total: number }).total} defaultProps={ep04 as unknown as NovelProps} />
      <Composition id="Dev1Overlay" component={SoundOverlay} width={1080} height={1920} fps={30}
        durationInFrames={(dev1 as { total: number }).total} defaultProps={dev1 as unknown as SoundProps} />
      <Composition id="Ep02Cover" component={Cover} width={1080} height={1920} fps={30} durationInFrames={1}
        defaultProps={{ top: "ep02/top.png", bottom: "ep02/bottom.png", topTag: "불길 오라", bottomTag: "지옥의 심장 (체력 +16)",
          lines: [{ text: "체력 올렸는데" }, { text: "먼저 죽음", color: "#ff4d5e" }] } as CoverProps} />
      <Composition id="Ep02bCover" component={Cover} width={1080} height={1920} fps={30} durationInFrames={1}
        defaultProps={{ top: "ep02b/top.png", bottom: "ep02b/bottom.png", topTag: "공격 카드만 · 처치 69", bottomTag: "생존 카드만 · 처치 0", badTop: true,
          lines: [{ text: "69마리 잡고" }, { text: "먼저 죽음", color: "#ff4d5e" }] } as CoverProps} />
      <Composition id="Ep03Cover" component={NovelCover} width={1080} height={1920} fps={30} durationInFrames={1}
        defaultProps={{ bg: "ep03_cover_bg.png", wolf: "ep03_wolf.png", badge: "1화", bossTag: "지하 1층 마왕 시점",
          title: ["지하 1층 마왕인데", "신입 먹이가", "칼을 돌린다"], hot: 2, tags: ["#보스시점", "#회귀아님", "#퇴사각"], wolfTag: "신입 (Lv.1)" } as NovelCoverProps} />
      <Composition id="Ep04Cover" component={ShockCover} width={1080} height={1920} fps={30} durationInFrames={1}
        defaultProps={{ face: "ep04_face.png", wolf: "ep04_wolf.png", badge: "2화", bossTag: "지하 1층 마왕 시점",
          title: ["지난번 그 먹이가", "Lv.30 찍고 옴"], hot: 1, tags: ["#마왕시점", "#복수전", "#인수인계"], wolfTag: "지난번 그 신입" } as ShockCoverProps} />
      {/* 연재 틀(core/shorts/novel.py): 대본 파일에서 만든 props를 --props로 넘긴다 */}
      <Composition id="Novel" component={NovelOverlay} width={1080} height={1920} fps={30}
        durationInFrames={(ep04 as { total: number }).total} defaultProps={ep04 as unknown as NovelProps}
        calculateMetadata={({ props }) => ({ durationInFrames: (props as unknown as { total: number }).total })} />
      <Composition id="CoverNovel" component={NovelCover} width={1080} height={1920} fps={30} durationInFrames={1}
        defaultProps={{ bg: "ep03_cover_bg.png", wolf: "ep03_wolf.png", badge: "1화", bossTag: "", title: [""], hot: 0, tags: [], wolfTag: "" } as NovelCoverProps} />
      <Composition id="CoverShock" component={ShockCover} width={1080} height={1920} fps={30} durationInFrames={1}
        defaultProps={{ face: "ep04_face.png", wolf: "ep04_wolf.png", badge: "2화", bossTag: "", title: [""], hot: 0, tags: [], wolfTag: "" } as ShockCoverProps} />
    </>
  );
};
