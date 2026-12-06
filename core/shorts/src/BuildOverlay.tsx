// 빌드 비교(위·아래) — 글자층(투명). 평행세계 2편 다시 만들기(2026-12-06).
// 위·아래 판마다: 이름표, 처치 수, 고른 카드 목록(레벨업마다 한 칸씩 채워지는 틀), 쓰러짐 표시.
// 가운데 이음 띠, 시간 건너뜀 표시, 끝 화면. 글꼴은 1·2편과 같다(함렛 제목 · IBM Plex Sans KR).
import "@fontsource/hahmlet/900.css";
import "@fontsource/ibm-plex-sans-kr/500.css";
import "@fontsource/ibm-plex-sans-kr/600.css";
import "@fontsource/ibm-plex-sans-kr/700.css";
import React, { useEffect, useState } from "react";
import { AbsoluteFill, continueRender, delayRender, interpolate, useCurrentFrame } from "remotion";

type Side = {
  label: string;
  sub: string;
  kills: (number | null)[]; // 출력 프레임마다 처치 수 (null = 숨김)
  picks: { at: number; name: string; evo?: boolean }[]; // 이 출력 프레임부터 목록에 보임
  dead?: [number, number][]; // 쓰러져 있는 출력 프레임 구간들
  deadText?: string;
};
export type BuildProps = {
  total: number;
  accent: string;
  hud: { from: number; to: number }; // 이름표·목록이 보이는 구간
  top: Side;
  bottom: Side;
  bands: { from: number; dur: number; text: string; sub?: string }[];
  cuts: { at: number; text: string }[];
  teaser?: number; // 0~teaser 프레임: 결과 미리 보기(목록을 다 채운 채로)
  cards?: [number, number][]; // 카드 고르는 화면 구간(목록 숨김)
  boxes?: { from: number; dur: number; rects: [number, number, number, number][] }[]; // 고른 카드 금색 테두리
  end: { from: number; title: string[]; sub: string };
};

const SERIF = "Hahmlet, serif";
const SANS = "'IBM Plex Sans KR', sans-serif";
const INK = "#f4ece3";
const GOLD = "#ffd36b";
const DARK = "rgba(12,8,14,.74)";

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
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const win = (f: number, from: number, dur: number, n = 7) =>
  interpolate(f, [from, from + n, from + dur - n, from + dur], [0, 1, 1, 0], clamp);

