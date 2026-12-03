// 쇼츠 글자층 (투명 배경). 게임 화면 바탕 영상은 ffmpeg로 따로 만들고 마지막에 한 번 겹친다
// → 도트가 두 번 압축되지 않는다. 장면·문구는 props(JSON)로 받는다.
import "@fontsource/noto-serif-kr/700.css";
import "@fontsource/noto-serif-kr/900.css";
import { loadFont } from "@remotion/fonts";
import React, { useEffect, useState } from "react";
import {
  AbsoluteFill,
  Img,
  Sequence,
  continueRender,
  delayRender,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

export type Seg = {
  from: number; // 프레임
  dur: number;
  kicker?: string;
  title?: string[];
  accent?: string;
  badge?: { icon?: string; label: string; sub?: string; at?: number };
  shade?: "top" | "both" | "none";
  end?: { title: string[]; sub: string; note: string; dim?: number };
  titleAt?: number; // 머리말·제목이 들어오는 프레임(게임 글자가 사라진 뒤)
  dim?: number; // 화면 전체를 이만큼 어둡게 (0~1)
  exit?: boolean; // 끝날 때 글자를 빼는지 (다음 장면에 같은 글자가 이어지면 false)
};
export type OverlayProps = { segs: Seg[]; accent: string };

const SERIF = "'Noto Serif KR', serif";
const SANS = "Pretendard, sans-serif";
const INK = "#f4ece3";
const LEFT = 84;

const fontsReady = (() => {
  let p: Promise<void> | null = null;
  return (texts: string) => {
    if (!p) {
      p = (async () => {
        await Promise.all(
          ["SemiBold:600", "Bold:700", "ExtraBold:800"].map((s) => {
            const [n, w] = s.split(":");
            return loadFont({ family: "Pretendard", url: staticFile(`fonts/Pretendard-${n}.woff2`), weight: w });
          }),
        );
        await document.fonts.load(`900 120px ${SERIF}`, texts);
        await document.fonts.load(`700 120px ${SERIF}`, texts);
        await document.fonts.ready;
      })();
    }
    return p;
  };
})();

// 들어올 때 0→1, 나갈 때 1→0 (나가기는 빠르게)
const useInOut = (dur: number, delay = 0, exit = true) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const inn = spring({ frame: f - delay, fps, config: { damping: 200, stiffness: 170, mass: 0.7 } });
  const out = exit ? interpolate(f, [dur - 6, dur], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) : 1;
  return { inn, out, f };
};

const Kicker: React.FC<{ text: string; color: string; dur: number; exit: boolean }> = ({ text, color, dur, exit }) => {
  const { inn, out } = useInOut(dur, 0, exit);
  return (
    <div
      style={{
        position: "absolute",
        left: LEFT,
        top: 214,
        display: "flex",
        alignItems: "center",
        gap: 16,
        opacity: inn * out,
        transform: `translateX(${(1 - inn) * -22}px)`,
        fontFamily: SANS,
        fontWeight: 700,
        fontSize: 40,
        letterSpacing: "0.04em",
        color: "rgba(244,236,227,0.86)",
      }}
    >
      <div style={{ width: 14, height: 14, background: color, transform: `rotate(45deg) scale(${inn})` }} />
      {text}
    </div>
  );
};

// 줄마다 가림막 안에서 글자가 아래에서 올라온다 (글자마다 1.3프레임 늦게)
const Title: React.FC<{ lines: string[]; dur: number; exit: boolean; top?: number; size?: number }> = ({ lines, dur, exit, top = 270, size = 124 }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const out = exit ? interpolate(f, [dur - 6, dur], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) : 1;
  let k = 0;
  return (
    <div style={{ position: "absolute", left: LEFT - 4, top, opacity: out, transform: `translateY(${(1 - out) * -14}px)` }}>
      {lines.map((ln, li) => (
        <div key={li} style={{ overflow: "hidden", height: size * 1.24, marginBottom: 2 }}>
          <div style={{ display: "flex", whiteSpace: "pre" }}>
            {[...ln].map((ch, ci) => {
              const d = 3 + (k++) * 1.3 + li * 3;
              const s = spring({ frame: f - d, fps, config: { damping: 18, stiffness: 140, mass: 0.6 } });
              return (
                <span
                  key={ci}
                  style={{
                    display: "inline-block",
                    fontFamily: SERIF,
                    fontWeight: 900,
                    fontSize: size,
                    lineHeight: 1.2,
                    color: INK,
                    letterSpacing: "-0.01em",
                    transform: `translateY(${(1 - s) * 105}%)`,
                    textShadow: "0 4px 24px rgba(0,0,0,0.55)",
                  }}
                >
                  {ch}
                </span>
              );
            })}
          </div>
        </div>
      ))}
    </div>
  );
};

