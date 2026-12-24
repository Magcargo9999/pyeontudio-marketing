"""먹이에서 마왕까지 — 캡처용 연결 설정.

게임 빌드: hell-survive 저장소에서 `python3 src/build.py` 로 만든 build/hell_survive.html.
다른 위치면 환경 변수 HELL_SURVIVE_BUILD 에 파일 경로를 넣는다.
장면 JS는 게임 저장소 tools/steam_trailer.py · tools/h301.py 의 방식을 옮긴 것이다 (게임 코드는 건드리지 않는다).
"""
import os
import json
import re

_BUILD = os.environ.get('HELL_SURVIVE_BUILD', '/home/claude/magcargo9999/hell-survive/build/hell_survive.html')
URL = _BUILD if _BUILD.startswith(('http://', 'https://', 'file://')) else 'file://' + _BUILD
READY = 'window.__G && __G.ready'

# 테스트 훅 (hell-survive/tools/h301.py 와 같은 내용)
HELP = """()=>{const G=__G;window.__rt=1;window.__fin=0;
 const cond=()=>{const P=G.P;if(P.lvl>=3){P.up.thirst=Math.max(1,P.up.thirst||0);P.up.speed=Math.max(2,P.up.speed||0);P.up.heart=Math.max(2,P.up.heart||0);P.lavaT=Math.max(5,P.lavaT);P.poisoned=true;P.bugF0=true;P.low10=true;P.taken10=Math.max(P.taken10||0,9999);}};
 window.__cond=cond;
 window.__s=()=>{const s=G.state;const t=document.getElementById('levelTitle').textContent;
 if(s==='levelup'){const c=G.choices;let i=t.indexOf('갈림길')>=0?window.__rt:t.indexOf('최종')>=0?window.__fin:0;if(c[i]&&c[i].locked)i=c.findIndex(u=>!u.locked);G.pick(i);return true}if(s==='evolve'){G.tick(1/30);return true}return false};
 window.__lv=(n)=>{let g=0;while(G.P.lvl<n&&g++<9000){if(__s())continue;if(G.state==='play'){cond();G.P.hp=G.P.max;G.P.inv=9;G.addExp(G.P.need);G.tick(1/30)}else break}while(__s());};
 G.SAVE.set.speed=0;}"""

# 선택창(카드·진화)이 뜨면 첫 번째로 넘긴다
RESOLVE = "()=>{if(!__s()){try{__G.pick(0)}catch(e){}}}"

# 필드: 적을 피하며 맴돌기 (steam_trailer.py STEP 의 field 모드). '새 특수 스킬' 안내 상자는 끈다(P.skillTipT=0)
_FIELD_STEP = """(a)=>{const G=__G,P=G.P,j=G.joy;if(G.state!=='play')return G.state;
 let rx=0,ry=0;for(const e of G.enemies){const dx=P.x-e.x,dy=P.y-e.y,d2=dx*dx+dy*dy;if(d2<90000&&d2>1){const d=Math.sqrt(d2);rx+=dx/d*(1-d/300);ry+=dy/d*(1-d/300)}}
 const w=a.t*0.9;let tx=rx*0.55+Math.cos(w)*0.8,ty=ry*0.55+Math.sin(w)*0.8;const m=Math.hypot(tx,ty)||1,k=Math.min(1,m);
 j.on=true;j.x=tx/m*k;j.y=ty/m*k;P.hp=P.max;P.skillTipT=0;G.tick(a.dt);G.render();return G.state}"""

# 적을 플레이어 둘레로 모은다 (첫 장면부터 빽빽하게)
_GATHER = """()=>{const G=__G,P=G.P;if(G.enemies.length<120){for(let i=0;i<40;i++)G.spawnEnemy()}
 for(const e of G.enemies){if(e.boss||e.kind==='boss')continue;const dx=e.x-P.x,dy=e.y-P.y;if(dx*dx+dy*dy>640*640){const a=Math.random()*6.283,r=300+Math.random()*220;e.x=P.x+Math.cos(a)*r;e.y=P.y+Math.sin(a)*r}}}"""


# 진화 순간: 레벨업 갈림길 카드가 뜬 화면을 잠깐 보여 주고 고른 뒤 진화 연출까지 찍는다 (쇼츠 시안 C "한 순간")
_MOMENT_STEP = """(a)=>{const G=__G,P=G.P;window.__hold=window.__hold||0;
 if(G.state==='levelup'){window.__hold++;if(window.__hold>=(window.__holdN||36)){window.__hold=0;const t=document.getElementById('levelTitle').textContent;const c=G.choices;let i=t.indexOf('갈림길')>=0?window.__rt:t.indexOf('최종')>=0?window.__fin:0;if(c[i]&&c[i].locked)i=c.findIndex(u=>!u.locked);G.pick(i);}G.render&&G.render();return 'play'}
 if(G.state==='evolve'){G.tick(a.dt);G.render();return 'play'}
 return (""" + _FIELD_STEP + """)(a)}"""

# 마왕전: 출구로 걸어 나가지 않게 마왕 둘레를 반지름 260으로 돈다
_ARENA_STEP = """(a)=>{const G=__G,P=G.P,j=G.joy,B=G.boss;if(G.state!=='play')return G.state;
 if(B){const w=a.t*0.7,tx=B.x+Math.cos(w)*260-P.x,ty=B.y+Math.sin(w)*260*0.6+60-P.y;const m=Math.hypot(tx,ty)||1;j.on=m>8;j.x=tx/m*Math.min(1,m/40);j.y=ty/m*Math.min(1,m/40)}else{j.on=false}
 P.hp=P.max;P.skillTipT=0;G.tick(a.dt);G.render();return G.state}"""

SCENES = {
    # 최종 진화 늑대가 대군 속에서 싸우는 장면 (세로 시험용)
    'wolf_horde': {
        'setup': "()=>{const G=__G;G.SAVE.chars.wolf=true;G.startGame('wolf');window.__rt=1;__lv(22);G.setT(560);for(let i=0;i<200;i++)G.spawnEnemy();}",
        'step': _FIELD_STEP,
        'events': {0: _GATHER, 45: _GATHER, 90: _GATHER},
    },
    # 9레벨 새끼 늑대 → 1초 뒤 10레벨 갈림길 카드 → 진화 연출 → 진화한 모습으로 싸움 (15초 권장)
    'wolf_evolve': {
        'setup': "()=>{const G=__G;G.SAVE.chars.wolf=true;G.startGame('wolf');window.__rt=1;__lv(9);G.setT(240);for(let i=0;i<90;i++)G.spawnEnemy();window.__hold=0;window.__holdN=40;}",
        'step': _MOMENT_STEP,
        'events': {0: _GATHER, 30: "()=>{const G=__G;G.addExp(G.P.need)}", 150: _GATHER},
    },
    # 9지옥 판데모니움(지하 41층~). Lv25가 되면 마왕성이 솟으니 Lv22로 둔다. 30초마다 흑백이 뒤바뀌는 순간. 약 1초 뒤 3초 예고, 4초쯤 반전 (게임 tools/tests/pan1040.py 방식)
    'pan_flip': {
        'setup': "()=>{const G=__G;G.SAVE.chars.wolf=true;G.SAVE.diff.max=44;G.SAVE.diff.sel=40;G.SAVE.shards=1e7;G.startGame('wolf');window.__rt=1;}",
        'wait': "()=>__G.state==='play'&&__G.imgReady(['pfloor','pprops','tmob'])",
        'after': "()=>{const G=__G,P=G.P;__lv(22);P.fset='pan';G.GROUND.clear();G.panClear();G.PANW.ph='b';G.PANW.t=G.PAN.cyc-4.2;for(let i=0;i<80;i++)G.spawnEnemy();}",
        'step': _FIELD_STEP,
        'events': {0: _GATHER, 120: _GATHER},
    },
    # 마왕전: 달팽이(Lv25)가 마왕성 안에서 타락천사 마왕과 싸운다. 첫 1초는 입장 페이드라 편집 때 자른다 (게임 tools/steam_shots.py 'boss' 방식). 성 입장 연출이 끝날 때까지 미리 돌린다
    'boss_angel': {
        'setup': "()=>{const G=__G;G.SAVE.diff.max=5;G.SAVE.shards=999;G.SAVE.diff.sel=4;G.startGame('snail');window.__rt=2;G.P.bossK='angel';__lv(25);G.enemies.length=0;G.raiseCastle();G.enterArena();}",
        'after': "()=>{const G=__G;for(let k=0;k<1800;k++){if(G.arena&&G.boss&&k>240)break;if(G.state!=='play'){if(!__s()){try{G.pick(0)}catch(e){}}continue}G.P.hp=G.P.max;G.P.inv=9;G.tick(1/30)}return [!!G.arena,!!G.boss]}",
        'settle': 6000,
        'step': _ARENA_STEP,
        'events': {},
    },
    # 막 떨어진 0진화 새끼 늑대가 적에게 둘러싸이는 장면 ('먹이' 시절)
    'wolf_prey': {
        'setup': "()=>{const G=__G;G.SAVE.chars.wolf=true;G.startGame('wolf');window.__rt=1;__lv(3);G.setT(150);for(let i=0;i<70;i++)G.spawnEnemy();}",
        'step': _FIELD_STEP,
        'events': {0: _GATHER},
    },
}

