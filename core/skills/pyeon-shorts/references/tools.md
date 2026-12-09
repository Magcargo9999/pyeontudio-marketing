# 도구 (저장소 루트에서 실행)

## 게임 빌드
게임 저장소에서 `python3 src/build.py` → `build/hell_survive.html`. 게임 코드는 고치지 않는다(읽기만).

## 판 찾기 (화면 없이, 빠름)
```bash
# 한 장면을 화면 없이 돌려 결과만 보기
python3 core/capture/scene_sim.py hell-survive <장면> <프레임 수> '<probe_js>' ['<per_frame_js>']
# 여러 판 몰아 돌리기(끊겨도 이어서) → jsonl
python3 core/capture/seed_search.py hell-survive out/seedbank/runN.jsonl f_wolf_monkey_1_30 f_snail_eye_2_30 … --jobs 2 --frames 4500
# 사람이 보는 표로
python3 core/capture/seed_bank.py out/seedbank/*.jsonl > games/hell-survive/seed-bank.md
```
- 장면 이름 `f_<캐릭터>_<마왕>_<난수>_<레벨>[_s<n>]` — 모든 캐릭터 해금, 레벨 L까지 자동 성장(카드 기준 `games/hell-survive/pick-rules.md`), 마왕방 입장 뒤 회피 봇으로 싸움. `_s<n>`은 앞 n프레임을 찍지 않음(게임만 진행)
- 캐릭터: wolf snail archer chimera lizard gun octo ghost twins fish · 마왕: monkey(지하 1층) eye(지하 2층) 등
- 한 판 약 25~60초(2개 동시). 120판 약 50분

## 촬영
```bash
python3 core/capture/capture.py hell-survive <장면> --size 3840x2160 --zoom 2 --sec <초> --out out/<폴더>
```
- 4K 한 장 약 1.1초. 15초 = 약 8분. 앞부분은 `_s<n>`·`skip`으로 건너뛴다
- 결과: `frames/%05d.jpg`(번호 = 원본 프레임), `audio.wav`(**0프레임부터** — 건너뛴 만큼 `-ss n/30`으로 맞출 것), `meta.json`(프레임마다 상태)
- 같은 판 재현: `_SEED2`(난수 고정 + 게임 자체 갱신 멈춤) · `_VCLOCK`(시계 고정) · 마왕방 입장 뒤 6초 대기. 화면 없이 돌린 결과와 프레임까지 같다

## 편집
| 도구 | 쓰임 |
|---|---|
| `core/shorts/edit.py <edl> <폴더>` | 세로 꽉 채움, 창 이동(정수 픽셀) |
| `core/shorts/split.py <edl> <폴더>` | 위·아래 비교, `half`·`pad` |
| `core/shorts/track.py <캡처> a b <폴더>` | 대상 따라가기 |
| `core/shorts/novel_cut.py <edl> <폴더>` | 웹소설 뷰어형(위 760 비움) |
| `core/shorts/novel.py <대본>` | 연재 한 편 전부(위 도구 + 글자층 + 표지 + 유튜브용 + 캡션) |
| `core/shorts/music.py 효과음.wav 음악.wav 출력.wav --offset s` | 게임 음악을 효과음 밑에 |
| `core/shorts/loud.py 입력 출력 -14` | 압축 → 이득 → 리미터 |
| `core/shorts/finish.sh <폴더> <구성 id> <결과.mp4>` | 글자층(Remotion, 투명 PNG) 겹치기 + -14 LUFS. `PROPS=`로 값 전달 |

- Remotion 구성(`core/shorts/src/Root.tsx`): 연재 `Novel`·`CoverNovel`·`CoverShock`(props로), 예전 편 `Ep01Overlay`·`Ep02bOverlay`·`Mob01Overlay`·`Ep03/04Overlay`·각 Cover
- 표지 한 장: `npx remotion still <구성> out.png --props=<json>` (core/shorts 안에서)

## 확인
```bash
ffprobe -v error -show_entries format=duration:stream=codec_type,width,height,r_frame_rate -of csv=p=0 결과.mp4
ffmpeg -i 결과.mp4 -af ebur128 -f null - 2>&1 | grep "I:"          # 통합 음량
ffmpeg -ss 1 -i 결과.mp4 -frames:v 1 확인.png                        # 프레임 뽑아 눈으로
python3 core/skills/lint.py hell-survive instagram 캡션.txt          # 캡션 점검
```
- 장면표: 1초 간격으로 프레임을 뽑아 이어 붙인 한 장(휴대폰 절반 크기판도 같이)
