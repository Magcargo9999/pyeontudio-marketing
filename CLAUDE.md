# 편튜디오 마케팅 저장소 — 작업 규칙

편튜디오 게임들의 홍보 작업(조사, 글쓰기 스킬, 영상 캡처, 주간 패키지, 기록)을 모아 두는 비공개 저장소.
**작업 전에 `docs/pipeline.md`(설계서)를 먼저 읽는다.** 답변은 한국어로 짧게.

## 꼭 지킬 것

1. 홍보글은 글쓰기 스킬 `core/skills/pyeon-post/SKILL.md`(v1.0, 2026-12-09 승인)대로 쓴다. 숏폼 영상은 `core/skills/pyeon-shorts/SKILL.md`(v1.0)대로 만든다. 게시는 주간 목록 승인(5번).
2. 게임 수치·이름은 `games/<게임>/facts.md`에서만 가져온다. [미확인]·[차이] 항목은 쓰기 전에 게임 저장소로 확인한다.
3. 게임 저장소(예: Magcargo9999/hell-survive)는 읽기만 한다. 이 저장소 작업 때문에 게임 코드를 고치지 않는다.
4. 도트 그림은 수정·재색칠 금지. 확대는 정수 배율 nearest만.
5. 계정에 남는 행동(게시·예약·댓글·가입·결제·메일)은 사용자가 시킬 때만 한다. 게시·예약은 월요일에 사용자가 그 주 게시 목록(영상·캡션·채널·시각)을 한 번에 승인하면 그 목록대로만 올리고 예약한다(Buffer·틱톡 스튜디오·유튜브 스튜디오, 2026-12-15 사용자). 목록에 없는 게시와 댓글·가입·결제·메일은 건별. 요일·채널은 `docs/posting-plan.md`.
6. 조사 기록(`research/`)에는 출처 링크와 확인 날짜를 적고, 확인 못 한 것은 그렇게 적는다. 웹소설·기사 문장을 옮겨 적지 않는다.
7. 영상 파일(mp4)과 캡처 프레임은 커밋하지 않는다(`out/`은 .gitignore). 결과물은 사용자에게 파일로 보낸다.
8. 결정이 바뀌면 `docs/pipeline.md`를 고치고, 그 사본인 claude.ai 프로젝트 문서 "마케팅 파이프라인 설계서"도 같이 고친다.

## 폴더

```
core/capture/     캡처 엔진(capture.py) · 영상 조립(assemble.py) — 모든 게임 공용
core/refs/        레퍼런스 영상 수집(refkit.js, 내장 브라우저) · 조립(reasm.py) · 분석(analyze.py)
core/skills/      글쓰기 스킬 pyeon-post(v1.0) · 숏폼 스킬 pyeon-shorts(v1.0) · 점검기 lint.py · 계측기
core/templates/   주간 패키지 틀, 기록표 열 정의
research/         조사 기록 (주제별 파일)
games/<게임>/     facts.md · voice.md · video/adapter.py(장면) · weekly/<연-주차>/
docs/pipeline.md  설계서
```

## 영상 캡처

