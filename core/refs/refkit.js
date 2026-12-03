// 인스타 레퍼런스 수집기 — 내장 브라우저의 인스타 탭 콘솔(javascript_tool)에서 쓴다.
// 작업 공간에서는 인스타에 직접 접속이 안 되므로, 브라우저가 받은 영상 조각을 base64로 넘겨 옮긴다.
//
// 쓰는 순서
// 1) 이 파일 내용을 한 번 localStorage에 넣는다: localStorage.setItem('__refkit', <이 파일의 KIT 문자열>)
// 2) 게시물로 이동 → eval(localStorage.getItem('__refkit')) → 몇 초 뒤 window.__out 확인(길이·화질별 스트림)
// 3) 저화질 영상 키와 소리 키(w=0)를 골라 window.__chunk(키, i)를 i=0..n-1로 부른다(한 번에 약 340KB).
//    결과가 커서 도구 결과 파일로 저장되는데, 150,000자보다 짧으면 대화에 그대로 붙으므로 '#'로 채운다.
// 4) 작업 공간에서 python3 reasm.py r1 영상키 소리키 → r1/ref.mp4
// 5) 고화질 프레임: eval(localStorage.getItem('__vsheet')) → await __vsheet('r1h', 1080키, [초...], 2, 540)
//    → python3 sheets.py 로 r1/hi_r1h.jpg 저장
// 6) python3 analyze.py r1 ... → 컷·1초 장면표·음량·박자·말소리(analysis.json, sheet_*.jpg)
//
// 사진 여러 장(카드뉴스) 게시물은 '다음' 버튼을 눌러 가며 img.currentSrc를 모아 같은 방식으로 붙여 보낸다.
// 받은 영상은 분석에만 쓰고 저장소에 넣지 않는다(out/ 아래에서 작업).

const KIT = `
window.__collect=async()=>{
 const sleep=ms=>new Promise(r=>setTimeout(r,ms));
 let v=null;for(let i=0;i<20&&!(v&&v.duration>0);i++){await sleep(500);const vs=[...document.querySelectorAll('video')];v=vs.find(x=>{const r=x.getBoundingClientRect();return r.width>100&&r.top<600&&r.bottom>100})||vs[0]}
 const D=v?v.duration:null;
 const meta=k=>(document.querySelector('meta[property="'+k+'"]')||{}).content||'';
 const names=[...new Set(performance.getEntriesByType('resource').map(e=>e.name).filter(n=>/cdninstagram\\.com\\/o1\\/v|fbcdn\\.net\\/o1\\/v/.test(n)))];
 const base=[...new Set(names.map(n=>{const u=new URL(n);u.searchParams.delete('bytestart');u.searchParams.delete('byteend');return u.toString()}))];
 window.__ref={};const streams=[];
 await Promise.all(base.map(async u=>{try{const b=await (await fetch(u)).arrayBuffer();const el=document.createElement('video');el.preload='metadata';el.src=URL.createObjectURL(new Blob([b],{type:'video/mp4'}));
  const dur=await new Promise(r=>{el.onloadedmetadata=()=>r(el.duration);el.onerror=()=>r(-1);setTimeout(()=>r(-2),4000)});
  if(D&&Math.abs(dur-D)<0.3){const key=new URL(u).pathname.split('/')[6].slice(0,10);window.__ref[key]=b;streams.push({key,kb:Math.round(b.byteLength/1024),w:el.videoWidth,h:el.videoHeight})}}catch(e){}}));
 streams.sort((a,b)=>a.kb-b.kb);
 window.__out={url:location.href,dur:D,vw:v&&v.videoWidth,vh:v&&v.videoHeight,desc:meta('og:description').slice(0,500),streams};
};
window.__chunk=(k,i,n=340000)=>{const b=window.__ref[k];const u=new Uint8Array(b.slice(i*n,(i+1)*n));let s='';for(let j=0;j<u.length;j+=0x8000)s+=String.fromCharCode.apply(null,u.subarray(j,j+0x8000));s='CH:'+k+':'+i+':'+Math.ceil(b.byteLength/n)+':'+btoa(s);return s.length<150000?s+'#'.repeat(150000-s.length):s};
window.__out=null;window.__collect();`;

const VSHEET = `window.__vsheet=async(tag,key,times,cols,w)=>{const el=document.createElement('video');el.muted=true;el.src=URL.createObjectURL(new Blob([window.__ref[key]],{type:'video/mp4'}));await new Promise(r=>el.onloadeddata=r);const h=Math.round(w*el.videoHeight/el.videoWidth);const rows=Math.ceil(times.length/cols);const c=document.createElement('canvas');c.width=cols*w;c.height=rows*h;const g=c.getContext('2d');for(let i=0;i<times.length;i++){el.currentTime=times[i];await new Promise(r=>el.onseeked=r);g.drawImage(el,(i%cols)*w,Math.floor(i/cols)*h,w,h)}let s='SHEET:'+tag+':'+c.toDataURL('image/jpeg',0.82);return s.length<150000?s+'#'.repeat(150000-s.length):s}`;