# 캐릭터별 대군 장면: '<캐릭터>_horde' (Lv22, 9분 20초 시점, 적 200). 캐릭터 id는 게임 tools/ 의 startGame 인자에서 확인
# wolf=늑대 snail=달팽이 archer=궁수(지옥엘프) chimera=키메라 lizard=리자드 octo=문어 마법사 gun=악마 총잡이 fish=마계 물고기 ghost=구슬 유령 twins=사슬 악마(게임 소스 확인 — 자동 공격 없이 움직여야 피해가 나는 캐릭터)
_CHAR_RT = {'snail': 2, 'chimera': 2}
for _c in ['snail', 'archer', 'chimera', 'lizard', 'octo', 'gun', 'fish', 'ghost', 'twins']:
    SCENES[_c + '_horde'] = {
        'setup': "()=>{const G=__G;G.SAVE.chars['%s']=true;G.startGame('%s');window.__rt=%d;__lv(22);G.setT(560);for(let i=0;i<200;i++)G.spawnEnemy();}" % (_c, _c, _CHAR_RT.get(_c, 1)),
        'step': _FIELD_STEP,
        'events': {0: _GATHER, 45: _GATHER},
    }

# 지옥별 필드 장면: 'hell1'~'hell9' (각 지옥 셋째 층, 늑대 Lv22). 층 번호 = diff.sel + 1 (facts.md floorSet 구간)
# 1 마왕성 · 2 버섯 동굴 · 3 악마 식물원 · 4 어인섬 · 5 팔한지옥 · 6 팔열지옥 · 7 업경의 심판정 · 8 타르타로스 · 9 판데모니움
for _h in range(1, 10):
    _sel = (_h - 1) * 5 + 2
    SCENES['hell%d' % _h] = {
        'setup': "()=>{const G=__G;G.SAVE.chars.wolf=true;G.SAVE.diff.max=44;G.SAVE.diff.sel=%d;G.SAVE.shards=1e7;G.startGame('wolf');window.__rt=1;}" % _sel,
        'wait': "()=>__G.state==='play'",
        'after': "()=>{const G=__G;__lv(22);for(let i=0;i<120;i++)G.spawnEnemy();return [G.P.tier,G.P.fset]}",
        'settle': 4000,
        'step': _FIELD_STEP,
        'events': {0: _GATHER, 45: _GATHER},
    }

# 마왕별 장면: 'boss_<id>' — boss_angel과 같은 방식에 마왕 id만 바꾼다(5층 마왕성 무대). id는 게임 소스 BR_ORDER(보스 러시 25종)
# 다른 지옥 마왕은 그 지옥 무대·그림이 따로 있어 화면이 어긋날 수 있다 → 쓰기 전 시험 캡처로 확인
for _b in ['monkey', 'eye', 'slm', 'skel', 'shk', 'tox', 'vft', 'qn', 'adm', 'whl', 'kng', 'bear', 'rud', 'lil', 'cvt', 'snk', 'tig', 'dok', 'byu', 'stl', 'ttn', 'hnt', 'amk', 'twa']:
    _sc = dict(SCENES['boss_angel'])
    _sc['setup'] = SCENES['boss_angel']['setup'].replace("G.P.bossK='angel'", "G.P.bossK='%s'" % _b)
    SCENES['boss_' + _b] = _sc

# ---------------- 소리 ----------------
# 이 게임의 소리는 파일이 아니라 WebAudio 합성이다(효과음·배경음 모두).
# 'webaudio' = core/capture/webaudio_tape.js 가 AudioContext를 기록용으로 바꿔 소리를 녹음하고,
# 캡처가 끝나면 같은 소리를 프레임 시각에 맞춰 다시 합성한다. 게임 코드는 건드리지 않는다.
AUDIO = 'webaudio'


# ---------------------------------------------------------------------------
# 1편 늑대 진화 루트 (games/hell-survive/video/ep01-wolf-shotlist.md)
# 같은 판에서 루트만 바꿔 찍는다: 난수를 고정(init)하고, 갈림길 카드에서 key로 고른다.
_SEED = """(()=>{let s=20261203;Math.random=function(){s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}})();"""

# 선택창: window.__hold 프레임 동안 보여 준 뒤 window.__rk(루트 key) / window.__fk(최종 key)를 고른다.
# 진화 연출이 끝나면 적을 고리 모양으로 다시 놓고(공격이 보이게), 20프레임 뒤 특수 스킬을 한 번 쓴다. 게임 안내 배너는 숨긴다.
_RING = """()=>{const G=__G,P=G.P,E=G.enemies;let k=0;for(let i=E.length-1;i>=0;i--){const e=E[i];if(e.boss||e.kind==='boss')continue;if(k>=(window.__ringN||70)){E.splice(i,1);continue}
 const a=k*2.399,r=230+(k%7)*32;e.x=P.x+Math.cos(a)*r;e.y=P.y+Math.sin(a)*r;k++}}"""
_ROUTE_STEP = """(a)=>{const G=__G,P=G.P;window.__hold=window.__hold||0;if(G.banner)G.banner.t=0;
 if(G.state==='levelup'){window.__hold++;if(window.__hold>=(window.__holdN||45)){window.__hold=0;const t=document.getElementById('levelTitle').textContent;const c=G.choices;
  const want=t.indexOf('최종')>=0?window.__fk:t.indexOf('갈림길')>=0?window.__rk:null;let i=want?c.findIndex(u=>u.key===want):0;if(i<0)i=c.findIndex(u=>!u.locked);if(i<0)i=0;G.pick(i);window.__picked=1;}G.render&&G.render();return 'play'}
 if(G.state==='evolve'){window.__evo=1;G.tick(a.dt);G.render();return 'play'}
 if(window.__evo===1){window.__evo=2;window.__post=0;(""" + _RING + """)()}
 if(window.__evo===2){window.__post++;if(window.__post===20||window.__post===110){P.skT=0;try{G.castSkill()}catch(e){}}}
 return (""" + _FIELD_STEP + """)(a)}"""

# Lv를 올리며 갈림길은 rk, 최종은 fk(key)로 고른다 (h301의 __lv는 순번으로 고르므로 따로 둔다)
_LVKEY = """(n,rk,fk)=>{const G=__G;let g=0;const pk=()=>{const t=document.getElementById('levelTitle').textContent;const c=G.choices;
 const want=t.indexOf('최종')>=0?fk:t.indexOf('갈림길')>=0?rk:null;let i=want?c.findIndex(u=>u.key===want&&!u.locked):0;if(i<0)i=c.findIndex(u=>!u.locked);if(i<0)i=0;G.pick(i)};
 while(G.P.lvl<n&&g++<9000){if(G.state==='levelup'){pk();continue}if(G.state==='evolve'){G.tick(1/30);continue}if(G.state==='play'){__cond();G.P.hp=G.P.max;G.P.inv=9;G.addExp(G.P.need);G.tick(1/30)}else break}
 let k=0;while((G.state==='levelup'||G.state==='evolve')&&k++<2000){if(G.state==='levelup')pk();else G.tick(1/30)}}"""

def _wolf_route(rk, lv=9, fk=None):
    return {
        'init': _SEED,
        'setup': "()=>{const G=__G;G.SAVE.chars.wolf=true;G.SAVE.holyBlood=true;G.startGame('wolf');(" + _LVKEY + ")(%d,'%s','%s');G.setT(240);for(let i=0;i<90;i++)G.spawnEnemy();window.__hold=0;window.__holdN=60;window.__evo=0;window.__rk='%s';window.__fk='%s';}" % (lv, rk, fk or '', rk, fk or ''),
        'step': _ROUTE_STEP,
        'events': {0: _GATHER, 75: "()=>{const G=__G;__cond();G.addExp(G.P.need)}"},
    }

for _rk in ('crimson', 'abyss', 'twin'):
    SCENES['ep1_' + _rk] = _wolf_route(_rk)
# Lv.20 최종: 혈랑 루트로 Lv.19까지 올린 뒤 최종 카드
SCENES['ep1_crimson_fin'] = _wolf_route('crimson', lv=19, fk='holy')
SCENES['ep1_twin_fin'] = _wolf_route('twin', lv=19, fk='')

