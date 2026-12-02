# 스팀 상점 페이지 준비표 (게임 공용)
확인: 2026-12-02 (Steamworks 문서 + 2차 정리 글). 크기는 Valve가 바꿀 수 있으니 올리기 직전에 https://partner.steamgames.com/doc/store/assets 를 다시 본다.

## 1. 그림 (2024-08 이후 큰 크기만 받음)
| 자산 | 크기 | 필수 | hell-survive에서 만드는 곳 |
|---|---|---|---|
| Header capsule | 920×430 | 예 | 게임 저장소 `tools/steam_assets*.py` (이미 있음) |
| Small capsule | 462×174 | 예 | 〃 — 데모 배너가 왼쪽 위를 덮으니 제목을 왼쪽 위에 두지 않는다 |
| Main capsule | 1232×706 | 예 | 〃 |
| Vertical capsule | 748×896 | 예 | 〃 (계절 할인·스포트라이트에 씀) |
| Library capsule | 600×900 | 예(출시 전 공개 페이지 필요) | 〃 |
| Library hero | 3840×1240 | 예 | 〃 — 글자 넣지 않음(로고가 위에 얹힘) |
| Library logo | 1280×720 | 예 | `tools/steam_logo.py` |
| Library header | 920×430 | 예 | Header와 같은 그림 |
| Page background | 1438×810 | 선택 | — |
| 스크린샷 | 1920×1080 이상, 5장+ | 예 | `tools/steam_shots.py` |
| **Event cover** | 800×450 | 행사·공지 글마다 | **마케팅 저장소에서 만들 것 (아직 없음)** |
| Event header | 1920×622 (확인 필요) | 행사·공지 글 | 〃 |

규칙: 캡슐에는 **게임 그림과 제목(로고)만**. 리뷰 인용·수상·"할인" 같은 글자는 넣지 않는다(Valve 규칙). 도트는 정수 배율 nearest로만 키운다.

## 2. 글 (스킬 승인 후 작성)
- 짧은 설명: 서바이버류 히트작은 165~295자, 1~4문장, 절반은 명령형으로 시작 (`research/writing-patterns.md` 3-1절).
- 상세 설명: 760~2,000자, GIF 1~3개.
- 4개 언어(한·영·일·번체) 모두. 일본어·번체는 그 지역 웹소설 장르 말투 참고 (`research/webnovel-craft.md` 끝 절).
- AI 사용 공개 칸: `research/steam-ai-disclosure.md` 결정에 따름.

## 3. 태그 후보 (경쟁작 공통)
Action Roguelike · Bullet Heaven(탄막 천국) · Bullet Hell · Roguelite · Pixel Graphics · Dark Fantasy · 2D · Singleplayer — 20개 중 앞쪽 몇 개가 가장 중요. 상위 5개는 사용자와 정한다.

## 4. 영상
- 트레일러: 첫 몇 초에 게임 화면, 끝에 위시리스트 요청 (`research/video-references.md`).
- 스팀은 페이지 맨 앞 영상이 자동 재생 → 첫 장면이 곧 첫인상.

## 5. 페이지 공개와 함께 할 일
- 위시리스트 링크를 웹판 첫 화면·끝 화면, 모든 SNS 프로필, 고정 글에 넣기(링크는 X·Threads 본문 말고 첫 댓글).
- 방송·영상 가이드라인 페이지 공개 (`research/channels/press-events.md` 3절).
- r/survivorslikes 목록 등록 요청, 일본 「ゲーム配信規約データベース」 등록 (발송은 사용자 승인).
- 프레스킷 1페이지 + 보도자료(gamebiz는 영어로 받음).

출처: https://partner.steamgames.com/doc/store/assets · https://partner.steamgames.com/doc/store/assets/libraryassets · https://partner.steamgames.com/doc/store/assets/promos · https://forum.choiceofgames.com/t/for-hosted-games-authors-new-steam-image-sizes/157787 · https://noblesteedgames.com/blog/a-handy-guide-to-graphical-assets-on-your-steam-store-page

## 6. 경쟁작 헤더 캡슐 12개 관찰 (2026-12-02, VS·Brotato·Halls·Megabonk·바벨탑·차사·악귀를 베라!·20MTD·DRG:S·슬롯바운드·Hell Forge·ERLIK)
- 12개 모두 **그린 키아트 + 큰 로고**. 게임 화면을 그대로 쓴 캡슐은 없음(슬롯바운드는 도트풍 그림이지만 게임 화면은 아님).
- **빨강·주황·어두운 톤이 절반 이상**(Halls·바벨탑·Hell Forge·ERLIK·VS 배경) → '지옥' 소재로 빨강을 쓰면 묻힌다. 대비색(보라·흑백 등)이나 캐릭터 실루엣으로 구분할 여지.
- 국산 3종(차사·악귀를 베라!·슬롯바운드)도 헤더 로고는 **영어**.
- 가장 단순한 Brotato(회색 바탕 + 캐릭터 하나 + 로고)도 작은 크기에서 가장 또렷함 → 작은 캡슐(462×174)에서 읽히는지가 기준.
- 우리 쪽 메모: 게임 저장소에 키아트·로고 도구(`tools/steam_keyart.py`, `tools/steam_logo.py`)가 이미 있음. 먹이(새끼 늑대) → 마왕 대비를 한 장에 담는 구도가 정체성과 맞음 — 그림 결정은 사용자.