const Badge: React.FC<{ b: NonNullable<Seg["badge"]>; color: string; dur: number; exit: boolean }> = ({ b, color, dur, exit }) => {
  const { inn, out } = useInOut(dur, 0, exit);
  return (
    <div
      style={{
        position: "absolute",
        left: LEFT,
        top: 1356,
        display: "flex",
        alignItems: "center",
        gap: 22,
        opacity: inn * out,
        transform: `translateX(${(1 - inn) * -26}px)`,
      }}
    >
      {b.icon ? (
        <div style={{ width: 152, height: 152, outline: `2px solid ${color}`, outlineOffset: 4, background: "#1c1316", overflow: "hidden" }}>
          <Img src={staticFile(b.icon)} style={{ width: 152, height: 152, imageRendering: "pixelated", display: "block" }} />
        </div>
      ) : (
        <div style={{ width: 6, height: 74, background: color }} />
      )}
      <div style={{ display: "flex", flexDirection: "column", gap: 6 }}>
        {b.sub ? (
          <div style={{ fontFamily: SANS, fontWeight: 600, fontSize: 32, color: "rgba(244,236,227,0.76)", letterSpacing: "0.03em" }}>{b.sub}</div>
        ) : null}
        <div style={{ fontFamily: SANS, fontWeight: 800, fontSize: 44, color: INK }}>{b.label}</div>
      </div>
    </div>
  );
};

const Shade: React.FC<{ kind: Seg["shade"]; dur: number; exit: boolean }> = ({ kind, dur, exit }) => {
  const { inn, out } = useInOut(dur, 0, exit);
  if (kind === "none") return null;
  const a = inn * out;
  return (
    <AbsoluteFill style={{ opacity: a }}>
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(8,4,6,0.86) 0%, rgba(8,4,6,0.66) 18%, rgba(8,4,6,0.30) 30%, rgba(8,4,6,0) 42%)" }} />
      {kind === "both" ? (
        <AbsoluteFill style={{ background: "linear-gradient(0deg, rgba(8,4,6,0.72) 0%, rgba(8,4,6,0.35) 20%, rgba(8,4,6,0) 32%)" }} />
      ) : null}
    </AbsoluteFill>
  );
};

const Dim: React.FC<{ a: number; dur: number; exit: boolean }> = ({ a, dur, exit }) => {
  const f = useCurrentFrame();
  const inn = interpolate(f, [0, 5], [0, 1], { extrapolateRight: "clamp" });
  const out = exit ? interpolate(f, [dur - 8, dur], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) : 1;
  return <AbsoluteFill style={{ background: `rgba(8,4,6,${a * inn * out})` }} />;
};

const EndCard: React.FC<{ e: NonNullable<Seg["end"]>; color: string; dur: number }> = ({ e, color, dur }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const dim = interpolate(f, [0, 14], [0, e.dim ?? 0.82], { extrapolateRight: "clamp" });
  const s2 = spring({ frame: f - 22, fps, config: { damping: 200, stiffness: 120 } });
  const s3 = spring({ frame: f - 30, fps, config: { damping: 200, stiffness: 120 } });
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ background: `rgba(8,4,6,${dim})` }} />
      <Sequence from={6} layout="none">
        <Kicker text={e.note} color={color} dur={dur} exit={false} />
      </Sequence>
      <Sequence from={8} layout="none">
        <Title lines={e.title} dur={dur} exit={false} top={760} size={150} />
      </Sequence>
      <div
        style={{
          position: "absolute",
          left: LEFT,
          top: 760 + 150 * 1.24 * e.title.length + 26,
          opacity: s2,
          transform: `translateY(${(1 - s2) * 14}px)`,
          fontFamily: SANS,
          fontWeight: 600,
          fontSize: 34,
          letterSpacing: "0.22em",
          color: "rgba(244,236,227,0.72)",
        }}
      >
        {e.sub}
      </div>
      <div style={{ position: "absolute", left: LEFT, top: 760 - 40, width: interpolate(s3, [0, 1], [0, 120]), height: 4, background: color }} />
    </AbsoluteFill>
  );
};

export const Overlay: React.FC<OverlayProps> = ({ segs, accent }) => {
  const [handle] = useState(() => delayRender("fonts"));
  useEffect(() => {
    const texts = segs.map((s) => [s.kicker, ...(s.title ?? []), s.badge?.label, s.badge?.sub, ...(s.end?.title ?? []), s.end?.sub, s.end?.note].join("")).join("");
    fontsReady(texts).then(() => continueRender(handle));
  }, [handle, segs]);
  return (
    <AbsoluteFill style={{ backgroundColor: "transparent" }}>
      {segs.map((s, i) => {
        const c = s.accent ?? accent;
        const exit = s.exit !== false;
        return (
          <Sequence key={i} from={s.from} durationInFrames={s.dur} layout="none">
            {s.end ? (
              <EndCard e={s.end} color={c} dur={s.dur} />
            ) : (
              <>
                {s.dim ? <Dim a={s.dim} dur={s.dur} exit={exit} /> : null}
                <Shade kind={s.shade ?? (s.badge ? "both" : "top")} dur={s.dur} exit={exit} />
                <Sequence from={s.titleAt ?? 0} layout="none">
                  {s.kicker ? <Kicker text={s.kicker} color={c} dur={s.dur - (s.titleAt ?? 0)} exit={exit} /> : null}
                  {s.title ? <Title lines={s.title} dur={s.dur - (s.titleAt ?? 0)} exit={exit} /> : null}
                </Sequence>
                {s.badge ? (
                  <Sequence from={s.badge.at ?? 0} layout="none">
                    <Badge b={s.badge} color={c} dur={s.dur - (s.badge.at ?? 0)} exit={exit} />
                  </Sequence>
                ) : null}
              </>
            )}
          </Sequence>
        );
      })}
    </AbsoluteFill>
  );
};