# 게임 자체 음악(챌린지 피버 BGM, 약 143BPM)을 배경음으로 쓰기 위한 녹음용 장면 — 화면은 안 씀
SCENES['bgm_fever'] = {
    'setup': "()=>{const G=__G;G.SAVE.chars.wolf=true;G.SAVE.set.sfx=0;G.SAVE.set.bgm=1;G.startChallenge('wolf');}",
    'step': """(a)=>{const G=__G;if(G.chal){G.chal.fever=999;}if(G.state==='play'){G.P.hp=G.P.max;G.P.inv=9;}if(G.state==='levelup'){G.pick(0)}if(G.state==='evolve'||G.state==='play'){G.tick(a.dt)}G.render&&G.render();return 'play'}""",
    'events': {},
}


# ── 2편 평행세계: 같은 판에서 카드 한 장만 다르게 ─────────────────────────────
# 난수를 장면 시작 때 다시 고정한다(__reseed). 게임 자체 화면 갱신(requestAnimationFrame)도 멈춘다(__noRaf) — 캡처 사이사이 실제 시간에 따라 난수를 써서 같은 판이 갈라지는 것을 막음. 체력 치트 없이 피하기만 하는 자동 조작으로 실제로 싸운다.
# window.__div = {레벨: 카드 순번}, 고르기 전 카드 화면을 __holdN 프레임 보여 준다. 쓰러지면 쓰러진 화면을 계속 찍는다.
_SEED2 = """(()=>{const raf=window.requestAnimationFrame.bind(window);window.requestAnimationFrame=(cb)=>window.__noRaf?0:raf(cb);let s=20261203;window.__reseed=(n)=>{s=n|0};Math.random=function(){s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}})();"""
_PAR_SETUP = """(o)=>{window.__noRaf=1;__reseed(o.seed);const G=__G,S=G.SAVE;S.chars.wolf=true;S.shards=99999;S.diff.max=Math.max(S.diff.max|0,o.tier);S.diff.sel=o.tier;S.diff.fw=false;
 G.startGame('wolf');const P=G.P;let g=0;while(P.lvl<o.L&&g++<4000){if(G.state==='levelup'){G.pick(0);continue}if(G.state==='evolve'){G.tick(1/30);continue}P.hp=P.max;P.inv=9;G.addExp(P.need);G.tick(1/30)}
 let k=0;while((G.state==='levelup'||G.state==='evolve')&&k++<2000){if(G.state==='levelup')G.pick(0);else G.tick(1/30)}
 P.hp=P.max;P.inv=0;if(o.T)G.setT(o.T);for(let i=0;i<(o.sp||0);i++)G.spawnEnemy();
 window.__div=o.div||{};window.__pri=o.pri||null;window.__holdN=o.hold||0;window.__hold=0;window.__lvf=o.lvf;window.__deadF=-1;window.__cards=[];window.__f=0;}"""
_PAR_STEP = """(a)=>{const G=__G,P=G.P,j=G.joy;window.__f++;if(G.banner)G.banner.t=0;P.skillTipT=0;
 if(G.state==='dead'){if(window.__deadF<0)window.__deadF=window.__f;G.tick(a.dt);G.render&&G.render();return 'play'}
 if(G.state==='levelup'){const c=G.choices;if(window.__hold===0)window.__cards.push({f:window.__f,lv:P.lvl,names:c.map(u=>u.name),ids:c.map(u=>u.id)});
  if(window.__hold<window.__holdN){window.__hold++;G.render&&G.render();return 'play'}window.__hold=0;
  let i=window.__div[P.lvl];if(i===undefined)i=0;if(window.__pri){let b=1e9;i=0;c.forEach((u,k)=>{const r=window.__pri.indexOf(u.id);const v=u.locked?2e9:(r<0?999:r);if(v<b){b=v;i=k}})}i=Math.min(i,c.length-1);if(c[i]&&c[i].locked)i=c.findIndex(u=>!u.locked);G.pick(i);window.__cards[window.__cards.length-1].pick=i;return G.state==='levelup'?'levelup':'play2'}
 if(G.state==='evolve'){G.tick(a.dt);G.render&&G.render();return 'play'}
 if(G.state==='slot'){const b=document.getElementById('slotLeave');if(b)b.click();window.__slots=(window.__slots||0)+1;return 'slot'}
 if(G.state!=='play')return G.state;
 let rx=0,ry=0;for(const e of G.enemies){const dx=P.x-e.x,dy=P.y-e.y,d2=dx*dx+dy*dy;if(d2<90000&&d2>1){const d=Math.sqrt(d2);rx+=dx/d*(1-d/300);ry+=dy/d*(1-d/300)}}
 const w=a.t*0.9;let tx=rx*0.55+Math.cos(w)*0.8,ty=ry*0.55+Math.sin(w)*0.8;const m=Math.hypot(tx,ty)||1,k=Math.min(1,m);j.on=true;j.x=tx/m*k;j.y=ty/m*k;
 G.tick(a.dt);G.render&&G.render();return 'play'}"""


# ── 잡몹의 하루: 지하 1층 잡몹 한 마리를 따라간다 ───────────────────────────────
# 혈랑(Lv12)이 오른쪽으로 천천히 걷고(P.spd), 잡몹 무리가 뒤따라온다. 표적(window.__tgt)의 화면 위치를 meta로 남겨
# 세로 오려내기 창이 그 잡몹을 따라가게 한다. 늑대는 무적으로 둔다(맞을 때 화면이 붉게 번쩍이는 것도 막음, 장면 연출용).
_MOB_SETUP = """(o)=>{window.__noRaf=1;__reseed(o.seed);const G=__G,S=G.SAVE;S.chars.wolf=true;S.diff.sel=0;S.diff.fw=false;G.startGame('wolf');
 const P=G.P;let g=0;const pk=()=>{const t=document.getElementById('levelTitle').textContent;const c=G.choices;let i=t.indexOf('갈림길')>=0?Math.max(0,c.findIndex(u=>u.key==='crimson')):0;G.pick(i)};
 while(P.lvl<o.L&&g++<4000){if(G.state==='levelup'){pk();continue}if(G.state==='evolve'){G.tick(1/30);continue}P.hp=P.max;P.inv=9;G.addExp(P.need);G.tick(1/30)}
 let k=0;while((G.state==='levelup'||G.state==='evolve')&&k++<2000){if(G.state==='levelup')pk();else G.tick(1/30)}
 G.setT(o.T||30);G.enemies.length=0;for(let i=0;i<o.n;i++)G.spawnEnemy();const E=G.enemies;
 E.forEach((e,i)=>{const a=0.8+i*2.399%4.6,r=o.r0+((i*97)%260);e.x=P.x+Math.cos(a)*r;e.y=P.y+Math.sin(a)*r*0.6});
 for(let i=1;i<=o.grp&&i<E.length;i++){E[i].x=P.x-o.d+o.ga+((i*53)%o.gw);E[i].y=P.y+((i*71)%180)-90}
 E[0].x=P.x-o.d;E[0].y=P.y+o.dy;window.__all=E.slice();window.__init=E.map(e=>[Math.round(e.x-P.x),Math.round(e.y-P.y)]);window.__tgt=E[o.tgt||0];window.__fr=E.slice(1,o.grp+1);window.__spd=o.spd;window.__deadAt=-1;window.__f=0;
 const c=G.ctx;if(!c.__wrapK){c.__wrapK=1;const st=c.setTransform.bind(c);c.setTransform=function(a,...r){if(!window.__kseen){window.__k=a;window.__kseen=1}return st(a,...r)}}}"""
_MOB_STEP = """(a)=>{const G=__G,P=G.P,j=G.joy;window.__f++;if(G.banner)G.banner.t=0;P.skillTipT=0;
 if(G.state==='levelup'||G.state==='evolve'){if(!__s())G.pick(0);return 'busy'}
 if(G.state==='slot'){const b=document.getElementById('slotLeave');if(b)b.click();return 'slot'}
 if(G.state!=='play')return G.state;
 P.spd=window.__spd;j.on=true;j.x=1;j.y=0;P.hp=P.max;P.inv=9;P.hitT=0;
 G.tick(a.dt);window.__kseen=0;G.render();return 'play'}"""
_MOB_META = """()=>{const G=__G,P=G.P,t=window.__tgt,cv=G.ctx.canvas,k=window.__k||1;const alive=G.enemies.includes(t)&&t.hp>0;
 if(!alive&&window.__deadAt<0)window.__deadAt=window.__f;
 return {x:Math.round((t.x-G.cam.x)*k+cv.width/2),y:Math.round((t.y-G.cam.y)*k+cv.height/2),px:Math.round((P.x-G.cam.x)*k+cv.width/2),alive,
  fr:window.__fr.filter(e=>G.enemies.includes(e)&&e.hp>0).length,k}}"""
