# 스팀 AI 사용 고지 — 우리 파이프라인과의 관계

확인일 2026-12-02. 법률 조언이 아니라 공개 자료 정리다. 제출 직전 Steamworks 콘텐츠 설문 원문을 다시 읽는다.

## 규칙 요약 (2024-01 도입, 2026-01-17 개정)
- 스팀 상점 제출 전 "콘텐츠 설문"에 생성형 AI 항목이 있다. 답한 내용 중 상당 부분이 상점 페이지 "AI 생성 콘텐츠 고지" 칸에 공개된다.
- 두 종류: **사전 생성**(개발 중 AI로 만들어 게임에 들어간 것) / **실시간 생성**(게임 실행 중 AI가 만드는 것 — 불법 콘텐츠 방지 장치 설명이 추가로 필요).
- 2026-01 개정: **개발 효율 도구(코딩 보조 등)는 고지 대상이 아니라고 명확히 함.** 고지는 플레이어가 실제로 보고 듣는 콘텐츠 중심.
- 설문 문항에는 **게임 자체뿐 아니라 상점 페이지, 커뮤니티 자산, 마케팅 자료**까지 포함된다는 문구가 있다(GamingBible·GosuGamers가 인용한 문항).
- 규모: 2026 기준 스팀 전체의 약 7%가 AI 고지를 달고 있고, 신작 중엔 약 5분의 1(업체 집계, 기준 상이).

출처: https://gamingonlinux.com/2026/01/valve-tweak-steam-ai-disclosure-form-for-developers-to-clarify-its-for-content-consumed-by-players · https://www.pcgamer.com/software/ai/steam-updates-ai-disclosure-form-to-specify-that-its-focused-on-ai-generated-content-that-is-consumed-by-players-not-efficiency-tools-used-behind-the-scenes/ · https://gamingbible.com/news/platform/steam/steam-ai-changes-disclosure-rules-203740-20260120 · https://www.gosugamers.net/entertainment/news/77861-steam-revises-ai-policy-while-keeping-generative-content-disclosure-intact · https://legalmoveslawfirm.com/steam-ai-policy/ · https://tech-insider.org/steam-ai-disclosure-2026

## 우리에게 해당할 수 있는 지점 (사용자 확인 필요)
| 항목 | 해당? | 확인할 것 |
|---|---|---|
| 게임 코드를 AI 도움으로 작성 | 개정 문구상 효율 도구는 대상 아님으로 보임 | 설문 원문 문구 |
| 도트 그림·맵 | 사용자가 직접 그렸다면 해당 없음 | **도트가 사람 손 작업인지 사용자 확인** |
| 게임 속 글(대사·설명·도감) | AI가 쓴 문장이 그대로 들어갔다면 사전 생성 콘텐츠일 수 있음 | 사용자 판단 |
| 소리 | 코드 합성(WebAudio)이라 생성형 AI 음원 아님 — 단 작곡을 AI가 했는지 | 사용자 확인 |
| **상점 페이지 문구·트레일러 자막·홍보 글** | 이 파이프라인이 Claude로 쓰므로 **마케팅 자료로 해당할 수 있음** | 고지 문구에 포함할지 사용자 결정 |
| 트레일러 영상 | 실제 게임 화면 캡처 + 코드 합성 소리 + 도트 글씨 → 생성형 이미지·영상 아님 | — |

## 파이프라인 원칙으로 넣을 것
1. 스팀 페이지 제출 전에 설문 원문을 다시 확인하고, 위 표를 사용자와 함께 채운다.
2. 홍보에서 "AI 안 썼다"고 말하지 않는다(사실과 다를 수 있음). 무엇을 사람이 했는지를 구체적으로 말하는 쪽이 안전하다.
3. 디시 인디갤은 별도 규칙(이미지·음성·번역·화면 시안·본문 AI 사용 고지 의무)을 따른다.
4. 2026-11 넥스트 페스트가 "AI 슬롭"으로 비판받은 뒤라 플레이어 반감이 큰 시기 — 투명하게 밝히되, 손으로 한 부분(도트·밸런스·설계 결정)을 보여 주는 콘텐츠를 늘린다.
