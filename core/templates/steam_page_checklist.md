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

### 3-1. 경쟁작 실제 태그 (스팀 상점 '인기 사용자 태그' 앞 12개, 2026-12-02 확인)
| 게임 | 가격(US) | 앞쪽 태그 |
|---|---|---|
| Vampire Survivors | $4.99 | Action Roguelike · Bullet Hell · Roguelite · Pixel Graphics · Vampires · 2D |
| Megabonk | $9.99 | Bullet Heaven · Action Roguelike · Roguelike · Roguelite · Indie · Bullet Hell |
| Halls of Torment | $6.66 | Action Roguelike · Roguelite · Bullet Hell · Pixel Graphics · **Dark Fantasy** · Action RPG |
| Brotato | $4.99 | Roguelike · Singleplayer · Bullet Hell · Action Roguelike · Local Co-Op · Bullet Heaven |
| 20 Minutes Till Dawn | $4.99 | Action Roguelike · Bullet Hell · Survival · Roguelite · Shoot 'Em Up · Top-Down Shooter |
| Death Must Die | $6.99 | Early Access · Action Roguelike · Bullet Hell · Roguelite · Pixel Graphics · RPG |
| HoloCure | 무료 | Pixel Graphics · Bullet Heaven · Anime · Action Roguelike · Bullet Hell · **Cute** |
| Soulstone Survivors | $14.99 | Bullet Heaven · Action Roguelike · Roguelite · Bullet Hell · Action RPG · Roguelike |
| DRG: Survivor | $27.96 | Dwarves · Action Roguelike · Bullet Heaven · Roguelite · Bullet Hell · Top-Down Shooter |
| Hell Forge | $3.99 | Casual · Roguelike · Roguelite · 2D · Pixel Graphics · Dark Fantasy |
| Hell Survivors | $7.99 | Early Access · Action Roguelike · Bullet Hell · Shoot 'Em Up · Top-Down Shooter · Roguelite |
| Slotbound | $9.99 | Strategy · **Artificial Intelligence** · Auto Battler · Roguelike · Pixel Graphics · Roguelite |
- 사용자 태그는 플레이어가 붙인다. **슬롯바운드는 AI 사용 공개 뒤 플레이어들이 'Artificial Intelligence' 태그를 2번째로 올렸다** → AI 공개 시 이 태그가 붙을 수 있음을 감안(`research/steam-ai-disclosure.md`).
- 장르 핵심 4개(Action Roguelike · Bullet Heaven · Bullet Hell · Roguelite)는 거의 모두 공통 — 이걸로는 구별이 안 된다. 구별은 5번째 이후 태그가 한다(Vampires · Dwarves · Anime · Dark Fantasy).