SCENES['mob_day'] = {
    'init': _SEED2,
    'setup': "()=>(" + _MOB_SETUP + ")({seed:5,L:12,T:30,n:30,r0:600,grp:6,d:560,ga:-120,gw:220,dy:5,spd:70})",
    'step': _MOB_STEP,
    'meta': _MOB_META,
    'events': {},
}


def _par(div, seed=777, tier=4, L=7, T=300, sp=100, lvf=60, hold=45, skip=None):
    o = "{seed:%d,tier:%d,L:%d,T:%d,sp:%d,lvf:%d,hold:%d,div:%s}" % (seed, tier, L, T, sp, lvf, hold, div)
    sc = {
        'init': _SEED2,
        'setup': "()=>(" + _PAR_SETUP + ")(" + o + ")",
        'step': _PAR_STEP,
        'events': {lvf: "()=>{const G=__G;G.addExp(G.P.need)}"},
        'meta': "()=>({dead:window.__deadF,hp:Math.round(__G.P.hp),max:__G.P.max,lv:__G.P.lvl,st:__G.state})",
    }
    if skip:
        sc['skip'] = skip
    return sc

# 2편 평행세계 (지하 5층, 같은 판 Lv8 카드 화면: 날렵한 발톱 · 지옥의 심장 · 불길 오라). sim 확인 2026-12-05(게임 자체 갱신 멈춘 뒤):
# A=불길 오라는 50초까지 버팀(체력 34), B=지옥의 심장은 1346프레임에 쓰러짐. 편집에서 버리는 245~1240 구간은 찍지 않는다.
SCENES['par_a'] = _par('{"8":2}', lvf=20, skip=[[245, 1240]])
SCENES['par_b'] = _par('{"8":1}', lvf=20, skip=[[245, 1240]])


# 2편 다시(2026-12-06, 사용자: "카드 한 장보다 빌드 차이를 보여 주자"): 같은 판에서 레벨업 12번 모두 성향대로 고른다.
# A=공격(낙뢰·칼날·오라·충격파·구슬·공격력·치명·공속…), B=생존(체력·피부·방어막·질주·자석·배움). 경험치는 1초 뒤부터 3초마다 1레벨.
# sim(2026-12-06): 지하 6층(tier 5) 난수 777 — A는 69마리 잡고 1514프레임에 쓰러짐, B는 한 마리도 못 잡고 끝까지 버팀(체력 150).
_BUILD_A = ['thunder', 'blade', 'aura', 'nova', 'orb', 'claw', 'crit', 'speed', 'range', 'ignite', 'freeze']
_BUILD_B = ['heart', 'armor', 'guard', 'move', 'magnet', 'exp']
def _build(pri, seed=777, tier=5):
    lv = list(range(30, 30 + 90 * 12, 90))
    o = "{seed:%d,tier:%d,L:1,T:60,sp:40,hold:12,pri:%s}" % (seed, tier, json.dumps(pri))
    return {
        'init': _SEED2,
        'setup': "()=>(" + _PAR_SETUP + ")(" + o + ")",
        'step': _PAR_STEP,
        'events': {f: "()=>{const G=__G;G.addExp(G.P.need)}" for f in lv},
        'meta': "()=>{const G=__G,P=G.P;return {dead:window.__deadF,hp:Math.round(P.hp),max:P.max,lv:P.lvl,kills:P.kills,st:G.state,hold:window.__hold,picks:window.__cards.filter(c=>c.pick!==undefined).map(c=>c.names[c.pick])}}",
    }
SCENES['build_a'] = _build(_BUILD_A)
SCENES['build_b'] = _build(_BUILD_B)


# ── 3편 웹소설 「지하 1층 마왕인데 신입 먹이가 이상하다」 (2026-12-07) ───────────────
# 같은 늑대(지하 1층, 공격 카드 우선, Lv.10 심연)를 두 장면으로 찍는다.
#  ep3_field: Lv.1부터 1.5초마다 레벨업(카드 화면은 __holdN 프레임 보여 줌) — 성장 몽타주
#  ep3_boss : 같은 고르기 규칙으로 Lv.25까지 올린 뒤 마왕성 → 지하 1층 원숭이 마왕과 실제 전투(체력 치트 없음, 마왕 둘레를 돌며 피함)
_EP3_PICK = """(G)=>{const t=document.getElementById('levelTitle').textContent,c=G.choices;let i=0;
 if(t.indexOf('갈림길')>=0){i=Math.max(0,c.findIndex(u=>u.key===window.__route))}
 else if(window.__pri){let b=1e9;c.forEach((u,k)=>{const r=window.__pri.indexOf(u.id);const v=u.locked?2e9:(r<0?999:r);if(v<b){b=v;i=k}})}
 if(c[i]&&c[i].locked)i=c.findIndex(u=>!u.locked);return Math.max(0,i)}"""
_EP3_SETUP = """async (o)=>{window.__noRaf=1;__reseed(o.seed);const G=__G,S=G.SAVE;S.chars.wolf=true;S.shards=99999;S.diff.sel=0;S.diff.fw=false;
 window.__pri=o.pri;window.__route=o.route;window.__pick=(""" + _EP3_PICK + """);window.__cards=[];window.__f=0;window.__hold=0;window.__holdN=o.hold||0;window.__deadF=-1;
 G.startGame('wolf');const P=G.P;let g=0;
 const lvTo=(L)=>{while(P.lvl<L&&g++<9000){if(G.state==='levelup'){const c=G.choices,i=__pick(G);window.__cards.push({f:-1,lv:P.lvl,names:c.map(u=>u.name),ids:c.map(u=>u.id||u.key),pick:i});G.pick(i);continue}if(G.state==='evolve'){G.tick(1/30);continue}P.hp=P.max;P.inv=9;G.addExp(P.need);G.tick(1/30)}
  let k=0;while((G.state==='levelup'||G.state==='evolve')&&k++<3000){if(G.state==='levelup'){const c=G.choices,i=__pick(G);window.__cards.push({f:-1,lv:P.lvl,names:c.map(u=>u.name),ids:c.map(u=>u.id||u.key),pick:i});G.pick(i)}else G.tick(1/30)}};
 lvTo(o.L);P.hp=P.max;P.inv=0;
 if(o.boss){P.bossK='monkey';G.enemies.length=0;G.raiseCastle();G.enterArena();
  for(let k=0;k<2400;k++){if(G.arena&&G.boss&&k>240)break;if(G.state!=='play'){if(G.state==='levelup'){G.pick(__pick(G))}else G.tick(1/30);continue}P.hp=P.max;P.inv=9;G.tick(1/30)}
  P.hp=P.max;P.inv=0;window.__bossMax=G.boss?G.boss.max:0;}
 else{G.setT(o.T||20);for(let i=0;i<(o.sp||0);i++)G.spawnEnemy()}
 return [P.lvl,!!G.arena,!!G.boss,window.__cards.map(c=>c.names[c.pick]).join('/')]}"""
_EP3_STEP = """(a)=>{const G=__G,P=G.P,j=G.joy,B=G.boss;window.__f++;if(G.banner)G.banner.t=0;P.skillTipT=0;
 if(G.state==='dead'){if(window.__deadF<0)window.__deadF=window.__f;G.tick(a.dt);G.render&&G.render();return 'play'}
 if(G.state==='levelup'){const c=G.choices;if(window.__hold===0)window.__cards.push({f:window.__f,lv:P.lvl,names:c.map(u=>u.name),ids:c.map(u=>u.id||u.key)});
  if(window.__hold<window.__holdN){window.__hold++;G.render&&G.render();return 'play'}window.__hold=0;const i=__pick(G);G.pick(i);window.__cards[window.__cards.length-1].pick=i;return 'play2'}
 if(G.state==='evolve'){G.tick(a.dt);G.render&&G.render();return 'play'}
 if(G.state==='slot'){const b=document.getElementById('slotLeave');if(b)b.click();return 'slot'}
 if(G.state!=='play')return G.state;
 if(G.arena&&B){const w=a.t*0.7,tx=B.x+Math.cos(w)*260-P.x,ty=B.y+Math.sin(w)*150-90-P.y;const m=Math.hypot(tx,ty)||1;j.on=m>8;j.x=tx/m*Math.min(1,m/40);j.y=ty/m*Math.min(1,m/40)}
 else if(G.arena){j.on=false}
 else{let rx=0,ry=0;for(const e of G.enemies){const dx=P.x-e.x,dy=P.y-e.y,d2=dx*dx+dy*dy;if(d2<90000&&d2>1){const d=Math.sqrt(d2);rx+=dx/d*(1-d/300);ry+=dy/d*(1-d/300)}}
  const w=a.t*0.9;let tx=rx*0.55+Math.cos(w)*0.8,ty=ry*0.55+Math.sin(w)*0.8;const m=Math.hypot(tx,ty)||1,k=Math.min(1,m);j.on=true;j.x=tx/m*k;j.y=ty/m*k}
 G.tick(a.dt);G.render&&G.render();return 'play'}"""
