// 제목 주제 계측 요약 — 해당 사이트 탭 콘솔에서 __TS.rows에 돌린다(제목은 저장하지 않고 주제 이름만 남김).
// 반응 백분위 = 같은 출처·같은 달 안에서 (추천×3 + 댓글 + 조회/200)의 순위(0~100). 50이 보통.
// 주제별: 비율(그 주제 글이 전체의 몇 %), 반응 백분위 중앙값, 상위 25% 안에 드는 비율.
window.__TOPSTAT = function(rows, names){
  const score=r=>r.rec*3+r.reply+r.view/200;
  const g={}; for(const r of rows){ const k=r.src+'|'+r.m; (g[k]=g[k]||[]).push(r); }
  for(const rs of Object.values(g)){ rs.sort((a,b)=>score(a)-score(b)); rs.forEach((r,i)=>r.pct=rs.length>1?Math.round(100*i/(rs.length-1)):50); }
  const med=a=>{a=[...a].sort((x,y)=>x-y);return a.length?a[Math.floor(a.length/2)]:null;};
  const out={n:rows.length, none:Math.round(100*rows.filter(r=>!r.topics.length).length/rows.length)};
  for(const t of names){ const rs=rows.filter(r=>r.topics.includes(t)); out[t]=[Math.round(100*rs.length/rows.length), rs.length, med(rs.map(r=>r.pct)), rs.length?Math.round(100*rs.filter(r=>r.pct>=75).length/rs.length):null]; }
  return out;
};