```bash
# 게임 빌드가 먼저 있어야 한다 (hell-survive: python3 src/build.py → build/hell_survive.html)
python3 core/capture/capture.py hell-survive wolf_prey --size 1080x1920 --sec 15
python3 core/capture/assemble.py out/hell-survive/wolf_prey/frames out/hell-survive/wolf_prey/clip.mp4
```
- 새 게임은 `games/<게임>/video/adapter.py`에 URL · READY · HELP · RESOLVE · SCENES를 정의하면 된다.
- 15초 세로 클립 캡처에 약 2분 (1080×1920, 프레임당 약 0.22초). `--zoom 2`면 약 2배 더 걸림.
- **세로 쇼츠는 `--zoom 2`가 기본**(정수 2배 — 캐릭터·글자가 휴대폰에서 보임). 자막은 `--cap-y 0.30`(게임 위쪽 안내문과 안 겹침).
- 게임 소리(WebAudio)는 캡처할 때 같이 녹음된다(`audio.wav`, adapter의 `AUDIO='webaudio'`). assemble.py가 자동으로 붙인다. 끄려면 `--no-audio`.
- 자막·끝 화면: `assemble.py --cap "0-3:문구" --end "제목|한 줄"` (도트 글꼴, 문구는 스킬 승인 전엔 임시).
- 스팀 행사·공지 그림: `python3 core/capture/event_cover.py 프레임.jpg 결과.png --size 800x450 --title "제목"` (헤더는 `--size 1920x622`)
- 바둑판(캐릭터 여러 명): `python3 core/capture/grid.py 결과.mp4 --cols 2 a.mp4 b.mp4 ...` (같은 크기로 찍은 클립만, 크기 변경 없음)
- 장면 잇기(트레일러): `python3 core/capture/concat.py 결과.mp4 --fade 0.15 a.mp4@0.5-4 b.mp4@1-3 ...` (같은 크기만, 구간은 초). 가로 트레일러 순서는 content-bank 끝 절
- 소재 목록: `games/<게임>/content-bank.md`
- **새 쇼츠(2026-12-03~)**: 가로로 찍고 세로로 오려내기(`--size 3840x2160 --zoom 2` → 1080×1920 크롭, 크기 변경 없음) → Remotion 합성 → Motion Reel 방식 비평(장면표 3회 이상, 점수 8). 도트 자막은 쓰지 않는다. 기준 `research/shortform-refs.md`·`shortform-knowhow.md`, 첫 작품 `games/hell-survive/video/ep01-wolf-shotlist.md`
  ```bash
  python3 core/shorts/edit.py out/ep1/edl.json out/ep1/vN          # 오려내기·창 이동·컷·소리 잇기 (무손실 base.mkv + base.wav)
  core/shorts/finish.sh $PWD/out/ep1/vN Ep01Overlay $PWD/out/ep1/vN/x.mp4   # Remotion 글자층(투명 PNG) 겹치기 + -14 LUFS
  ```
  - Remotion 프로젝트 `core/shorts/` (글자층 `src/Overlay.tsx`, 장면·문구 `src/ep01.json`). 글꼴은 `@fontsource/hahmlet`(제목)·`@fontsource/ibm-plex-sans-kr`(보조), `npm i`만 하면 된다. 게임 화면 흐름은 한 방향·일정 속도(장면마다 방향 바꾸지 않기). 브라우저는 Playwright Chromium(`remotion.config.ts`)
  - 위·아래 비교: `core/shorts/split.py`(두 캡처 1080x960씩, `half` 컷은 정확히 1/2 픽셀). 대상 따라가기: 장면 `meta`(프레임마다 화면 좌표) → `core/shorts/track.py`. 편집에서 버릴 구간은 장면 `skip`으로 찍지 않음
  - **같은 판 재현은 `_SEED2`(난수 고정 + 게임 자체 화면 갱신 멈춤 `__noRaf`)로.** 갱신이 돌면 캡처 사이 실제 시간만큼 난수를 써서 판이 갈라진다(2026-12-05 확인)
  - 루트 비교는 난수 고정 장면(`adapter.py`의 `_SEED`, `ep1_*`)으로 같은 판에서 찍는다. 캡처 장당 약 1.1초(4K)
- 전/후 비교(위·아래): `python3 core/capture/compare.py 위.mp4 아래.mp4 결과.mp4 --top "먹이" --bottom "마왕"`

## 주간 입력

```bash
python3 core/weekly_input.py hell-survive --since 2026-11-25 --write   # → games/<게임>/weekly/<연-주차>/input.md
```
- 게임 저장소 커밋·CHANGELOG에서 그 주 변경점과 홍보 후보(●)를 뽑는다(낱말 추정 — 사람이 확인). 설정은 `games/<게임>/weekly/config.json`.

## 원고 점검

```bash
python3 core/skills/lint.py hell-survive x 원고.txt   # 채널: x threads instagram shorts_title reddit_title dc community note bahamut
```
- 길이(X 가중)·본문 링크·게임 용어(`games/<게임>/lint_terms.json`)·facts.md에 없는 숫자·미끼 문구·AI 고지를 잡는다. 오류가 있으면 내보내지 않는다.

## 커뮤니티 글 계측 (글쓰기 스킬 버전업 재료)
- 계측기 `core/skills/corpus_collect.js`를 해당 사이트 탭 콘솔에서 돌린다. 본문 문장·제목은 저장하지 않고 지표만. 요약 `corpus_stats.js`/`corpus_stats.py`, 기록 `research/post-corpus.md`.
- **속도 지킬 것**: 글 하나에 1.1초 이상, 디시는 4~5초(2026-12-03 동시 3개로 불렀다가 접속이 막힘).

## 커밋

- 작성자: `-c user.name="Magcargo9999" -c user.email="gyubinpyeon@gmail.com"`
- 메시지는 한국어 한 줄로 무엇을 했는지.
  - split.py 컷에 `"pad": n`을 주면 그 컷 끝 장면을 n프레임 멈춰 둔다(끝 화면 밑. 게임 결과 창이 뜨기 전에 끊을 때)
  - 웹소설 뷰어형(위 760 뷰어 + 아래 게임): `core/shorts/novel_cut.py`(EDL 컷마다 src·a·b·x·y) + 글자층 `NovelOverlay`(줄 종류 line·sys·log·big). 3편 `games/hell-survive/video/ep03_make.py`