_EP3_META = """()=>{const G=__G,P=G.P,B=G.boss;return {lv:P.lvl,hp:Math.round(P.hp),max:P.max,kills:P.kills,st:G.state,arena:!!G.arena,bhp:B?Math.round(B.hp):-1,bmax:B?Math.round(B.max):-1,form:P.form||P.route||'',
 picks:window.__cards.filter(c=>c.pick!==undefined&&c.f>=0).map(c=>c.names[c.pick]),all:window.__f<2?window.__cards.map(c=>c.lv+':'+c.names[c.pick]):null}}"""
def _ep3(boss, seed=11, L=1, lvf=None, hold=12, sp=40, T=20, skip=None):
    o = "{seed:%d,L:%d,T:%d,sp:%d,hold:%d,boss:%s,route:'abyss',pri:%s}" % (seed, L, T, sp, hold, 'true' if boss else 'false', json.dumps(_BUILD_A))
    sc = {'init': _SEED2, 'setup': "()=>(" + _EP3_SETUP + ")(" + o + ")", 'step': _EP3_STEP, 'meta': _EP3_META,
          'events': {f: "()=>{const G=__G;G.addExp(G.P.need)}" for f in (lvf or [])}}
    if boss:
        sc['settle'] = 3000
    if skip:
        sc['skip'] = skip
    return sc
SCENES['ep3_field'] = _ep3(False, lvf=list(range(20, 20 + 45 * 12, 45)))
SCENES['ep3_boss'] = _ep3(True, L=25, skip=[[330, 700]])
# sim(2026-12-07, 난수 11): 마왕 체력 20000. 늑대(Lv25, 체력 227)는 피하며 싸우다 약 950프레임(32초)에 쓰러짐 — 마왕 체력 79% 남음. 52프레임 뒤 게임 결과 창

# 3편 #002 「그 먹이가 다시 내려왔다」(2026-12-07): 공격 스킬 카드만, 조합 카드 4장을 노리고 고른다.
# 달궈진 칼날(칼날+점화) · 칼날 폭풍(칼날+범위) · 급소 사냥꾼(치명+발톱) · 폭풍 낙뢰(낙뢰+공속) — 소스 SYNERGIES, 재료 둘 다 Lv.3
_BUILD_SYN = ['forge', 'bstorm', 'deadeye', 'tstorm', 'blade', 'ignite', 'range', 'crit', 'claw', 'thunder', 'speed', 'nova', 'aura', 'orb', 'freeze']
def _ep4(boss, seed=11, L=1, lvf=None, hold=12, sp=40, T=20, route='abyss', skip=None):
    sc = _ep3(boss, seed=seed, L=L, lvf=lvf, hold=hold, sp=sp, T=T, skip=skip)
    o_old = json.dumps(_BUILD_A)
    sc['setup'] = sc['setup'].replace(o_old, json.dumps(_BUILD_SYN)).replace("route:'abyss'", "route:'%s'" % route)
    return sc
SCENES['ep4_boss'] = _ep4(True, L=25)
for _L in (30, 35, 40):
    for _sd in (11, 7):
        SCENES['ep4_try_%d_%d' % (_L, _sd)] = _ep4(True, seed=_sd, L=_L)

# 마왕전 회피: 게임 저장소 tools/bal_bot.js(밸런스 봇)의 이동 판단을 조이스틱으로 옮김 — 예고 범위(tele)·탄·적 거리·회복 아이템·스킬 사용
_BOT_MOVE = """(G,P,j)=>{const ch=P.char||'wolf';const atkR=P.rng||120;const hpR=P.hp/P.max;const DW=hpR<0.5?1.5:1;
 const NB=[];let ne=null,nd=1e9,near=0;for(const e of G.enemies){if(e.hp<=0)continue;const dx=e.x-P.x,dy=e.y-P.y,d=Math.hypot(dx,dy);if(d<nd&&e.kind!=='bug'){nd=d;ne=e}if(d<480)NB.push(e);if(d<260)near++}
 let want=Math.max(35,atkR*0.55);if(hpR<0.45)want=atkR*2.2;const EB=(G.ebul||[]);let bs=-1e9,bx=0,by=0;const spd=P.spd||180;
 let it=null,itd=520;for(const q of (G.items||[])){if(q.type==='heal'&&hpR>0.85)continue;const d=Math.hypot(q.x-P.x,q.y-P.y);if(d<itd){itd=d;it=q}}
 const TL=[];for(const m of G.enemies)if(m.hp>0&&m.tele&&m.tele.length&&Math.hypot(m.x-P.x,m.y-P.y)<700)for(const q of m.tele)if(!q.done)TL.push(q);
 const inTele=(x,y)=>{for(const q of TL){const dx=x-q.x,dy=y-q.y,M=34;
  if(q.k==='circle'){if(Math.hypot(dx,dy)<q.r+M)return true}
  else if(q.k==='donut'){const d=Math.hypot(dx,dy);if(d>q.r-M&&d<q.r2+M)return true}
  else if(q.k==='fan'){const d=Math.hypot(dx,dy);let da=Math.atan2(dy,dx)-q.ang;da=Math.atan2(Math.sin(da),Math.cos(da));if(d<q.len+M&&Math.abs(da)<q.half+0.25)return true}
  else if(q.k==='rect'){const c=Math.cos(q.ang),s=Math.sin(q.ang),lx=dx*c+dy*s,ly=-dx*s+dy*c;if(lx>-M&&lx<q.len+M&&Math.abs(ly)<q.w/2+M)return true}}return false};
 for(let k=0;k<9;k++){const cx=k<8?Math.cos(k*Math.PI/4):0,cy=k<8?Math.sin(k*Math.PI/4):0;let sc=0;
  for(const T of [0.25,0.6]){const px=P.x+cx*spd*T,py=P.y+cy*spd*T,wT=T<0.3?1.6:1;
   for(const e of NB){const big=(e.kind==='mini'||e.kind==='uniq');let safe=e.r+(hpR<0.45?60:22)+(big?50:0);if(e.kind==='bug')safe=e.r+(e.fuse>0?140:40);
    const dd=Math.hypot(px-e.x,py-e.y)-(e.sp||60)*T*0.8;if(dd<safe){const u=(safe-dd)/safe;sc-=Math.max(6,e.dmg||10)*u*u*wT*(big?2:1)*DW}}
   for(const q of EB){const qx=q.x+(q.vx||0)*T,qy=q.y+(q.vy||0)*T;const dd=Math.hypot(px-qx,py-qy);const safe=(q.r||8)+26;if(dd<safe)sc-=25*wT*(safe-dd)/safe}}
  if(TL.length){if(inTele(P.x+cx*spd*0.25,P.y+cy*spd*0.25))sc-=60;if(inTele(P.x+cx*spd*0.5,P.y+cy*spd*0.5))sc-=25}
  if(k<8){if(ne){const dx=ne.x-P.x,dy=ne.y-P.y,d=nd||1;const err=Math.max(-1,Math.min(1,(d-want)/90));sc+=err*(cx*dx/d+cy*dy/d)*6}
   if(it){sc+=(cx*(it.x-P.x)+cy*(it.y-P.y))/itd*(it.type==='heal'?(hpR<0.6?9:4):3)}
   if(window.__OR&&G.boss){const B=G.boss,dx=B.x-P.x,dy=B.y-P.y,d=Math.hypot(dx,dy)||1,R=window.__OR;sc+=(cx*(-dy/d)+cy*(dx/d))*4;sc+=Math.max(-1,Math.min(1,(d-R)/80))*(cx*dx/d+cy*dy/d)*5}
   else if(ne&&nd<want*1.3){const tx=-(ne.y-P.y)/(nd||1),ty=(ne.x-P.x)/(nd||1);const sg=(Math.floor((G.gt||0)/7)%2)?1:-1;sc+=(cx*tx+cy*ty)*sg*1.2}
   if(G.arena&&P.y>(window.__exitY||1e9)-160)sc-=cy*8}else sc-=1.0;
  if(sc>bs){bs=sc;bx=cx;by=cy}}
 j.on=!(bx===0&&by===0);j.x=bx;j.y=by;
 if(P.skill&&P.skT<=0&&(near>=5||hpR<0.4||window.__OR)&&G.cast)G.cast()}"""
_EP4_STEP = _EP3_STEP.replace(
    " if(G.arena&&B){const w=a.t*0.7,tx=B.x+Math.cos(w)*260-P.x,ty=B.y+Math.sin(w)*150-90-P.y;const m=Math.hypot(tx,ty)||1;j.on=m>8;j.x=tx/m*Math.min(1,m/40);j.y=ty/m*Math.min(1,m/40)}",
    " if(G.arena&&B){(" + _BOT_MOVE + ")(G,P,j)}")
