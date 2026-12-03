// 커뮤니티 글 계측기 — 해당 사이트 탭의 브라우저 콘솔에서 돌린다(같은 출처 fetch).
// 본문 문장은 저장하지 않는다. 글마다 구조 지표(길이·줄·말투 끝맺음 비율·개조식·소제목·인사·
// 자기소개·AI 언급·링크·느낌표·ㅋㅋ·이모지·그림·영상)와 반응(조회·추천·댓글)만 남긴다.
//
// ★ 속도: 글 하나에 1.1초 이상 쉰다. 디시는 2026-12-03에 동시 3개·0.25초 간격으로 불렀다가
//   이 컴퓨터 접속이 막혔다(빈 응답 200). 디시는 글 하나당 4~5초, 목록은 5초 이상 쉰다.
//
// 사이트별 선택자 (2026-12-03 확인)
//  디시(갤러리)  목록 /mgallery/board/lists/?id=<갤>&list_num=100&page=N[&search_head=H][&exception_mode=recommend]
//               행 tr.ub-content(.gall_subject .gall_tit a .gall_date[title] .gall_count .gall_recommend .reply_num)
//               본문 /mgallery/board/view/?id=<갤>&no=<번호> → .write_div
//  아카라이브    목록 /b/indiegame?category=<분류>&p=N → a.vrow:not(.notice) (.col-view .col-rate .comment-count time)
//               본문 /b/indiegame/<번호> → .article-content
//  루리웹        목록 /mobile/board/300034?page=N → tr.table_body (.id .divsn .subject .hit .recomd .time)
//               본문 /mobile/board/300034/read/<번호> → .view_content
//  인벤 AI팟벤   목록 /board/party/6568?category=창작&p=N → tr (제목 [창작])
//               본문 /board/party/6568/<번호> → #powerbbsContent

window.__T = function (el) { // DOM → 줄바꿈 살린 글
  let out = ''; const BL = /^(P|DIV|BR|LI|H[1-6]|TR|TABLE|UL|OL|BLOCKQUOTE|PRE|SECTION|ARTICLE)$/;
  (function walk(n) {
    for (const c of n.childNodes) {
      if (c.nodeType === 3) out += c.nodeValue;
      else if (c.nodeType === 1) {
        const t = c.tagName; if (t === 'SCRIPT' || t === 'STYLE' || t === 'NOSCRIPT') continue;
        if (t === 'BR') { out += '\n'; continue; }
        const b = BL.test(t); if (b) out += '\n'; walk(c); if (b) out += '\n';
      }
    }
  })(el);
  return out.replace(/ /g, ' ');
};

window.__M = function (text, el) { // 글 → 지표 (문장은 돌려주지 않는다)
  const raw = text.split('\n').map(s => s.trim()).filter(s => !/dc official App$/.test(s));
  const L = raw.filter(s => s);
  const n = L.length; const lens = L.map(s => s.replace(/\s/g, '').length).sort((a, b) => a - b);
  const chars = lens.reduce((a, b) => a + b, 0);
  let paras = 0, inP = false; for (const s of raw) { if (s) { if (!inP) { paras++; inP = true; } } else inP = false; }
  const end = s => s.replace(/[\s.!?~…ㅋㅎㅠㅜ^;:)\]"'”’]+$/, '');
  let f = 0, p = 0, u = 0, nn = 0;
  for (const s of L) {
    const e = end(s); if (!e) continue;
    if (/(습니다|습니까|니다|세요|에요|예요|해요|어요|아요|죠|네요|군요|래요|게요|나요|가요|까요|요)$/.test(e)) f++;      // 존댓말
    else if (/(음|함|임|됨|짐|봄|옴|줌|씀|듯|같음|있음|없음|했음|됐음)$/.test(e)) u++;                                // 음슴체
    else if (/(다|냐|니|자|지|네|군|라|어|아|야|게|데|걸|까|나)$/.test(e)) p++;                                         // 반말
    else nn++;                                                                                                       // 명사형·목록
  }
  const tot = f + p + u + nn || 1; const all = L.join('\n');
  return {
    chars, lines: n, paras, med: lens[Math.floor(n / 2)] || 0, max: lens[n - 1] || 0,
    short: n ? Math.round(L.filter(s => s.replace(/\s/g, '').length <= 30).length / n * 100) : 0,
    fPct: Math.round(f / tot * 100), pPct: Math.round(p / tot * 100), uPct: Math.round(u / tot * 100), nPct: Math.round(nn / tot * 100),
    bullet: L.filter(s => /^([-•·*▪▫◦]|[0-9]+[.)]\s|[①-⑩])/.test(s)).length,
    sect: L.filter(s => /^[■□▶▷●○◆◇★☆【]/.test(s) || /^\[[^\]]{1,20}\]$/.test(s)).length,
    greet: /안녕하세요|안녕하십니까|반갑습니다|ㅎㅇ|하이/.test(L.slice(0, 2).join(' ')) ? 1 : 0,
    intro: (/(입니다|이에요|예요)\s*[.!]?$/.test(L[0] || '') || /(입니다|이에요|예요)\s*[.!]?$/.test(L[1] || '')) ? 1 : 0,
    ai: (all.match(/(AI|인공지능|GPT|지피티|클로드|Claude|제미나이|Gemini|커서|Cursor|코덱스|Codex|미드저니|Midjourney|Suno|수노|바이브\s?코딩|생성형)/g) || []).length,
    link: (all.match(/https?:\/\//g) || []).length, qEnd: /\?\s*$/.test(L[n - 1] || '') ? 1 : 0,
    qCount: (all.match(/\?/g) || []).length, bang: (all.match(/!/g) || []).length, kk: (all.match(/[ㅋㅎ]{2,}/g) || []).length,
    emoji: (all.match(/[\u{1F300}-\u{1FAFF}☀-➿]/gu) || []).length,
    imgs: el ? el.querySelectorAll('img').length : 0, vids: el ? el.querySelectorAll('video,iframe,embed').length : 0,
  };
};

// 제목은 저장하지 않고 특징만: 길이·숫자·물음표·괄호·ㅋㅋ·느낌표
window.__titleFeats = t => ({ tlen: t.length, tNum: /\d/.test(t) ? 1 : 0, tQ: /\?/.test(t) ? 1 : 0, tBr: /[\[\(【]/.test(t) ? 1 : 0, tKk: /[ㅋㅎ]{2,}/.test(t) ? 1 : 0, tBang: /!/.test(t) ? 1 : 0 });

// CSV로 내보내기 (research/data/ 형식)
window.__CSV = rows => {
  const F = ['src', 'no', 'date', 'view', 'rec', 'reply', 'tlen', 'tNum', 'tQ', 'tBr', 'chars', 'lines', 'paras', 'med', 'max', 'short', 'fPct', 'pPct', 'uPct', 'nPct', 'bullet', 'sect', 'greet', 'intro', 'ai', 'link', 'qEnd', 'qCount', 'bang', 'kk', 'emoji', 'imgs', 'vids'];
  const norm = d => { d = String(d || '').replace(/\./g, '-'); return /^\d{2}:\d{2}/.test(d) ? new Date().toISOString().slice(0, 10) : d.slice(0, 10); };
  return F.join(',') + '\n' + rows.map(r => F.map(f => f === 'date' ? norm(r.date) : r[f]).join(',')).join('\n');
};
