// 웹소설 뷰어형 글자층(3편, 2026-12-07). 위 760px = 어두운 뷰어 페이지(머리글 + 한 줄씩 올라오는 본문), 아래 = 게임 화면(바탕 영상).
// 줄 종류: line(1인칭 서술, 한 글자씩) · sys(시스템 창, 두 줄 테두리) · log(레벨업 기록, 작게) · big(한 방 줄) · gap(빈 줄)
// 같은 page의 줄만 보이고, 넘치면 위로 밀린다(최근 6프레임 평균으로 부드럽게 — 시간만의 함수).
import "@fontsource/hahmlet/700.css";
import "@fontsource/hahmlet/900.css";
import "@fontsource/ibm-plex-sans-kr/500.css";
import "@fontsource/ibm-plex-sans-kr/600.css";
import "@fontsource/ibm-plex-sans-kr/700.css";
import React, { useEffect, useState } from "react";
import { AbsoluteFill, Img, continueRender, delayRender, interpolate, staticFile, useCurrentFrame } from "remotion";

type Line = { at: number; page: number; kind: "line" | "sys" | "log" | "big" | "gap"; text: string; sub?: string };
export type NovelProps = {
  total: number;
  top: number;
  ep: string;
  epTitle: string;
  pov: string;
  portrait: string;
  lines: Line[];
  end: { from: number; next: string; title: string[]; sub: string };
};

const SERIF = "Hahmlet, serif";
const SANS = "'IBM Plex Sans KR', sans-serif";
const PAGE = "#141017";
const INK = "#efe7dd";
const DIM = "#9d9289";
const GOLD = "#d9b76a";
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const H: Record<Line["kind"], number> = { line: 84, sys: 156, log: 58, big: 132, gap: 34 };
const AREA_TOP = 280;

const useFonts = (texts: string) => {
  const [h] = useState(() => delayRender("fonts"));
  useEffect(() => {
    (async () => {
      for (const w of [500, 600, 700]) await document.fonts.load(`${w} 40px ${SANS}`, texts);
      for (const w of [700, 900]) await document.fonts.load(`${w} 80px ${SERIF}`, texts);
      await document.fonts.ready;
      continueRender(h);
    })();
  }, [h, texts]);
};

const visible = (lines: Line[], f: number) => {
  const shown = lines.filter((l) => l.at <= f);
  if (!shown.length) return { page: -1, items: [] as Line[] };
  const page = shown[shown.length - 1].page;
  return { page, items: shown.filter((l) => l.page === page) };
};

const LineView: React.FC<{ l: Line; f: number }> = ({ l, f }) => {
  const age = f - l.at;
  const o = interpolate(age, [0, 5], [0, 1], clamp);
  const dy = interpolate(age, [0, 6], [10, 0], clamp);
  if (l.kind === "gap") return <div style={{ height: H.gap }} />;
  if (l.kind === "sys")
    return (
      <div style={{ height: H.sys, display: "flex", alignItems: "center", justifyContent: "center", opacity: o, transform: `translateY(${dy}px)` }}>
        <div style={{ borderTop: `5px double ${GOLD}`, borderBottom: `5px double ${GOLD}`, padding: "10px 26px", textAlign: "center", background: "rgba(217,183,106,.07)" }}>
          <div style={{ fontFamily: SANS, fontWeight: 700, fontSize: 46, color: "#f3dfae", letterSpacing: -0.5 }}>{l.text}</div>
          {l.sub && <div style={{ fontFamily: SANS, fontWeight: 500, fontSize: 32, color: "#cdb98c", marginTop: 4 }}>{l.sub}</div>}
        </div>
      </div>
    );
  if (l.kind === "log")
    return (
      <div style={{ height: H.log, display: "flex", alignItems: "center", gap: 14, opacity: o, transform: `translateX(${(1 - o) * 16}px)` }}>
        <span style={{ fontFamily: SANS, fontWeight: 600, fontSize: 30, color: "#7fd6e8", background: "rgba(60,200,230,.12)", padding: "2px 10px", borderRadius: 6 }}>{l.sub}</span>
        <span style={{ fontFamily: SANS, fontWeight: 600, fontSize: 42, color: "#d9f4fa" }}>{l.text}</span>
      </div>
    );
  if (l.kind === "big") {
    const s = interpolate(age, [0, 4, 8], [1.25, 0.97, 1], clamp);
    return (
      <div style={{ height: H.big, display: "flex", alignItems: "center", opacity: o }}>
        <span style={{ fontFamily: SERIF, fontWeight: 900, fontSize: 96, color: INK, letterSpacing: -1, transform: `scale(${s})`, transformOrigin: "left center", display: "inline-block" }}>{l.text}</span>
      </div>
    );
  }
  const chars = [...l.text];
  const n = Math.max(1, Math.min(chars.length, Math.floor(age * 1.2) + 1));
  return (
    <div style={{ height: H.line, display: "flex", alignItems: "center", fontFamily: SANS, fontWeight: 500, fontSize: 58, color: INK, letterSpacing: -0.5 }}>
      <span>{chars.slice(0, n).join("")}</span>
      <span style={{ visibility: "hidden" }}>{chars.slice(n).join("")}</span>
    </div>
  );
};

