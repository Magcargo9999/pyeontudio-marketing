// 소리 정체 공개형 글자층(개발 이야기 1편, 2026-12-24). 어둠(그라데이션) + 실제 파형 막대 + 제목.
// 파형 막대 높이·재생 위치는 dev1_make.py가 실제 소리에서 뽑은 값(dev1.json). 모든 값은 프레임만의 함수.
import "@fontsource/hahmlet/700.css";
import "@fontsource/hahmlet/900.css";
import "@fontsource/ibm-plex-sans-kr/500.css";
import "@fontsource/ibm-plex-sans-kr/600.css";
import "@fontsource/ibm-plex-sans-kr/700.css";
import React, { useEffect, useState } from "react";
import { AbsoluteFill, continueRender, delayRender, interpolate, useCurrentFrame } from "remotion";

type Wave = { bars: number[]; at: number; len: number };
export type SoundProps = { total: number; seg: Record<string, [number, number]>; wave: Record<string, Wave>; env: number[]; ai: boolean };

const SERIF = "Hahmlet, serif";
const SANS = "'IBM Plex Sans KR', sans-serif";
const INK = "#f6eee2", GOLD = "#f0c15a", RED = "#ff4a3d", DIM = "#c9b9a6", GREEN = "#b7e34b";
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const SH = "0 4px 0 rgba(0,0,0,.55), 0 0 34px rgba(0,0,0,.85)";
const ALL = "이마왕소리뭘로만들었을까요게임속조금빠르게원래트림음식씹는같은해골토해내기타락한혈랑불구렁심시체고래른품끓건못듣습니다파일름보하나아니지금바꿨먹에서까인개발중뱀라크를골랐개하들어않고입혀면효과.,?「」×→0123456789_ogg burpeatspitleAI";

const useFonts = () => {
  const [h] = useState(() => delayRender("fonts"));
  useEffect(() => {
    (async () => {
      for (const w of [500, 600, 700]) await document.fonts.load(`${w} 40px ${SANS}`, ALL);
      for (const w of [700, 900]) await document.fonts.load(`${w} 80px ${SERIF}`, ALL);
      await document.fonts.ready;
      continueRender(h);
    })();
  }, [h]);
};

const Shade: React.FC<{ top?: number; bottom?: number; all?: number; hole?: string }> = ({ top = 0.8, bottom = 0.75, all = 0, hole }) => (
  <>
    {all > 0 && <AbsoluteFill style={{ background: hole ? `radial-gradient(ellipse 560px 430px at ${hole}, rgba(8,4,10,${all * 0.45}) 0%, rgba(8,4,10,${all}) 100%)` : `rgba(8,4,10,${all})` }} />}
    <AbsoluteFill style={{ background: `linear-gradient(180deg, rgba(8,4,10,${top}) 0px, rgba(8,4,10,${top * 0.86}) 380px, rgba(8,4,10,0) 720px, rgba(8,4,10,0) 1330px, rgba(8,4,10,${bottom}) 1720px)` }} />
  </>
);

const Title: React.FC<{ y: number; size?: number; children: React.ReactNode; age?: number; slam?: boolean; color?: string }> = ({ y, size = 104, children, age = 99, slam, color = INK }) => {
  const o = slam ? 1 : interpolate(age, [0, 4], [0, 1], clamp);
  const s = slam ? interpolate(age, [0, 3, 6], [1.5, 0.96, 1], clamp) : 1;
  const dy = slam ? 0 : interpolate(age, [0, 6], [16, 0], clamp);
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top: y, textAlign: "center", fontFamily: SERIF, fontWeight: 900, fontSize: size, lineHeight: 1.2, letterSpacing: -2, color, textShadow: SH, opacity: o, transform: `translateY(${dy}px) scale(${s})` }}>{children}</div>
  );
};
const Sub: React.FC<{ y: number; children: React.ReactNode; age?: number; size?: number; color?: string }> = ({ y, children, age = 99, size = 50, color = DIM }) => (
  <div style={{ position: "absolute", left: 0, right: 0, top: y, textAlign: "center", fontFamily: SANS, fontWeight: 700, fontSize: size, letterSpacing: -0.5, color, textShadow: SH, opacity: interpolate(age, [0, 4], [0, 1], clamp) }}>{children}</div>
);
const Chip: React.FC<{ y: number; name: string; age: number; hot?: boolean; x?: number }> = ({ y, name, age, hot }) => (
  <div style={{ position: "absolute", left: 0, right: 0, top: y, display: "flex", justifyContent: "center", opacity: interpolate(age, [0, 3], [0, 1], clamp), transform: `translateY(${interpolate(age, [0, 5], [14, 0], clamp)}px)` }}>
    <div style={{ fontFamily: SANS, fontWeight: 700, fontSize: 52, color: hot ? "#1b0b06" : INK, background: hot ? GOLD : "rgba(20,10,16,.86)", border: `4px solid ${hot ? GOLD : "rgba(240,193,90,.55)"}`, padding: "10px 34px 12px" }}>{name}</div>
  </div>
);

