// 릴스 표지(정지 이미지). 실제 게임 장면 위·아래 + 굵은 한 줄. 프로필 격자 3:4(가운데 1080x1440) 안에 글자를 둔다.
import "@fontsource/black-han-sans/400.css";
import "@fontsource/ibm-plex-sans-kr/600.css";
import React, { useEffect, useState } from "react";
import { AbsoluteFill, Img, continueRender, delayRender, staticFile } from "remotion";

export type CoverProps = { top: string; bottom: string; lines: { text: string; color?: string }[]; topTag: string; bottomTag: string; badTop?: boolean };
const DISPLAY = "'Black Han Sans', sans-serif";
const SANS = "'IBM Plex Sans KR', sans-serif";

export const Cover: React.FC<CoverProps> = ({ top, bottom, lines, topTag, bottomTag, badTop }) => {
  const [h] = useState(() => delayRender("fonts"));
  useEffect(() => {
    (async () => {
      await document.fonts.load(`400 150px ${DISPLAY}`, lines.map((l) => l.text).join(""));
      await document.fonts.load(`600 44px ${SANS}`, topTag + bottomTag);
      await document.fonts.ready;
      continueRender(h);
    })();
  }, [h, lines, topTag, bottomTag]);
  const tag = (t: string, y: number, bad?: boolean) => (
    <div style={{ position: "absolute", left: 60, top: y, padding: "12px 24px", borderRadius: 14, background: bad ? "rgba(150,22,40,.9)" : "rgba(12,8,14,.78)", fontFamily: SANS, fontWeight: 600, fontSize: 44, color: "#f4ece3" }}>{t}</div>
  );
  return (
    <AbsoluteFill style={{ background: "#0a060c" }}>
      <Img src={staticFile(top)} style={{ position: "absolute", left: 0, top: 0, width: 1080, height: 960, imageRendering: "pixelated" }} />
      <Img src={staticFile(bottom)} style={{ position: "absolute", left: 0, top: 960, width: 1080, height: 960, imageRendering: "pixelated" }} />
      <div style={{ position: "absolute", left: 0, right: 0, top: 956, height: 8, background: "#0a060c" }} />
      {tag(topTag, 300, !!badTop)}
      {tag(bottomTag, 1330, !badTop)}
      <div style={{ position: "absolute", left: 0, right: 0, top: 640, height: 640, background: "linear-gradient(180deg, rgba(10,6,12,0) 0%, rgba(10,6,12,.82) 22%, rgba(10,6,12,.82) 78%, rgba(10,6,12,0) 100%)" }} />
      <div style={{ position: "absolute", left: 0, right: 0, top: 730, textAlign: "center" }}>
        {lines.map((l, i) => (
          <div key={i} style={{ fontFamily: DISPLAY, fontSize: 150, lineHeight: 1.1, color: l.color || "#f4ece3", letterSpacing: -2, textShadow: "0 6px 0 rgba(0,0,0,.6)" }}>{l.text}</div>
        ))}
      </div>
    </AbsoluteFill>
  );
};