const Half: React.FC<{ s: Side; y0: number; yl: number; f: number; o: number; full?: boolean; hideList?: boolean }> = ({ s, y0, yl, f, o, full, hideList }) => {
  const k = s.kills[Math.min(f, s.kills.length - 1)];
  const dr = (s.dead || []).find(([a, b]) => f >= a && f < b);
  const dead = !!dr;
  const shown = full ? s.picks : s.picks.filter((p) => p.at <= f);
  const dOp = dr ? interpolate(f, [dr[0], dr[0] + 6], [0, 1], clamp) : 0;
  return (
    <div style={{ position: "absolute", left: 0, top: y0, width: 1080, height: 960, opacity: o }}>
      {dead && <div style={{ position: "absolute", inset: 0, background: `rgba(120,10,24,${0.24 * dOp})` }} />}
      <div style={{ position: "absolute", left: 44, right: 44, top: yl, display: "flex", flexDirection: "column", gap: 14, alignItems: "flex-start" }}>
        {/* 이름표 + 처치 수 */}
        <div style={{ display: "flex", gap: 12, alignItems: "stretch" }}>
          <div style={{ display: "flex", alignItems: "baseline", gap: 14, padding: "10px 22px 10px 20px", borderRadius: 14, background: dead ? "rgba(150,22,40,.9)" : DARK }}>
            <span style={{ fontFamily: SANS, fontWeight: 700, fontSize: 42, color: INK, letterSpacing: -0.5 }}>{s.label}</span>
            <span style={{ fontFamily: SANS, fontWeight: 500, fontSize: 30, color: dead ? "#ffe3e6" : "#d8cec4" }}>{dead && s.deadText ? s.deadText : s.sub}</span>
          </div>
          {k !== null && k !== undefined && (
            <div style={{ display: "flex", alignItems: "baseline", gap: 10, padding: "10px 20px", borderRadius: 14, background: DARK }}>
              <span style={{ fontFamily: SANS, fontWeight: 500, fontSize: 30, color: "#d8cec4" }}>처치</span>
              <span style={{ fontFamily: SANS, fontWeight: 700, fontSize: 44, lineHeight: 1, color: k > 0 ? GOLD : INK, fontVariantNumeric: "tabular-nums" }}>{k}</span>
            </div>
          )}
        </div>
        {/* 고른 카드 — 레벨업마다 한 칸씩 채워짐 */}
        {!hideList && (
          <div style={{ display: "flex", flexWrap: "wrap", gap: 8, maxWidth: 992 }}>
            {shown.map((p, i) => {
              const age = full ? 99 : f - p.at;
              const pop = interpolate(age, [0, 5], [0, 1], clamp);
              const hot = age < 18;
              return (
                <div key={i} style={{ display: "flex", alignItems: "center", gap: 8, padding: "4px 14px 5px 12px", borderRadius: 10, background: hot ? "rgba(60,40,12,.92)" : DARK,
                  border: `3px solid ${hot ? GOLD : "rgba(0,0,0,0)"}`, opacity: pop, transform: `scale(${0.85 + 0.15 * pop})` }}>
                  <span style={{ fontFamily: SANS, fontWeight: 500, fontSize: 22, color: "#a89c92", fontVariantNumeric: "tabular-nums" }}>{i + 1}</span>
                  <span style={{ fontFamily: SANS, fontWeight: 600, fontSize: 30, color: p.evo ? GOLD : INK, letterSpacing: -0.5 }}>{p.name}</span>
                </div>
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
};

export const BuildOverlay: React.FC<BuildProps> = ({ hud, top, bottom, bands, cuts, end, teaser = 0, boxes = [], cards = [] }) => {
  const f = useCurrentFrame();
  useFonts([top, bottom].map((s) => s.label + s.sub + (s.deadText || "") + s.picks.map((p) => p.name).join("")).join("") + "처치0123456789" + bands.map((b) => b.text + (b.sub || "")).join("") + cuts.map((c) => c.text).join("") + end.title.join("") + end.sub);
  const hudO = win(f, hud.from, hud.to - hud.from, 4);
  const inCards = cards.some(([a, b]) => f >= a && f < b);
  const endOp = interpolate(f, [end.from, end.from + 10], [0, 1], clamp);
  return (
    <AbsoluteFill>
      <div style={{ position: "absolute", left: 0, right: 0, top: 958, height: 4, background: "rgba(10,6,12,.9)" }} />
      {f < teaser && <Half s={top} y0={0} yl={226} f={f} o={1} full />}
      {f < teaser && <Half s={bottom} y0={960} yl={96} f={f} o={1} full />}
      {f >= teaser && hudO > 0 && <Half s={top} y0={0} yl={226} f={f} o={hudO} hideList={inCards} />}
      {f >= teaser && hudO > 0 && <Half s={bottom} y0={960} yl={96} f={f} o={hudO} hideList={inCards} />}
      {boxes.map((bx, i) => {
        const o = win(f, bx.from, bx.dur, 3);
        if (o <= 0) return null;
        return bx.rects.map(([x, y, w, h], j) => (
          <div key={i + "-" + j} style={{ position: "absolute", left: x, top: y, width: w, height: h, opacity: o, borderRadius: 10, border: `5px solid ${GOLD}`, boxShadow: "0 0 18px rgba(255,211,107,.55)" }} />
        ));
      })}
      {bands.map((b, i) => {
        const o = b.from === 0 ? interpolate(f, [b.dur - 8, b.dur], [1, 0], clamp) : win(f, b.from, b.dur, 8);
        if (o <= 0) return null;
        return (
          <div key={i} style={{ position: "absolute", left: 0, right: 0, top: 960 - 82, height: 164, opacity: o, background: "linear-gradient(90deg, rgba(10,6,12,0) 0%, rgba(10,6,12,.88) 16%, rgba(10,6,12,.88) 84%, rgba(10,6,12,0) 100%)", display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center" }}>
            <div style={{ fontFamily: SANS, fontWeight: 700, fontSize: 54, color: INK, letterSpacing: -1, transform: `translateY(${(1 - o) * 8}px)` }}>{b.text}</div>
            {b.sub && <div style={{ marginTop: 6, fontFamily: SANS, fontWeight: 500, fontSize: 32, color: "#d8cec4" }}>{b.sub}</div>}
          </div>
        );
      })}
      {cuts.map((c, i) => {
        const o = win(f, c.at - 2, 26, 4);
        if (o <= 0) return null;
        return (
          <div key={i} style={{ position: "absolute", left: "50%", top: 960 - 30, transform: "translateX(-50%)", opacity: o, padding: "8px 20px", borderRadius: 10, background: "rgba(10,6,12,.92)", fontFamily: SANS, fontWeight: 600, fontSize: 34, color: INK }}>{c.text}</div>
        );
      })}
      {endOp > 0 && (
        <AbsoluteFill style={{ background: `rgba(8,4,10,${0.8 * endOp})` }}>
          <div style={{ position: "absolute", left: 0, right: 0, top: 760, textAlign: "center", opacity: endOp }}>
            {end.title.map((t, i) => (
              <div key={i} style={{ fontFamily: SERIF, fontWeight: 900, fontSize: 132, lineHeight: 1.12, color: INK, transform: `translateY(${interpolate(f, [end.from + i * 4, end.from + 14 + i * 4], [24, 0], clamp)}px)` }}>{t}</div>
            ))}
            <div style={{ marginTop: 40, fontFamily: SANS, fontWeight: 500, fontSize: 40, color: "#d9cfc4", letterSpacing: 0.5, opacity: interpolate(f, [end.from + 12, end.from + 22], [0, 1], clamp) }}>{end.sub}</div>
          </div>
        </AbsoluteFill>
      )}
    </AbsoluteFill>
  );
};