assert _EP4_STEP != _EP3_STEP
for _k in list(SCENES):
    if _k.startswith('ep4_'):
        SCENES[_k]['step'] = _EP4_STEP
SCENES['ep4_try_25_11'] = _ep4(True, seed=11, L=25); SCENES['ep4_try_25_11']['step'] = _EP4_STEP
for _rt in ('crimson', 'abyss', 'twin'):
    for _sd in (11, 7, 3, 5):
        for _L in (30,):
            SCENES['ep4_t_%s_%d_%d' % (_rt, _L, _sd)] = _ep4(True, seed=_sd, L=_L, route=_rt)
            SCENES['ep4_t_%s_%d_%d' % (_rt, _L, _sd)]['step'] = _EP4_STEP
for _sd in range(1, 25):
    for _L in (30, 33):
        SCENES['ep4_s_%d_%d' % (_L, _sd)] = _ep4(True, seed=_sd, L=_L)
        SCENES['ep4_s_%d_%d' % (_L, _sd)]['step'] = _EP4_STEP

# 화면 없이 돌린 결과와 캡처가 똑같도록 게임이 읽는 시계(performance.now·Date.now)를 장면 프레임 시계로 바꾼다(2026-12-07:
# 효과음 겹침 방지 등이 실제 시각을 읽어 난수 사용 횟수가 달라지고, 같은 난수에서도 판이 갈라졌다)
_VCLOCK = """(()=>{window.__vt=0;const t0=Date.now();performance.now=()=>window.__vt;Date.now=()=>t0+Math.floor(window.__vt)})();"""
for _k in list(SCENES):
    if _k.startswith('ep4_'):
        SCENES[_k]['init'] = _SEED2 + _VCLOCK
        SCENES[_k]['step'] = SCENES[_k]['step'].replace("window.__f++;", "window.__f++;window.__vt=a.t*1000;", 1)
# 마왕방 그림이 비동기로 읽히는 동안 틱을 돌리면 판마다 입장 시점이 달라진다 → 입장 호출 뒤 실제 시간으로 6초 기다린 다음 틱을 돌린다
for _k in list(SCENES):
    if _k.startswith('ep4_'):
        SCENES[_k]['setup'] = SCENES[_k]['setup'].replace("G.raiseCastle();G.enterArena();", "G.raiseCastle();G.enterArena();await new Promise(r=>setTimeout(r,6000));", 1)

# #002 최종: 난수 9, Lv.30, 조합 노림. sim(2026-12-07, 시계 고정 후 두 번 같음): 첫 입장 뒤 늑대가 출구로 나갔다가(마왕 체력 회복) 다시 들어가
# 약 900프레임부터 새 싸움 → 2273프레임에 마왕 처치(늑대 체력 127/195 근처). 찍는 건 그 두 번째 싸움 앞뒤만.
SCENES['ep4_boss'] = dict(SCENES['ep4_s_30_9'])
SCENES['ep4_boss']['skip'] = [[0, 880], [1180, 1960]]
SCENES['ep4_field'] = _ep4(False, seed=9, lvf=list(range(20, 20 + 36 * 18, 36)), hold=0)
SCENES['ep4_field']['init'] = _SEED2 + _VCLOCK
SCENES['ep4_field']['step'] = _EP4_STEP

# 마왕 처치 뒤(state 'win')에도 화면을 계속 그린다(쓰러지는 연출·승리 화면을 찍기 위해)
for _k in ('ep4_boss',):
    SCENES[_k]['step'] = SCENES[_k]['step'].replace(" if(G.state==='dead'){", " if(G.state==='win'){G.tick(a.dt);G.render&&G.render();return 'play'}\n if(G.state==='dead'){", 1)
SCENES['ep4_boss_end'] = dict(SCENES['ep4_boss']); SCENES['ep4_boss_end']['skip'] = [[0, 2200]]


# ── 몰아 찍기용 마왕전 장면 (2026-12-09) ─────────────────────────────────────────
# 이름으로 바로 만든다: f_<캐릭터>_<마왕>_<난수>_<레벨>  예) f_snail_eye_3_30
#   마왕: monkey(지하 1층) · eye(지하 2층 심연의 마안군주) · slm(3층) · skel(4층) …  층 = 마왕 첫 등장 층
# 카드 고르기 = 점수표(PICK_SCORE, 근거는 games/hell-survive/pick-rules.md) + 조합 재료 가산. 피하기 = 게임 밸런스 봇 방식(_BOT_MOVE)
BOSS_TIER = {'monkey': 0, 'eye': 1, 'slm': 2, 'skel': 3, 'angel': 4, 'shk': 5}
PICK_SCORE = {
    # 조합 카드 (피해 쪽 높게, 생존·경험치 쪽 낮게)
    'deadeye': 100, 'bstorm': 96, 'forge': 92, 'blastwave': 90, 'tstorm': 86, 'frenzy': 84, 'galeWing': 86, 'oBig': 84,
    'gaze': 82, 'mark': 82, 'fireBone': 78, 'soulStorm': 78, 'gCryo': 78, 'oReso': 76, 'blaze': 76, 'rush': 74,
    'shock': 72, 'glacier': 70, 'ricochet': 72, 'corpse': 70, 'quake': 70, 'pendulum': 70, 'inferno': 68, 'spore': 60,
    'vamp': 62, 'regen': 52, 'dnova': 44, 'vortex': 40, 'gust': 40, 'iron': 34, 'lifeOrb': 30, 'oDrain': 30, 'snare': 26, 'harvest': 10,
    # 공용: 공격력·공속·치명타 > 공격 스킬 > 범위·이속 > 생존 > 경험치
    'claw': 62, 'speed': 60, 'crit': 56, 'blade': 54, 'thunder': 48, 'ignite': 44, 'nova': 42, 'orb': 42, 'shard': 42,
    'aura': 38, 'range': 36, 'freeze': 26, 'move': 30, 'heart': 22, 'guard': 22, 'armor': 16, 'exp': 14, 'magnet': 10, 'knock': 10,
    # 캐릭터 전용 (피해가 직접 늘어나는 것 위주)
    'thirst': 28,
    'spread': 56, 'magma': 56, 'sticky': 38,
    'airA': 62, 'airC': 60, 'airB': 48, 'flameA': 56, 'flameB': 44, 'breathHeart': 62, 'breathUp': 56, 'dreamA': 62, 'dreamB': 60, 'rushUp': 60, 'diveUp': 54,
    'smash': 60, 'bloodlust': 56, 'rageUp': 50, 'shellUp': 46, 'scale': 34, 'tideUp': 20,
    'gSpec': 56, 'gRico': 56, 'gReload': 50, 'gEmber': 46, 'gBounty': 14,
    'gmore': 62, 'kHead': 56, 'kRip': 42, 'kStep': 30,
    'chainUp': 64, 'heavy': 56, 'whipUp': 56, 'whirl': 40,
    'multi': 66, 'kite': 56, 'fireArrow': 50, 'pierceA': 46,
}
# 조합 카드 재료 (게임 저장소 v10.92 `SYNERGIES`에서 뽑음 — 게임 코드 안의 SYNERGIES는 페이지 밖에서 안 보여 따로 둔다)
SYN_RECIPE = [{'id': 'fireBone', 'need': ['shard', 'orb'], 'only': None}, {'id': 'vamp', 'need': ['claw', 'heart'], 'only': 'wolf'}, {'id': 'soulStorm', 'need': ['orb', 'magnet'], 'only': None}, {'id': 'rush', 'need': ['move', 'speed'], 'only': None}, {'id': 'frenzy', 'need': ['claw', 'move'], 'only': 'wolf'}, {'id': 'corpse', 'need': ['range', 'claw'], 'only': 'snail'}, {'id': 'galeWing', 'need': ['airA', 'airB'], 'only': 'chimera'}, {'id': 'gCryo', 'need': ['gRico', 'gSpec'], 'only': 'gun'}, {'id': 'ricochet', 'need': ['claw', 'shard'], 'only': 'archer'}, {'id': 'lifeOrb', 'need': ['heart', 'magnet'], 'only': None}, {'id': 'tstorm', 'need': ['thunder', 'speed'], 'only': None}, {'id': 'bstorm', 'need': ['blade', 'range'], 'only': None}, {'id': 'glacier', 'need': ['freeze', 'nova'], 'only': None}, {'id': 'forge', 'need': ['ignite', 'blade'], 'only': None}, {'id': 'shock', 'need': ['ignite', 'freeze'], 'only': None}, {'id': 'blastwave', 'need': ['nova', 'aura'], 'only': None}, {'id': 'dnova', 'need': ['nova', 'knock'], 'only': None}, {'id': 'inferno', 'need': ['aura', 'armor'], 'only': None}, {'id': 'deadeye', 'need': ['crit', 'claw'], 'only': None}, {'id': 'iron', 'need': ['armor', 'heart'], 'only': None}, {'id': 'harvest', 'need': ['exp', 'magnet'], 'only': None}, {'id': 'oBig', 'need': ['range', 'claw'], 'only': 'octo'}, {'id': 'oReso', 'need': ['knock', 'speed'], 'only': 'octo'}, {'id': 'oDrain', 'need': ['exp', 'heart'], 'only': 'octo'}, {'id': 'spore', 'need': ['shard', 'spread'], 'only': 'snail'}, {'id': 'snare', 'need': ['sticky', 'knock'], 'only': 'snail'}, {'id': 'mark', 'need': ['range', 'crit'], 'only': 'archer'}, {'id': 'gust', 'need': ['kite', 'move'], 'only': 'archer'}, {'id': 'blaze', 'need': ['flameA', 'flameB'], 'only': 'chimera'}, {'id': 'gaze', 'need': ['dreamA', 'dreamB'], 'only': 'chimera'}, {'id': 'regen', 'need': ['scale', 'heart'], 'only': 'lizard'}, {'id': 'pendulum', 'need': ['heavy', 'knock'], 'only': 'twins'}, {'id': 'vortex', 'need': ['whirl', 'move'], 'only': 'twins'}, {'id': 'quake', 'need': ['smash', 'knock'], 'only': 'lizard'}]
# 진화 갈림길: 위에서부터 열려 있는 것
ROUTE_PREF = {'wolf': ['abyss', 'crimson'], 'snail': ['lava', 'venom', 'bomb'], 'archer': ['elf', 'skel'], 'chimera': ['wind', 'flame', 'dream']}
# 목표 조합: 재료를 Lv.3까지 먼저 채워 조합을 빨리 완성한다(1차 몰아 찍기에서 재료가 흩어져 조합 1~2개로 끝남 → 전멸, 2026-12-09)
TARGETS_BASE = ['deadeye', 'bstorm', 'forge', 'tstorm']
TARGETS_CHAR = {'wolf': ['frenzy'], 'archer': ['mark'], 'octo': ['oBig'], 'snail': ['corpse'], 'chimera': ['galeWing']}
_SMART_PICK = """(G)=>{const P=G.P,c=G.choices,t=document.getElementById('levelTitle').textContent,SC=window.__SC,lv=id=>(P.up&&P.up[id])|0;
 if(t.indexOf('갈림길')>=0){const R=window.__routes||[];let i=-1;for(const r of R){i=c.findIndex(u=>u.key===r&&!u.locked);if(i>=0)break}if(i<0)i=c.findIndex(u=>!u.locked);return Math.max(0,i)}
 const SY=window.__SY||[],TG=(window.__TG||[]).filter(k=>!lv(k));let best=-1e9,bi=0;
 c.forEach((u,k)=>{if(u.locked)return;const id=u.id||u.key;let s=(SC[id]!==undefined?SC[id]:30);
  const ti=TG.indexOf(id);if(ti>=0)s=400-ti;if(id==='guard'&&!lv(id)&&P.lvl>=6)s=Math.max(s,260);
  TG.forEach((g,r)=>{const y=SY.find(q=>q.id===g);if(y&&y.need.indexOf(id)>=0&&lv(id)<3)s=Math.max(s,300-r*15+lv(id)*5)});
  if(ti<0&&s<300){for(const y of SY){if(y.only&&y.only!==P.char)continue;if(!y.need||y.need.indexOf(id)<0||lv(y.id))continue;const v=SC[y.id]||40;if(v<50)continue;
   const o=y.need.find(n=>n!==id);s+=lv(o)>0?v*0.35:v*0.1;if(lv(id)>=1&&lv(id)<3)s+=v*0.15}
   if(lv(id)>=4)s-=15;if((id==='heart'||id==='guard'||id==='armor')&&P.lvl>=12&&!lv(id))s+=18}
  if((window.__ONCE||[]).indexOf(id)>=0&&lv(id)>=1)s=Math.min(s,50);
  if(s>best){best=s;bi=k}});return bi}"""


