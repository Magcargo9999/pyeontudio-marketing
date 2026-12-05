// 잡몹의 하루 — 글자층(투명). 담담한 다큐·브이로그 느낌: 왼쪽 위 시각 도장(고정폭), 아래쪽 짧은 자막(고운돋움),
// 처음 몇 초 따라갈 잡몹 위에 작은 표시. 끝 화면은 게임 이름(함렛).
import "@fontsource/gowun-dodum/400.css";
import "@fontsource/ibm-plex-mono/500.css";
import "@fontsource/hahmlet/900.css";
import React, { useEffect, useState } from "react";
import { AbsoluteFill, continueRender, delayRender, interpolate, useCurrentFrame } from "remotion";

export type MobProps = {
  total: number;
  stamps: { from: number; text: string }[];
  caps: { from: number; dur: number; text: string }[];
  marker: { until: number; path: [number, number][] };
  end: { from: number; title: string[]; sub: string };
};

const DODUM = "'Gowun Dodum', sans-serif";
const MONO = "'IBM Plex Mono', monospace";
const SERIF = "Hahmlet, serif";
const INK = "#f6efe6";
const SHADOW = "0 2px 0 rgba(0,0,0,.55), 0 0 18px rgba(0,0,0,.75), 0 0 4px rgba(0,0,0,.9)";

const useFonts = (texts: string) => {
  const [h] = useState(() => delayRender("fonts"));
  useEffect(() => {
    (async () => {
      await document.fonts.load(`400 60px ${DODUM}`, texts);
      await document.fonts.load(`500 34px ${MONO}`, "0123456789:");
      await document.fonts.load(`500 34px ${DODUM}`, texts);
      await document.fonts.load(`900 120px ${SERIF}`, texts);
      await document.fonts.ready;
      continueRender(h);
    })();
  }, [h, texts]);
};

const fade = (f: number, from: number, dur: number, inN = 8, outN = 8) =>
  interpolate(f, [from, from + inN, from + dur - outN, from + dur], [0, 1, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

export const MobOverlay: React.FC<MobProps> = ({ stamps, caps, marker, end }) => {
  const f = useCurrentFrame();
  useFonts(caps.map((c) => c.text).join("") + stamps.map((s) => s.text).join("") + end.title.join("") + end.sub);
  const st = [...stamps].reverse().find((s) => f >= s.from);
  const stOp = f < end.from ? 1 : interpolate(f, [end.from, end.from + 6], [1, 0], { extrapolateRight: "clamp" });
  const p = marker.path[Math.min(f, marker.path.length - 1)];
  const mOp = f < marker.until ? interpolate(f, [0, 70, 90, marker.until - 8, marker.until], [1, 1, 0.7, 0.7, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) : 0;
  const bob = Math.sin(f / 5) * 5;
  const endOp = interpolate(f, [end.from, end.from + 10], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <AbsoluteFill>
      {st && (
        <div style={{ position: "absolute", left: 70, top: 300, opacity: stOp, fontFamily: MONO, fontWeight: 500, fontSize: 34, color: INK, letterSpacing: 1, textShadow: SHADOW, display: "flex", alignItems: "center", gap: 14 }}>
          <span style={{ width: 12, height: 12, borderRadius: 6, background: "#e0384c", boxShadow: "0 0 8px rgba(224,56,76,.8)", opacity: Math.floor(f / 15) % 2 ? 0.35 : 1 }} />
          <span style={{ fontFamily: DODUM, fontSize: 34 }}>{st.text.split("|")[0]}</span>
          <span>{st.text.split("|")[1]}</span>
        </div>
      )}
      {mOp > 0 && p && (
        <div style={{ position: "absolute", left: p[0] - 17, top: p[1] - 150 + bob, opacity: mOp, width: 0, height: 0, borderLeft: "17px solid transparent", borderRight: "17px solid transparent", borderTop: `24px solid ${INK}`, filter: "drop-shadow(0 2px 3px rgba(0,0,0,.8))" }} />
      )}
      {caps.map((c, i) => {
        const o = c.from === 0 ? interpolate(f, [c.dur - 8, c.dur], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) : fade(f, c.from, c.dur);
        if (o <= 0) return null;
        const y = interpolate(o, [0, 1], [10, 0]);
        return (
          <div key={i} style={{ position: "absolute", left: 60, right: 60, top: 1150 + y, textAlign: "center", opacity: o, fontFamily: DODUM, fontSize: 60, color: INK, textShadow: SHADOW, letterSpacing: -0.5 }}>
            {c.text}
          </div>
        );
      })}
      {endOp > 0 && (
        <AbsoluteFill style={{ background: `rgba(8,4,10,${0.78 * endOp})` }}>
          <div style={{ position: "absolute", left: 0, right: 0, top: 760, textAlign: "center", opacity: endOp }}>
            {end.title.map((t, i) => (
              <div key={i} style={{ fontFamily: SERIF, fontWeight: 900, fontSize: 132, lineHeight: 1.12, color: INK, transform: `translateY(${interpolate(f, [end.from + i * 4, end.from + 14 + i * 4], [24, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })}px)` }}>{t}</div>
            ))}
            <div style={{ marginTop: 44, fontFamily: DODUM, fontSize: 44, color: "#d9cfc4", opacity: interpolate(f, [end.from + 12, end.from + 22], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) }}>{end.sub}</div>
          </div>
        </AbsoluteFill>
      )}
    </AbsoluteFill>
  );
};