export const NovelOverlay: React.FC<NovelProps> = ({ top, ep, epTitle, pov, portrait, lines, end }) => {
  const f = useCurrentFrame();
  useFonts(ep + epTitle + pov + lines.map((l) => l.text + (l.sub || "")).join("") + end.next + end.title.join("") + end.sub + "0123456789.");
  const cap = top - AREA_TOP - 26;
  const offAt = (g: number) => {
    const { items } = visible(lines, g);
    const h = items.reduce((s, l) => s + H[l.kind], 0);
    return Math.max(0, h - cap);
  };
  let off = 0;
  for (let k = 0; k < 6; k++) off += offAt(Math.max(0, f - k));
  off /= 6;
  const { page, items } = visible(lines, f);
  const pageStart = lines.find((l) => l.page === page)?.at ?? 0;
  const pageO = interpolate(f - pageStart, [0, 5], [0.3, 1], clamp);
  const endO = interpolate(f, [end.from, end.from + 10], [0, 1], clamp);
  return (
    <AbsoluteFill>
      {/* 뷰어 페이지 */}
      <div style={{ position: "absolute", left: 0, top: 0, width: 1080, height: top, background: PAGE, overflow: "hidden" }}>
        <div style={{ position: "absolute", left: 56, right: 56, top: 150, height: 112, display: "flex", alignItems: "center", justifyContent: "space-between", borderBottom: "2px solid rgba(239,231,221,.14)" }}>
          <div style={{ display: "flex", alignItems: "baseline", gap: 18 }}>
            <span style={{ fontFamily: SERIF, fontWeight: 700, fontSize: 40, color: GOLD }}>{ep}</span>
            <span style={{ fontFamily: SERIF, fontWeight: 900, fontSize: 54, color: INK, letterSpacing: -1 }}>{epTitle}</span>
          </div>
          <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
            <span style={{ fontFamily: SANS, fontWeight: 500, fontSize: 30, color: DIM }}>{pov}</span>
            <div style={{ width: 96, height: 96, borderRadius: 12, overflow: "hidden", background: "#251c22", border: "2px solid rgba(217,183,106,.5)" }}>
              <Img src={staticFile(portrait)} style={{ width: 96, height: 96, imageRendering: "pixelated" }} />
            </div>
          </div>
        </div>
        <div style={{ position: "absolute", left: 60, right: 40, top: AREA_TOP + 8, height: cap, overflow: "hidden", opacity: pageO }}>
          <div style={{ transform: `translateY(${-off}px)` }}>
            {items.map((l, i) => (
              <LineView key={page + "-" + i} l={l} f={f} />
            ))}
          </div>
        </div>
        <div style={{ position: "absolute", left: 0, right: 0, bottom: 0, height: 4, background: "#060407" }} />
      </div>
      {/* 끝 화면 */}
      {endO > 0 && (
        <AbsoluteFill style={{ background: `rgba(10,6,12,${0.92 * endO})` }}>
          <div style={{ position: "absolute", left: 0, right: 0, top: 640, textAlign: "center", opacity: endO }}>
            <div style={{ fontFamily: SANS, fontWeight: 600, fontSize: 40, color: GOLD, marginBottom: 54, opacity: interpolate(f, [end.from, end.from + 8], [0, 1], clamp) }}>{end.next}</div>
            {end.title.map((t, i) => (
              <div key={i} style={{ fontFamily: SERIF, fontWeight: 900, fontSize: 132, lineHeight: 1.12, color: INK, transform: `translateY(${interpolate(f, [end.from + 6 + i * 4, end.from + 20 + i * 4], [24, 0], clamp)}px)`, opacity: interpolate(f, [end.from + 6 + i * 4, end.from + 14 + i * 4], [0, 1], clamp) }}>{t}</div>
            ))}
            <div style={{ marginTop: 40, fontFamily: SANS, fontWeight: 500, fontSize: 40, color: "#d9cfc4", opacity: interpolate(f, [end.from + 18, end.from + 28], [0, 1], clamp) }}>{end.sub}</div>
          </div>
        </AbsoluteFill>
      )}
    </AbsoluteFill>
  );
};