# 영상용 빌드 지정(장면 이름 끝 _b<이름>). 목표 조합·진화 루트·점수 덮어쓰기
BUILDS = {
    # 달팽이 장판 폭발: 용암 루트, 용암 흔적 위에서 죽은 적이 터지는 부패(용암) 폭발 + 독가시(용암 파편) 웅덩이로 장판을 깔고, 끓는 용암·끈적한 용암으로 키움 (2026-12-15 사용자)
    'lava': {'routes': ['lava'], 'targets': ['corpse', 'spore', 'deadeye'],
             'score': {'magma': 290, 'sticky': 280, 'spread': 270, 'range': 120, 'claw': 120, 'shard': 120},
             'pre': 'P.lavaT=4;'},
    # 장판 딜 위주(사용자 2026-12-16): 장판 피해·크기·지속 + 공격력 + 이속 + 배리어, 마왕 둘레를 일정 거리로 돌며 장판을 깔고 스킬(용암 대분출)은 쿨마다
    'lavaring': {'routes': ['lava'], 'targets': ['spore', 'iron'],
                 'score': {'magma': 300, 'sticky': 300, 'spread': 300, 'claw': 290, 'guard': 285, 'move': 260, 'shard': 220, 'heart': 150, 'armor': 150,
                           'range': 90, 'crit': 40, 'speed': 60, 'blade': 0, 'thunder': 0, 'orb': 5, 'nova': 5, 'aura': 5, 'ignite': 20, 'freeze': 5},
                 'pre': 'P.lavaT=4;window.__OR=200;', 'ban': ['bstorm', 'forge', 'tstorm', 'blastwave', 'fireBone', 'deadeye', 'shock', 'glacier']},
    # lavaring 수정: 방어 조합(철벽) 목표를 빼고 방어막은 1장만, 도는 거리 260
    'lavaringb': {'routes': ['lava'], 'targets': ['spore'],
                  'score': {'magma': 300, 'sticky': 300, 'spread': 300, 'claw': 290, 'guard': 285, 'move': 200, 'shard': 220, 'heart': 60, 'armor': 60,
                            'range': 90, 'crit': 40, 'speed': 60, 'blade': 0, 'thunder': 0, 'orb': 5, 'nova': 5, 'aura': 5, 'ignite': 20, 'freeze': 5},
                  'pre': 'P.lavaT=4;window.__OR=260;window.__ONCE=["guard","move"];', 'ban': ['bstorm', 'forge', 'tstorm', 'blastwave', 'fireBone', 'deadeye', 'shock', 'glacier', 'iron']},
    # 위와 같고 칼날·낙뢰 카드를 빼서 피해를 용암탄·장판·파편 쪽으로 몰기
    'lavapure': {'routes': ['lava'], 'targets': ['spore', 'corpse', 'deadeye'],
                 'score': {'magma': 290, 'sticky': 280, 'spread': 270, 'range': 120, 'claw': 120, 'shard': 200, 'blade': 0, 'thunder': 0, 'orb': 5, 'nova': 5, 'aura': 5},
                 'pre': 'P.lavaT=4;', 'ban': ['bstorm', 'forge', 'tstorm', 'blastwave', 'fireBone']},   # 용암 루트 해금 조건(용암 지대 4초)을 채운 상태로 시작 — 캐릭터 전부 해금과 같은 촬영용 설정
}
# 촬영용 장판 피해 계수(P.trailD, 용암 흔적 피해에만 곱해짐) — 사용자 2026-12-17 "레벨 30까지만, 딜 계수 조정해서 잡게". 실제 게임 밸런스와 다름
for _nm, _k in (('lavaringx', 2), ('lavaringy', 4), ('lavaringz', 7)):
    BUILDS[_nm] = dict(BUILDS['lavaringb'], pre=BUILDS['lavaringb']['pre'] + 'P.trailD=(P.trailD||0)+%d;' % _k)
# 장판이 보스 발밑에 깔리게: 도는 반경을 줄이고 흔적 크기(P.trailR)도 키운다 (같은 촬영용 설정)
for _nm, _r, _k in (('lavatight', 110, 4), ('lavatightb', 150, 4), ('lavatightc', 110, 7), ('lavatightd', 150, 1), ('lavatighte', 150, 2)):
    BUILDS[_nm] = dict(BUILDS['lavaringb'], pre='P.lavaT=4;window.__OR=%d;window.__ONCE=["guard","move"];P.trailD=(P.trailD||0)+%d;P.trailR=(P.trailR||0)+0.6;' % (_r, _k))