// 네모 막대 파형: 지나간 곳은 밝게, 지금 칠하는 막대는 흰색
const WaveBars: React.FC<{ w: Wave; f: number; y: number; h: number; color: string; pitch?: number }> = ({ w, f, y, h, color, pitch = 22 }) => {
  const p = ((f - w.at) / w.len) * w.bars.length;
  const width = w.bars.length * pitch;
  return (
    <svg width={1080} height={h + 40} style={{ position: "absolute", left: 0, top: y - h / 2 - 20 }}>
      {w.bars.map((b, i) => {
        const on = i < p, now = Math.floor(p) === i;
        const cells = Math.max(1, Math.round((b * h) / 2 / 16));
        const x = Math.round((1080 - width) / 2 + i * pitch);
        const c = now ? "#fff" : color;
        return Array.from({ length: cells * 2 - 1 }, (_, k) => {
          const r = k - (cells - 1);
          return <rect key={`${i}-${k}`} x={x} y={h / 2 + 20 + r * 16 - 6} width={pitch - 6} height={12} fill={c} opacity={on ? 1 - Math.abs(r) / (cells * 2.4) : 0.2} />;
        });
      })}
    </svg>
  );
};

export const SoundOverlay: React.FC<SoundProps> = ({ seg, wave, env, ai }) => {
  useFonts();
  const f = useCurrentFrame();
  const inS = (k: string) => f >= seg[k][0] && f < seg[k][1];
  const a = (k: string) => f - seg[k][0];
  const e = env[f] || 0;
  if (inS("hook") || inS("stare")) {
    return (
      <AbsoluteFill>
        <Shade top={0.86} bottom={0.6} />
        <Title y={270} size={116}>이 마왕 소리,<br /><span style={{ color: GOLD }}>뭘로 만들었을까요?</span></Title>
      </AbsoluteFill>
    );
  }
  if (inS("w1") || inS("w2")) {
    const k = inS("w1") ? "w1" : "w2";
    return (
      <AbsoluteFill>
        <Shade top={0.7} bottom={0.9} all={0.6} hole="50% 46%" />
        <Title y={290} size={104} age={a(k)}>{k === "w1" ? "게임 속 소리" : "조금 빠르게"}</Title>
        <WaveBars w={wave[k]} f={f} y={1470} h={300} color={GOLD} pitch={24} />
      </AbsoluteFill>
    );
  }
  if (inS("black")) return <AbsoluteFill style={{ background: "#050206" }}><Title y={290} size={104} age={a("black")}>원래 속도로</Title></AbsoluteFill>;
  if (inS("reveal")) {
    return (
      <AbsoluteFill>
        <Shade top={0.88} bottom={0.9} all={0.4} hole="50% 46%" />
        <Title y={250} size={300 + Math.round(e * 26)} age={a("reveal")} slam color={RED}>트림.</Title>
        <WaveBars w={wave.reveal} f={f} y={1440} h={300} color={RED} pitch={24} />
        {a("reveal") > 22 && <Chip y={1172} name="burp_01.ogg" age={a("reveal") - 22} hot />}
      </AbsoluteFill>
    );
  }
  if (inS("dub"))
    return <AbsoluteFill><Shade top={0.8} bottom={0.5} /><Title y={280} size={96} age={a("dub")}>원래 속도로 입혀 보면</Title></AbsoluteFill>;
  if (inS("vom"))
    return <AbsoluteFill><Shade top={0.96} bottom={0.7} /><Title y={270} size={112} age={a("vom")}>하나가 아닙니다</Title><Sub y={424} size={60} age={a("vom") - 5} color={GREEN}>파리지옥 마왕도 같은 트림</Sub></AbsoluteFill>;
  for (const [k, n] of [["fw", "타락한 혈랑왕"], ["sn", "불구렁이"], ["whl", "심해의 시체고래"]] as const)
    if (inS(k)) return <AbsoluteFill><Shade top={0.88} bottom={0.95} /><Title y={270} size={104}>무는 소리는<br /><span style={{ color: GOLD }}>음식 씹는 소리</span></Title><Sub y={1400} size={68} color={INK}>{n}</Sub></AbsoluteFill>;
  if (inS("why1") || inS("why2") || inS("why3")) {
    const A = ai ? ["소리를 고른 건 AI", "AI는 소리를\n못 듣습니다", "이름과 길이만 보고\n골랐습니다"] : ["마왕 소리만 277개", "하나하나\n들어 보지 않고", "이름과 길이만 보고\n골랐습니다"];
    const i = inS("why1") ? 0 : inS("why2") ? 1 : 2;
    const k = ["why1", "why2", "why3"][i];
    const files = [["eat_02.ogg", "0.39초"], ["eat_04.ogg", "0.45초"], ["spit_01.ogg", "0.49초"], ["burp_01.ogg", "0.69초"], ["burble_01.ogg", "1.00초"]];
    const t = a(k);
    // 고르는 손: 위에서 아래로 훑다가 burp에서 멈춘다
    const cur = Math.min(3, Math.floor(Math.max(0, t - 8) / 6));
    const picked = t >= 34;
    return (
      <AbsoluteFill>
        <Shade top={0.8} bottom={0.85} all={i === 2 ? 0.86 : 0.55} hole="50% 46%" />
        <Title y={280} size={112} age={t}>{A[i].split("\n").map((s, j) => <div key={j} style={{ color: i === 1 && j === 1 ? RED : i === 2 && j === 0 ? GOLD : INK }}>{s}</div>)}</Title>
        {i === 1 && <svg width={1080} height={40} style={{ position: "absolute", top: 1450 }}>{Array.from({ length: 40 }, (_, j) => <rect key={j} x={62 + j * 24} y={14} width={18} height={12} fill={GOLD} opacity={j < t * 1.4 ? 1 : 0.2} />)}</svg>}
        {i === 2 && (
          <div style={{ position: "absolute", left: 110, right: 110, top: 720, background: "rgba(16,8,14,.9)", border: "4px solid rgba(240,193,90,.5)", padding: "18px 0" }}>
            {files.map(([n, d], j) => {
              const on = j === cur && t >= 8;
              const hot = on && picked;
              return <div key={n} style={{ height: 118, display: "flex", alignItems: "center", justifyContent: "space-between", padding: "0 48px", fontFamily: SANS, fontWeight: 700, fontSize: 66, color: hot ? "#1b0b06" : on ? INK : "rgba(201,185,166,.62)", background: hot ? GOLD : on ? "rgba(240,193,90,.2)" : "transparent" }}><span>{n}</span><span style={{ fontSize: 50, fontWeight: 600 }}>{d}</span></div>;
            })}
          </div>
        )}
      </AbsoluteFill>
    );
  }
  if (inS("now"))
    return <AbsoluteFill><Shade top={0.97} bottom={0.5} /><Title y={262} size={112} age={a("now")}>지금은 바꿨습니다</Title><Sub y={414} size={60} age={a("now") - 6} color={GREEN}>트림 → 거품 끓는 소리</Sub></AbsoluteFill>;
  return (
    <AbsoluteFill>
      <Shade top={0.8} bottom={0.8} all={interpolate(a("end"), [0, 8], [0, 0.35], clamp)} hole="50% 62%" />
      <Title y={280} size={158} age={a("end")}>먹이에서<br /><span style={{ color: RED }}>마왕까지</span></Title>
      <Sub y={680} size={58} age={a("end") - 6} color={INK}>뱀서라이크 · 1인 개발 중</Sub>
    </AbsoluteFill>
  );
};
