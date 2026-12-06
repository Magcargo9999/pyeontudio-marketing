// 3편 표지: 웹소설 표지 패러디. 게임 도트는 캡처(2배) 그대로 — 크기 변경 없음.
import "@fontsource/hahmlet/900.css";
import "@fontsource/ibm-plex-sans-kr/600.css";
import "@fontsource/ibm-plex-sans-kr/700.css";
import "@fontsource/black-han-sans/400.css";
import React, { useEffect, useState } from "react";
import { AbsoluteFill, Img, continueRender, delayRender, staticFile } from "remotion";

export type NovelCoverProps = { bg: string; wolf: string; badge: string; title: string[]; hot: number; tags: string[]; wolfTag: string; bossTag: string };
const SANS = "'IBM Plex Sans KR', sans-serif";

export const NovelCover: React.FC<NovelCoverProps> = ({ bg, wolf, badge, title, hot, tags, wolfTag, bossTag }) => {
  const [h] = useState(() => delayRender("fonts"));
  useEffect(() => {
    const t = title.join("") + tags.join("") + badge + wolfTag + bossTag;
    Promise.all([document.fonts.load(`400 120px 'Black Han Sans'`, t), document.fonts.load(`700 40px ${SANS}`, t), document.fonts.load(`600 40px ${SANS}`, t)]).then(() => continueRender(h));
  }, [h, title, tags, badge, wolfTag, bossTag]);
  const stroke = "0 0 2px #000, 4px 4px 0 #0a0508, -2px -2px 0 #0a0508, 2px -2px 0 #0a0508, -2px 2px 0 #0a0508, 0 10px 30px rgba(0,0,0,.7)";
  return (
    <AbsoluteFill style={{ background: "#0d0910" }}>
      <Img src={staticFile(bg)} style={{ position: "absolute", left: 0, top: 0, width: 1080, height: 980, imageRendering: "pixelated" }} />
      <div style={{ position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(10,5,10,.55) 0%, rgba(10,5,10,0) 16%, rgba(10,5,10,0) 36%, rgba(13,9,16,.9) 50%, #0d0910 53%, #0d0910 100%)" }} />
      {/* 1화 딱지 */}
      <div style={{ position: "absolute", left: 60, top: 268, padding: "10px 26px", borderRadius: 10, background: "#d9b76a", fontFamily: SANS, fontWeight: 700, fontSize: 44, color: "#1a1012" }}>{badge}</div>
      {/* 마왕 이름표 */}
      <div style={{ position: "absolute", right: 60, top: 276, padding: "8px 20px", borderRadius: 10, background: "rgba(150,22,40,.9)", fontFamily: SANS, fontWeight: 700, fontSize: 34, color: "#ffe9ec" }}>{bossTag}</div>
      {/* 제목 */}
      <div style={{ position: "absolute", left: 50, right: 50, top: 930, textAlign: "left" }}>
        {title.map((t, i) => (
          <div key={i} style={{ fontFamily: "'Black Han Sans'", fontSize: i === hot ? 150 : 118, lineHeight: 1.08, color: i === hot ? "#ff4d5e" : "#fbf3e8", textShadow: stroke, letterSpacing: -2 }}>{t}</div>
        ))}
      </div>
      {/* 장르 태그 */}
      <div style={{ position: "absolute", left: 56, top: 1486, display: "flex", gap: 12, flexWrap: "wrap", maxWidth: 680 }}>
        {tags.map((t, i) => (
          <span key={i} style={{ padding: "6px 16px", borderRadius: 999, border: "2px solid rgba(217,183,106,.7)", fontFamily: SANS, fontWeight: 600, fontSize: 32, color: "#ecd9a8", background: "rgba(10,5,10,.6)" }}>{t}</span>
        ))}
      </div>
      {/* 신입 먹이 (Lv.1 새끼 늑대, 캡처 그대로) */}
      <div style={{ position: "absolute", right: 56, top: 1400, width: 240, display: "flex", flexDirection: "column", alignItems: "center", gap: 10 }}>
        <div style={{ width: 240, height: 240, borderRadius: 18, overflow: "hidden", border: "4px solid #d9b76a", boxShadow: "0 8px 30px rgba(0,0,0,.6)" }}>
          <Img src={staticFile(wolf)} style={{ width: 240, height: 240, imageRendering: "pixelated" }} />
        </div>
        <span style={{ fontFamily: SANS, fontWeight: 700, fontSize: 32, color: "#fbf3e8", textShadow: stroke }}>{wolfTag}</span>
      </div>
    </AbsoluteFill>
  );
};
