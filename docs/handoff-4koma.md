# 인수인계: 인스타 4컷 만화 「지옥 근무일지」 (2026-12-10)

새 세션에서 4컷 만화 기획만 맡는다. 영상·글은 다른 세션.

## 1. 지금까지
- 사용자 요청(2026-12-09 21:29): 포케쇼 4컷처럼 썰렁한 느낌으로, 우리 게임 캐릭터 4컷을 인스타 카드로. **Claude가 콘티·구도·캐릭터를 주고 그림은 GPT가 그린다**
- 포케쇼(ポケ書, pokesho.com) 조사: 원본 그림은 사이트가 자동 읽기를 막아 못 봄. 장치 두 개만 가져옴 — 게임 규칙을 곧이곧대로 옮기기, 4컷을 사실 한 줄로 끝내기. 사용자가 좋아하는 편 갈무리를 주면 2차 분석 (`research/4koma-pokesho.md`)
- 콘티 1차 6편 (`games/hell-survive/comics/conti-01.md`)
- **1화 「다시 도전」 완성**(GPT 그림, `games/hell-survive/comics/ep01-final.png`) — 한 장 4컷, 글자까지 GPT가 그림. 사용자가 1화로 올리기로 함
- 캡션·해시태그 정함: 첫 줄 = 띠와 같게, `#인스타툰 #4컷만화 #게임툰 #도트그림 #인디게임`
- 음악: 시리즈 고정 테마곡 한 곡(가사 없는 잔잔한 로파이) — 사용자가 앱에서 고르는 중. 'sliverk' 토끼 그림 곡을 후보로 봄(확인 못 함)
- 연재 규모 판단: 탄탄하게 30~40화, 시즌 1 = 12화로 끊고 5화쯤 반응 보고 결정

## 2. 쓸 스킬·플러그인
| 이름 | 어디 | 쓰임 |
|---|---|---|
| **pyeon-4koma** | 저장소 `core/skills/pyeon-4koma/` (전달 파일 `pyeon-4koma.skill`) | 이 작업의 기준. 문법·순서·지시문·점검표·편 목록 |
| pyeon-post | 저장소 `core/skills/pyeon-post/` (전달 파일 `pyeon-post.skill`) | 대사·캡션 말투, 3-1절 웹소설 대사 규칙 |
| anti-ai-writing (플러그인, 설치됨) | — | 캡션 구조 검토(엄격 검토, 글 구조만) |
| social-media-skills (플러그인, 설치됨) | `carousel-writer` · `caption-writer` · `hashtag-strategy` | 카드 게시물·캡션·태그 참고(우리 규칙과 부딪히면 우리 규칙) |
| 점검기 | `python3 core/skills/lint.py hell-survive instagram 파일` | 대사·캡션 오류 0 |

## 3. 다음 할 일
1. 1화 반응 받기(48시간 뒤) → 반응 기록표 「편튜디오 반응 기록표」 형식 '4컷 만화'
2. 2화 고르기: 제안 순서 1 → 5(다수결) → 3 → 6 → 2 → 4. 콘티를 1화 형식(한 장, 글자 포함)으로 손보고 GPT 지시문과 함께 사용자에게
3. 소재만 있는 8개(`pyeon-4koma/references/episodes.md`)로 7~12화 콘티
4. 사용자 결정 대기: 테마곡 이름 · ④편(숨은 진화 조건) 공개 여부 · 지하 1층 잡몹의 도감 이름 · 인스타 AI 표시

## 4. 지킬 것 (저장소 CLAUDE.md 요약)
- 게임 규칙·이름은 `games/hell-survive/facts.md`에서만. 게임 저장소는 읽기만
- 게시·예약은 사용자가 그 건을 시킬 때만
- 결정이 바뀌면 `docs/pipeline.md`와 claude.ai 프로젝트 문서 「마케팅 파이프라인 설계서」 같이 고침
- 커밋: `-c user.name="Magcargo9999" -c user.email="gyubinpyeon@gmail.com"`, 한국어 한 줄

## 5. 새 세션 첫 문장 (복사해서)
```
인스타 4컷 만화 「지옥 근무일지」 담당 세션이야. 마케팅 저장소 Magcargo9999/pyeontudio-marketing 를 붙이고 docs/handoff-4koma.md 와 core/skills/pyeon-4koma/SKILL.md 부터 읽어. 그다음 2화 콘티랑 GPT 지시문 줘.
```