def _fight(char, boss, seed, L, build=None):
    bd = BUILDS.get(build, {})
    sc_ = dict(PICK_SCORE, **bd.get('score', {}))
    sc_.update({k: -500 for k in bd.get('ban', [])})   # 조합 카드가 떠도 안 고름
    routes_ = bd.get('routes', ROUTE_PREF.get(char, []))
    tg_ = bd.get('targets', TARGETS_CHAR.get(char, []) + TARGETS_BASE)
    o = "{seed:%d,L:%d,T:20,sp:0,hold:0,boss:true,char:'%s',bk:'%s',tier:%d}" % (seed, L, char, boss, BOSS_TIER.get(boss, 0))
    st = _EP3_SETUP
    for a, b in [("S.chars.wolf=true;", "for(const c in S.chars)S.chars[c]=true;S.diff.max=Math.max(S.diff.max|0,o.tier);"),
                 ("S.diff.sel=0;", "S.diff.sel=o.tier;"),
                 ("G.startGame('wolf')", "G.startGame(o.char)"),
                 ("P.bossK='monkey'", "P.bossK=o.bk"),
                 ("G.raiseCastle();G.enterArena();", "G.raiseCastle();G.enterArena();await new Promise(r=>setTimeout(r,6000));"),
                 ("window.__pick=(" + _EP3_PICK + ")", "window.__pick=(" + _SMART_PICK + ")"),
                 ("window.__pri=o.pri;window.__route=o.route;", "window.__SC=%s;window.__SY=%s;window.__routes=%s;window.__TG=%s;" % (json.dumps(sc_), json.dumps(SYN_RECIPE), json.dumps(routes_), json.dumps(tg_)))]:
        assert a in st, a
        st = st.replace(a, b, 1)
    if bd.get('pre'):
        st = st.replace("const P=G.P;let g=0;", "const P=G.P;let g=0;" + bd['pre'], 1)
    step = _EP4_STEP.replace("window.__f++;", "window.__f++;window.__vt=a.t*1000;", 1).replace(
        " if(G.state==='dead'){", " if(G.state==='win'){G.tick(a.dt);G.render&&G.render();return 'play'}\n if(G.state==='dead'){", 1)
    meta = _EP3_META.replace("picks:", "syn:Object.keys(P.up||{}).filter(k=>(window.__SY||[]).some(y=>y.id===k)),route:P.route||'',char:P.char,picks:", 1)
    return {'init': _SEED2 + _VCLOCK, 'setup': "()=>(" + st + ")(" + o + ")", 'step': step, 'meta': meta, 'settle': 3000}


class _Scenes(dict):
    def __missing__(self, k):
        m = re.match(r'f_([a-z]+)_([a-z]+)_(\d+)_(\d+)(?:_b([a-z]+))?(?:_s(\d+))?$', k)   # _b<빌드>: BUILDS, _s<n>: 앞 n프레임은 찍지 않음
        if not m:
            raise KeyError(k)
        sc = _fight(m.group(1), m.group(2), int(m.group(3)), int(m.group(4)), m.group(5))
        if m.group(6):
            sc = dict(sc, skip=[[0, int(m.group(6))]])
        self[k] = sc
        return sc


SCENES = _Scenes(SCENES)

# 연재 3화(시즌 1 기획서): 달팽이 용암 빌드 Lv.30, 판 f_snail_monkey_8_30_blavatight (v11.02 빌드, 2026-12-17)
# 사용자 "레벨 30까지만, 딜 계수 조정해서 잡게" → 촬영용 용암 피해 계수 +400%(P.trailD, 장판·용암탄에 같이 곱해짐) · 흔적 크기 +60% · 마왕 둘레 반경 110
# 마왕 피해: 대분출 54% · 용암탄 43% · 장판 4% (장판은 게임이 마왕에게 12%만 들어가게 깎음). 남은 체력 160/287
# meta에 rp = [달팽이 x, y, 마왕 x, y](카메라 기준, 1920 화면 단위) → pos.json
SCENES['ep05_snail'] = dict(SCENES['f_snail_monkey_8_30_blavatight'])
SCENES['ep05_snail']['meta'] = SCENES['ep05_snail']['meta'].replace(
    "return {", "const _c=G.cam;return {rp:[Math.round(P.x-_c.x),Math.round(P.y-_c.y),B?Math.round(B.x-_c.x):null,B?Math.round(B.y-_c.y):null],", 1)


# ── 개발 이야기 1편 「마왕 소리가 사실 트림이었다」 (2026-12-24) ─────────────────────
# 도트 확인용 빌드(--dotcheck: 마왕 목록에서 바로 보스방, 체력 무한)로 찍는다. HELL_SURVIVE_BUILD=…/hell_survive_dotcheck.html
#  v10.95(c76eb1f) = 트림·씹는 소리가 실제로 들어 있던 판, 지금 판 = 바뀐 소리
# window.__D(G,B,P,f) = 장면마다 다른 연기(위치·체력). 마왕 체력만 맞춰 패턴을 부르고 패턴·그림·소리는 게임 그대로.
_DEV_SETUP = """async (o)=>{const G=__G,S=G.SAVE;S.set.bgm=o.bgm||0;S.set.sfx=o.sfx===undefined?1:o.sfx;
 document.querySelector('#etcBtn').click();await new Promise(r=>setTimeout(r,300));document.querySelector('#dotBtn').click();await new Promise(r=>setTimeout(r,300));
 document.querySelector('#dotList .broB[data-b="'+o.bk+'"]').click();
 for(let i=0;i<200;i++){if(G.state==='play'&&G.boss)break;await new Promise(r=>setTimeout(r,250))}
 await new Promise(r=>setTimeout(r,o.wait||6000));window.__noRaf=1;__reseed(o.seed||7);window.__f=0;window.__mark={};
 const pre=o.pre||0;for(let i=0;i<pre;i++){__D(G,G.boss,G.P,i-pre);G.P.inv=9;G.tick(1/30);if(G.state!=='play')break}
 for(const n of document.querySelectorAll('body *')){const t=(n.childElementCount?'':n.textContent)||'';if(t.indexOf('마왕 목록')>=0)n.style.display='none'}
 return [G.state,G.boss&&G.boss.st]}"""
_DEV_STEP = """(a)=>{const G=__G,P=G.P,B=G.boss;window.__vt=a.t*1000;if(G.banner)G.banner.t=0;P.skillTipT=0;P.hp=P.max;P.inv=9;P.hitT=0;__D(G,B,P,window.__f);window.__f++;
 if(G.state!=='play')return G.state;G.tick(a.dt);if(G.banner)G.banner.t=0;G.render();return 'play'}"""
_DEV_META = "()=>{const G=__G,P=G.P,B=G.boss;return {st:B?B.st:'',an:B?B.an:'',bx:B?Math.round(B.x-G.cam.x):0,by:B?Math.round(B.y-G.cam.y):0,px:Math.round(P.x-G.cam.x),py:Math.round(P.y-G.cam.y),hp:B?B.hp/B.max:0}}"
# 이독버섯: 늑대가 둘레를 돌아 웅덩이가 깔린 뒤, 마왕 아래에 서서 체력 70%를 넘기면 [독 역류]. 졸개는 치우고(화면 정리) 늑대 기본 공격은 멈춘다
_D_TOX = """window.__D=(G,B,P,f)=>{const j=G.joy;if(!B)return;for(let i=G.enemies.length-1;i>=0;i--)if(G.enemies[i]!==B)G.enemies.splice(i,1);P.atkT=9;P.cd=9;P.at=9;
 if(f<0){const c=window.__c0||(window.__c0={x:B.x,y:B.y});const w=f*0.05;B.hp=B.max;if(B.st!=='chase'&&B.st!=='recover'){B.st='chase';B.an='walk';B.stT=2;B.tele=[]}
  j.on=true;const tx=c.x+Math.cos(w)*o_r-P.x,ty=c.y+Math.sin(w)*o_r*0.62-P.y,m=Math.hypot(tx,ty)||1;j.x=tx/m;j.y=ty/m;return}
 j.on=false;if(f===0){B.st='chase';B.an='walk';B.stT=9;B.tele=[];P.x=B.x+o_dx;P.y=B.y+o_dy}
 if(f>=o_at&&!window.__mark.r){B.st='chase';B.stT=9;B.tele=[];B.hp=B.max*0.69;window.__mark.r=f}}"""


def _dev(bk, d, seed=7, pre=0, wait=6000, sfx=1, bgm=0):
    return {'init': _SEED2 + _VCLOCK, 'step': _DEV_STEP, 'meta': _DEV_META, 'settle': 300,
            'setup': "()=>{" + d + ";return (" + _DEV_SETUP + ")({bk:'%s',seed:%d,pre:%d,wait:%d,sfx:%s,bgm:%s})}" % (bk, seed, pre, wait, sfx, bgm)}


def _tox(at=20, dx=0, dy=120, r=190, pre=900, seed=7):
    return _dev('tox', _D_TOX.replace('o_dx', str(dx)).replace('o_dy', str(dy)).replace('o_at', str(at)).replace('o_r', str(r)), pre=pre, seed=seed)


SCENES['dev1_tox'] = _tox()
