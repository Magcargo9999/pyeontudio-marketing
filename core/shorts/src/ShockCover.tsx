// #002 표지: 놀라는 지하 1층 마왕. 도트는 캡처를 정수 2배(가장 가까운 픽셀)로만 키우고 손대지 않는다.
// 놀람은 그림 바깥에 얹는 만화식 장치로만: 집중선 배경 · "!?" · 땀방울 · 충격 테두리.
import "@fontsource/ibm-plex-sans-kr/600.css";
import "@fontsource/ibm-plex-sans-kr/700.css";
import "@fontsource/black-han-sans/400.css";
import React, { useEffect, useState } from "react";
import { AbsoluteFill, Img, continueRender, delayRender, staticFile } from "remotion";

export type ShockCoverProps = { face: string; wolf: string; badge: string; title: string[]; hot: number; tags: string[]; wolfTag: string; bossTag: string };
const SANS = "'IBM Plex Sans KR', sans-serif";
const BH = "'Black Han Sans'";
const stroke = "0 0 2px #000, 5px 5px 0 #0a0508, -3px -3px 0 #0a0508, 3px -3px 0 #0a0508, -3px 3px 0 #0a0508, 0 12px 30px rgba(0,0,0,.7)";

const Drop: React.FC<{ x: number; y: number; s: number; r: number }> = ({ x, y, s, r }) => (
  <div style={{ position: "absolute", left: x, top: y, width: 44 * s, height: 64 * s, transform: `rotate(${r}deg)` }}>
    <div style={{ width: "100%", height: "100%", background: "linear-gradient(160deg,#e9fbff 0%,#8fdcf2 55%,#3fa9cf 100%)", borderRadius: "50% 50% 50% 50% / 62% 62% 38% 38%", clipPath: "polygon(50% 0, 100% 62%, 92% 85%, 70% 100%, 30% 100%, 8% 85%, 0 62%)", border: "4px solid #0a0508", boxSizing: "border-box" }} />
  </div>
);

export const ShockCover: React.FC<ShockCoverProps> = ({ face, wolf, badge, title, hot, tags, wolfTag, bossTag }) => {
  const [h] = useState(() => delayRender("fonts"));
  useEffect(() => {
    const t = title.join("") + tags.join("") + badge + wolfTag + bossTag + "!?";
    Promise.all([document.fonts.load(`400 120px ${BH}`, t), document.fonts.load(`700 40px ${SANS}`, t), document.fonts.load(`600 40px ${SANS}`, t)]).then(() => continueRender(h));
  }, [h, title, tags, badge, wolfTag, bossTag]);
  return (
    <AbsoluteFill style={{ background: "#12070b" }}>
      {/* 집중선 */}
      <div style={{ position: "absolute", left: -540, top: -400, width: 2160, height: 2160,
        background: "repeating-conic-gradient(from 0deg at 50% 50%, rgba(255,70,90,.30) 0deg 2.2deg, rgba(0,0,0,0) 2.2deg 7deg)" }} />
      <div style={{ position: "absolute", left: 0, top: 0, width: 1080, height: 1300, background: "radial-gradient(circle at 50% 52%, rgba(18,7,11,1) 0%, rgba(18,7,11,.95) 26%, rgba(18,7,11,0) 46%)" }} />
      {/* 마왕 얼굴 (캡처 2배 nearest) */}
      <div style={{ position: "absolute", left: 120, top: 330, width: 840, height: 680, overflow: "hidden", borderRadius: 24, border: "6px solid #0a0508", boxShadow: "0 0 0 6px #ff4d5e, 0 20px 60px rgba(0,0,0,.7)" }}>
        <Img src={staticFile(face)} style={{ width: 840, height: 680, imageRendering: "pixelated" }} />
      </div>
      {/* !? 와 땀 */}
      <div style={{ position: "absolute", right: 30, top: 200, fontFamily: BH, fontSize: 300, lineHeight: 1, color: "#ffd84d", textShadow: stroke, transform: "rotate(10deg)" }}>!?</div>
      <Drop x={36} y={360} s={1.5} r={-18} />
      <Drop x={44} y={560} s={1.0} r={-28} />
      <Drop x={930} y={620} s={1.2} r={20} />
      {/* 딱지·이름표 */}
      <div style={{ position: "absolute", left: 60, top: 228, padding: "10px 26px", borderRadius: 10, background: "#d9b76a", fontFamily: SANS, fontWeight: 700, fontSize: 44, color: "#1a1012" }}>{badge}</div>
      <div style={{ position: "absolute", left: 210, top: 236, padding: "8px 20px", borderRadius: 10, background: "rgba(150,22,40,.92)", fontFamily: SANS, fontWeight: 700, fontSize: 34, color: "#ffe9ec" }}>{bossTag}</div>
      {/* 제목 */}
      <div style={{ position: "absolute", left: 50, right: 50, top: 1060 }}>
        {title.map((t, i) => (
          <div key={i} style={{ fontFamily: BH, fontSize: i === hot ? 150 : 112, lineHeight: 1.08, color: i === hot ? "#ff4d5e" : "#fbf3e8", textShadow: stroke, letterSpacing: -2 }}>{t}</div>
        ))}
      </div>
      <div style={{ position: "absolute", left: 56, top: 1486, display: "flex", gap: 12, flexWrap: "wrap", maxWidth: 660 }}>
        {tags.map((t, i) => (
          <span key={i} style={{ padding: "6px 16px", borderRadius: 999, border: "2px solid rgba(217,183,106,.7)", fontFamily: SANS, fontWeight: 600, fontSize: 32, color: "#ecd9a8", background: "rgba(10,5,10,.6)" }}>{t}</span>
        ))}
      </div>
      {/* 돌아온 늑대 (캡처 그대로) */}
      <div style={{ position: "absolute", right: 56, top: 1372, width: 270, display: "flex", flexDirection: "column", alignItems: "center", gap: 10 }}>
        <div style={{ width: 270, height: 270, borderRadius: 18, overflow: "hidden", border: "4px solid #d9b76a" }}>
          <Img src={staticFile(wolf)} style={{ width: 300, height: 300, marginLeft: -15, marginTop: -10, imageRendering: "pixelated" }} />
        </div>
        <span style={{ fontFamily: SANS, fontWeight: 700, fontSize: 32, color: "#fbf3e8", textShadow: stroke }}>{wolfTag}</span>
      </div>
    </AbsoluteFill>
  );
};
