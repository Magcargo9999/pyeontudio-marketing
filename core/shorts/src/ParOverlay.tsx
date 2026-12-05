// 평행세계(위·아래 비교) — 글자층(투명). 1편과 같은 집(IBM Plex Sans KR 본문 · 함렛 제목).
// 위 판/아래 판 이름표, 가운데 이음 띠(짧은 한 줄), 아래 판이 쓰러지면 붉은 표시, 끝 화면.
import "@fontsource/hahmlet/900.css";
import "@fontsource/ibm-plex-sans-kr/500.css";
import "@fontsource/ibm-plex-sans-kr/600.css";
import "@fontsource/ibm-plex-sans-kr/700.css";
import React, { useEffect, useState } from "react";
import { AbsoluteFill, continueRender, delayRender, interpolate, useCurrentFrame } from "remotion";

type Tag = { text: string; sub?: string; tone?: "base" | "good" | "bad" };
export type ParProps = {
  total: number;
  accent: string;
  tags: { from: number; dur: number; top?: Tag; bottom?: Tag }[];
  bands: { from: number; dur: number; text: string; sub?: string }[];
  cuts: { at: number; text: string }[]; // 시간 건너뜀 표시 (+20초 등)
  picks?: { from: number; dur: number; boxes: [number, number, number, number][] }[]; // 고른 카드 테두리 [x,y,w,h]
  end: { from: number; title: string[]; sub: string };
};

const SERIF = "Hahmlet, serif";
const SANS = "'IBM Plex Sans KR', sans-serif";
const INK = "#f4ece3";
const TONE = { base: "rgba(12,8,14,.72)", good: "rgba(12,8,14,.72)", bad: "rgba(150,22,40,.86)" };
const DOT = { base: "#cfc6bd", good: "#7fd89a", bad: "#ffd4d9" };

const useFonts = (texts: string) => {
  const [h] = useState(() => delayRender("fonts"));
  useEffect(() => {
    (async () => {
      for (const w of [500, 600, 700]) await document.fonts.load(`${w} 40px ${SANS}`, texts);
      await document.fonts.load(`900 120px ${SERIF}`, texts);
      await document.fonts.ready;
      continueRender(h);
    })();
  }, [h, texts]);
};
const win = (f: number, from: number, dur: number, n = 7) =>
  interpolate(f, [from, from + n, from + dur - n, from + dur], [0, 1, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

const Pill: React.FC<{ t: Tag; top: number; o: number }> = ({ t, top, o }) => (
  <div style={{ position: "absolute", left: 56, top, opacity: o, transform: `translateX(${(1 - o) * -16}px)`, display: "flex", alignItems: "center", gap: 14, padding: "12px 22px 12px 18px", borderRadius: 14, background: TONE[t.tone || "base"], backdropFilter: "blur(2px)" }}>
    <span style={{ width: 12, height: 12, borderRadius: 6, background: DOT[t.tone || "base"] }} />
    <span style={{ fontFamily: SANS, fontWeight: 700, fontSize: 40, color: INK, letterSpacing: -0.5 }}>{t.text}</span>
    {t.sub && <span style={{ fontFamily: SANS, fontWeight: 500, fontSize: 32, color: "#d8cec4" }}>{t.sub}</span>}
  </div>
);

export const ParOverlay: React.FC<ParProps> = ({ tags, bands, cuts, end, picks = [] }) => {
  const f = useCurrentFrame();
  useFonts(tags.map((t) => (t.top?.text || "") + (t.top?.sub || "") + (t.bottom?.text || "") + (t.bottom?.sub || "")).join("") + bands.map((b) => b.text + (b.sub || "")).join("") + cuts.map((c) => c.text).join("") + end.title.join("") + end.sub);
  const endOp = interpolate(f, [end.from, end.from + 10], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <AbsoluteFill>
      {/* 가운데 가는 경계선 */}
      <div style={{ position: "absolute", left: 0, right: 0, top: 958, height: 4, background: "rgba(10,6,12,.9)" }} />
      {tags.map((t, i) => {
        const o = win(f, t.from, t.dur, 3);
        if (o <= 0) return null;
        return (
          <React.Fragment key={i}>
            {t.top && <Pill t={t.top} top={300} o={o} />}
            {t.bottom && <Pill t={t.bottom} top={1058} o={o} />}
          </React.Fragment>
        );
      })}
      {picks.map((pk, i) => {
        const o = win(f, pk.from, pk.dur, 5);
        if (o <= 0) return null;
        const pulse = 1 + 0.03 * Math.sin((f - pk.from) / 3);
        return pk.boxes.map(([x, y, w, h], j) => (
          <div key={i + "-" + j} style={{ position: "absolute", left: x, top: y, width: w, height: h, opacity: o, borderRadius: 10, border: "5px solid #ffd36b", boxShadow: "0 0 18px rgba(255,211,107,.55)", transform: `scale(${pulse})` }} />
        ));
      })}
      {bands.map((b, i) => {
        const o = b.from === 0 ? interpolate(f, [b.dur - 8, b.dur], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) : win(f, b.from, b.dur, 8);
        if (o <= 0) return null;
        return (
          <div key={i} style={{ position: "absolute", left: 0, right: 0, top: 960 - 78, height: 156, opacity: o, background: "linear-gradient(90deg, rgba(10,6,12,0) 0%, rgba(10,6,12,.86) 18%, rgba(10,6,12,.86) 82%, rgba(10,6,12,0) 100%)", display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center" }}>
            <div style={{ fontFamily: SANS, fontWeight: 700, fontSize: 54, color: INK, letterSpacing: -1, transform: `translateY(${(1 - o) * 8}px)` }}>{b.text}</div>
            {b.sub && <div style={{ marginTop: 6, fontFamily: SANS, fontWeight: 500, fontSize: 32, color: "#d8cec4" }}>{b.sub}</div>}
          </div>
        );
      })}
      {cuts.map((c, i) => {
        const o = win(f, c.at - 2, 26, 4);
        if (o <= 0) return null;
        return (
          <div key={i} style={{ position: "absolute", right: 56, top: 960 - 34, opacity: o, padding: "8px 18px", borderRadius: 10, background: "rgba(10,6,12,.9)", fontFamily: SANS, fontWeight: 600, fontSize: 36, color: INK }}>{c.text}</div>
        );
      })}
      {endOp > 0 && (
        <AbsoluteFill style={{ background: `rgba(8,4,10,${0.8 * endOp})` }}>
          <div style={{ position: "absolute", left: 0, right: 0, top: 760, textAlign: "center", opacity: endOp }}>
            {end.title.map((t, i) => (
              <div key={i} style={{ fontFamily: SERIF, fontWeight: 900, fontSize: 132, lineHeight: 1.12, color: INK, transform: `translateY(${interpolate(f, [end.from + i * 4, end.from + 14 + i * 4], [24, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })}px)` }}>{t}</div>
            ))}
            <div style={{ marginTop: 40, fontFamily: SANS, fontWeight: 500, fontSize: 40, color: "#d9cfc4", letterSpacing: 0.5, opacity: interpolate(f, [end.from + 12, end.from + 22], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) }}>{end.sub}</div>
          </div>
        </AbsoluteFill>
      )}
    </AbsoluteFill>
  );
};