### 3-2. 우리만의 태그 칸 — 스팀 태그 조합별 게임 수 (출시·미출시 게임 포함, 2026-12-02)
| 조합 | 게임 수 |
|---|---|
| Bullet Heaven 전체 | 1,883 |
| + Pixel Graphics | 708 |
| + Dark Fantasy | 306 |
| + Cute | 261 |
| + Demons | 99 |
| + Mythology | 52 |
| + Boss Rush | 47 |
| + Demons + Pixel | 37 |
| **+ Villain Protagonist** | **6** (출시작 중 리뷰 많은 건 Be My Horde 1,453개·83%뿐) |
| Action Roguelike + Villain Protagonist | 30 |
- 게임 소재와 맞는 태그: **Villain Protagonist**(먹이가 마왕이 됨 — 거의 빈 칸), **Demons**, **Mythology**(불교·그리스·이집트 지옥 겹침), **Boss Rush**(보스 러시 모드), **Cute**(초반 작고 귀여운 주인공 — 톤앤매너 문서), Dark Fantasy.
- 제안(결정은 사용자): 앞 5개 = Bullet Heaven · Action Roguelike · Pixel Graphics · Villain Protagonist · Dark Fantasy, 뒤에 Roguelite · Bullet Hell · Demons · Mythology · Boss Rush · Cute · 2D · Singleplayer.
- 국산 참고: **스컬(Skul: The Hero Slayer)** 도 'Action Roguelike + Villain Protagonist' 30개 안에 있음(마왕 편 해골이 용사를 치는 설정, 리뷰 9,723개·92% 영어 기준, 11개 언어). 장르는 다르지만 '작은 약자 쪽 주인공이 마왕 편'이라는 소재는 국내 선례가 있다.
- 같은 칸의 새 경쟁작(최근 출시, 지옥·악마 소재) — 가격(US)·리뷰(2026-12-02):
  | 게임 | 출시 | 가격 | 리뷰 | 우리와 겹치는 점 |
  |---|---|---|---|---|
  | Send Them to Hell | 2026-10-27 | $9.99 | 46개 95% | 제목에 Hell, 악마 사냥, Dark Humor |
  | ERLIK | 2026-11-04 | — | 41개 97% | 튀르크 신화 지옥, Pixel·Dark Fantasy·Mythology(우리 태그 후보와 거의 같음), 21개 언어 |
  | DREADMARCH | 2026-05-28 | $4.99 | 24개 79% | Dark Fantasy, 16개 언어 |
  | Letifer | 2026-01-14 | $4.99 | 74개 79% | 악마, 영어만 |
  | 차사 CHASA (국산) | 2026-11-26 | $9.99 | 56개 82% | 저승사자(한국 신화), 5개 언어 |
  | 악귀를 베라! Akgwi Slash (국산) | 2026-11-07 | $7.99 | 20개 100% | 악귀(한국 신화), 5개 언어 |
  - 낱말 검색(Bullet Heaven 태그 안, 2026-12-02): 'prey' 2개 · 'devour' 8개 · 'evolution' 30개 · 'evolve' 68개 → 영어 제목의 **Prey**와 '포식(devour)'은 거의 빈 낱말, 'evolve'는 흔함. 영어 짧은 설명·태그 문구에서 evolve보다 prey/devour 축이 덜 겹침.
  → 2026년 하반기에만 '지옥·악마·신화 + 서바이버류'가 6개. 우리 구별점은 **'우리가 악마(마왕)가 된다'(Villain Protagonist)와 먹이→마왕 진화**이지 '지옥' 자체가 아님.
출처: https://store.steampowered.com/tagdata/populartags/english · 각 게임 상점 페이지 · https://store.steampowered.com/search/?tags=723991,11333 (태그 id: Bullet Heaven 723991, Villain Protagonist 11333, Demons 9541, Mythology 16094, Boss Rush 11095)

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

## 7. 페이지 공개 뒤 스팀 안에서 할 일 (2026-12-02 확인)
- **출시 최소 2주 전에는 Coming Soon 페이지가 떠 있어야 함**(신규 제품 규칙). 우리 계획(1월 공개 → 여름 출시)은 문제없음.
- **개인 캘린더(Personal Calendar)** 노출은 '정확한 출시일'이 적힌 Coming Soon 페이지만 대상 → 출시일을 정하면 '2027 3분기' 같은 표기보다 정확한 날짜로 바꾸는 시점을 계획.
- **소식(이벤트·공지) 글**: 상점 페이지엔 최근 공지 2개가 보이고, 홈 '새 소식'엔 1~2개만 보이게 두라는 Valve 권고(오래된 글이 쌓이면 무시당함). 팔로워·보유자가 봄 → 개발 진행·새 그림을 정기적으로. 그림은 `core/capture/event_cover.py`.
- **데모를 내도 위시리스트·팔로워에게 알림이 가지 않음** → 데모 공개 날 스팀 소식 글 + 모든 채널 공지를 따로 해야 함(How To Market A Game).
- 태그는 몇 주 단위로 바꿔 보고 방문·위시리스트 변화를 본다(태그 정리 뒤 하루 방문 400 → 1,000 사례, gamedeveloper 기고 — 오래된 1개 사례).
- 경쟁작 위시리스트 어림: 출시 전 게임의 위시리스트 ≈ 스팀 커뮤니티 팔로워 × 4~6 (gamedeveloper 기고, 오래된 경험칙 — 참고만).
출처: https://partner.steamgames.com/doc/store/coming_soon · https://partner.steamgames.com/doc/marketing/visibility/personalcalendar · https://partner.steamgames.com/doc/marketing/event_tools/visibility · https://partner.steamgames.com/doc//marketing/event_tools · https://howtomarketagame.com/?p=2985 · https://gamedeveloper.com/business/marketing-an-upcoming-steam-game
