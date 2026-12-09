# 세션 나누기 (2026-12-09 결정)

한 대화에 영상·글·분석이 다 섞이면 대화가 길어져 앞일이 요약으로 줄어든다. 그래서 일을 세 세션으로 나눈다.
세 세션은 같은 저장소(Magcargo9999/pyeontudio-marketing)와 같은 설계서(`docs/pipeline.md`)를 쓴다. **작업 시작 전에 `git pull`, 끝나면 커밋·푸시.** 그러면 서로 덮어쓰지 않는다.

| 세션 | 맡는 일 | 손대지 않는 것 |
|---|---|---|
| 🎬 영상 | 판 찾기·캡처·편집·표지·플랫폼별 버전(인스타·쇼츠·틱톡·유튜브용 표지 프레임) | 문구를 새로 짓지 않음 — 대본 파일(`games/<게임>/series/*.json`)의 문구를 쓴다 |
| ✍️ 글 | 글쓰기 스킬 `core/skills/pyeon-post`(버전업 포함)·커뮤니티 글·캡션·웹소설 대본 문구 | 영상 렌더링 |
| 📊 분석·운영 | 레퍼런스 분석(`research/`)·반응 기록표·주간 계획·예약 작업 | 영상·글 제작 |

세션 사이 주고받는 것은 파일로: 영상 세션 ⇄ 글 세션은 **대본 파일**, 분석 세션 → 나머지는 **설계서의 이번 주 결정**과 `research/`.

---

## 새 프로젝트 지침 (claude.ai 프로젝트의 '지침' 칸에 붙여 넣기)

```
편튜디오 홍보 작업 프로젝트. 게임: 「먹이에서 마왕까지」(웹 데모 preytodemonlord.org).
- 작업 저장소: Magcargo9999/pyeontudio-marketing (비공개). 게임 저장소 Magcargo9999/hell-survive는 읽기만.
- 시작할 때: 저장소를 붙이고 git pull → CLAUDE.md와 docs/pipeline.md를 먼저 읽는다. 세션 역할은 docs/sessions.md.
- 이 대화가 어느 세션(영상/글/분석)인지 첫 메시지로 정한다. 자기 역할 밖의 일은 해당 세션으로 넘기고 파일로 남긴다.
- 게임 수치·이름은 games/hell-survive/facts.md에서만. 홍보 문구는 core/skills/pyeon-post/SKILL.md대로.
- 게시·예약·댓글·가입·결제·메일은 사용자가 그 건을 시킬 때만.
- 결정이 바뀌면 docs/pipeline.md를 고치고 이 프로젝트 문서 "마케팅 파이프라인 설계서"도 같이 고친다.
- 커밋: -c user.name="Magcargo9999" -c user.email="gyubinpyeon@gmail.com", 한국어 한 줄.
- 답변은 한국어로 짧게.
```

## 세션 시작 문구 (각 세션의 첫 메시지로)

**🎬 영상 세션**
```
영상 세션이야. pyeontudio-marketing 저장소 붙이고 git pull, CLAUDE.md·docs/pipeline.md·docs/sessions.md 읽어.
웹소설 연재는 games/hell-survive/series/ 대본 파일로 만든다(core/shorts/novel.py). 판 찾기는 core/capture/seed_search.py, 결과는 games/hell-survive/seed-bank.md.
준비되면 지금 연재 상태와 다음 편 후보 판을 알려 줘.
```

**✍️ 글 세션**
```
글 세션이야. pyeontudio-marketing 저장소 붙이고 git pull, CLAUDE.md·docs/pipeline.md·docs/sessions.md·core/skills/pyeon-post/SKILL.md 읽어.
기준 예시는 games/hell-survive/drafts/test-04-devlog-voice.txt. 원고는 lint.py와 anti-ai-writing 엄격 검토를 거친다.
준비되면 이번 주 커뮤니티 글 소재 후보를 알려 줘.
```

**📊 분석·운영 세션**
```
분석·운영 세션이야. pyeontudio-marketing 저장소 붙이고 git pull, CLAUDE.md·docs/pipeline.md·docs/sessions.md 읽어.
반응 기록표(games/hell-survive/insights.md에 시트 링크)와 주간 루틴(docs/pipeline.md '주간 루틴')을 맡아.
준비되면 지난주 기록 중 비어 있는 칸을 알려 줘.
```

## 주의
- 새 claude.ai 프로젝트의 기억은 프로젝트 설정에 따라 이 프로젝트(hellsv)와 따로일 수 있다. 필요한 결정은 전부 저장소 문서에 있으니 기억에 기대지 않는다.
- 같은 파일을 두 세션이 동시에 고치지 않는다. 겹칠 땐 먼저 푸시한 쪽 기준으로 pull 후 다시 고친다.
