# 웹 데모 링크 (2026-12-03)

- 데모 주소: https://preytodemonlord.org (2026-12-03 공개, v10.78 + 폼 링크. 처음 만든 `prey-to-demonlord` 프로젝트는 재업로드가 안 돼 새 프로젝트로 옮김)
- 의견·버그 제보 구글 폼(익명 — 이메일 수집 안 함, 로그인 필요 없음, 링크 있는 누구나):
  - 응답 주소: https://docs.google.com/forms/d/e/1FAIpQLSdB0eCTsXMxtdCdLQHS8dYSp7CuPJXpFI_O8kqeyaPpjgdHCg/viewform
  - 편집: https://docs.google.com/forms/d/1b5_Lv0zTqQ8I1mQOrzt9WEfPJLzhN07Zm00NcR4cu7c/edit
  - 질문: 종류(피드백/버그/기타, 선택) `entry.1966576633` · 내용(장문, 필수) `entry.372107745` · 환경(게임이 채움) `entry.1375444046`
- 데모 빌드에 넣을 값:
  ```js
  DEMO_LINKS = {
    form: 'https://docs.google.com/forms/d/e/1FAIpQLSdB0eCTsXMxtdCdLQHS8dYSp7CuPJXpFI_O8kqeyaPpjgdHCg/viewform?usp=pp_url',
    formEnv: 'entry.1375444046',   // 버전 · 브라우저 · 현재/최고 층 · 캐릭터 (개인 정보 없음)
    formKind: 'entry.1966576633',  // [버그 제보]로 열면 '버그' 미리 선택
    donate: ''                     // 후원은 보류(토스 링크 막힘) — 비면 버튼 줄 숨김
  }
  ```
