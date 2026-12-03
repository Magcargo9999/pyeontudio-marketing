// 커뮤니티 글 계측 요약 — 브라우저 콘솔(해당 사이트 탭)에서 rows 배열에 돌린다.
// rows: corpus_collect.js가 만든 글별 지표(본문 문장은 없음).
// 반응 점수 = 추천×3 + 댓글 + 조회/200. 같은 달(글이 8개 미만이면 같은 해) 안에서 순위를 매겨
// 상위 25%와 하위 25%를 비교한다 — 오래된 글일수록 조회가 쌓이는 문제를 줄이려고.
window.__STATS = function(rows){
  const med=a=>{a=[...a].sort((x,y)=>x-y);return a.length?a[Math.floor(a.length/2)]:0;};
  const pct=a=>a.length?Math.round(100*a.reduce((x,y)=>x+y,0)/a.length):0;
  const reg=r=>{const m=[['f',r.fPct],['p',r.pPct],['u',r.uPct],['n',r.nPct]].sort((a,b)=>b[1]-a[1]);return m[0][0];};
  const F={
   chars:r=>r.chars, lines:r=>r.lines, paras:r=>r.paras, lineMed:r=>r.med, short:r=>r.short, tlen:r=>r.tlen, imgs:r=>r.imgs,
   '%존댓말주':r=>reg(r)==='f'?1:0,'%반말주':r=>reg(r)==='p'?1:0,'%음슴주':r=>reg(r)==='u'?1:0,'%명사형주':r=>reg(r)==='n'?1:0,
   '%인사':r=>r.greet,'%자기소개':r=>r.intro,'%개조식3+':r=>r.bullet>=3?1:0,'%소제목':r=>r.sect>=1?1:0,'%AI언급':r=>r.ai>=1?1:0,'%링크':r=>r.link>=1?1:0,
   '%질문끝':r=>r.qEnd,'%느낌표':r=>r.bang>=1?1:0,'%ㅋㅋ':r=>r.kk>=1?1:0,'%이모지':r=>r.emoji>=1?1:0,'%영상':r=>r.vids>=1?1:0,'%그림없음':r=>(r.imgs+r.vids)===0?1:0,
   '%제목숫자':r=>r.tNum,'%제목괄호':r=>r.tBr,'%제목질문':r=>r.tQ,'%300자이하':r=>r.chars<=300?1:0,'%1000자이상':r=>r.chars>=1000?1:0};
  const agg=rs=>{const o={n:rs.length,view:med(rs.map(r=>r.view)),rec:med(rs.map(r=>r.rec)),reply:med(rs.map(r=>r.reply))}; for(const [k,f] of Object.entries(F)) o[k]=k[0]==='%'?pct(rs.map(f)):med(rs.map(f)); return o;};
  const score=r=>r.rec*3+r.reply+r.view/200;
  const d=r=>{let s=String(r.date||'').replace(/\./g,'-'); if(/^\d{2}:\d{2}/.test(s)) s='2026-12-03'; return s;};
  const byM={}; for(const r of rows){(byM[d(r).slice(0,7)]=byM[d(r).slice(0,7)]||[]).push(r);}
  const groups={}; for(const [m,rs] of Object.entries(byM)){ const k=rs.length>=8?m:m.slice(0,4); (groups[k]=groups[k]||[]).push(...rs); }
  let top=[],bot=[]; for(const rs of Object.values(groups)){ if(rs.length<8) continue; rs.sort((a,b)=>score(a)-score(b)); const q=Math.max(1,Math.floor(rs.length/4)); bot.push(...rs.slice(0,q)); top.push(...rs.slice(-q)); }
  const years={}; for(const r of rows){const y=d(r).slice(0,4); years[y]=(years[y]||0)+1;}
  return {all:agg(rows), top:agg(top), bot:agg(bot), years};
};
