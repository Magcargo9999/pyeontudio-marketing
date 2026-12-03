"""먹이에서 마왕까지 — 캡처용 연결 설정.

게임 빌드: hell-survive 저장소에서 `python3 src/build.py` 로 만든 build/hell_survive.html.
다른 위치면 환경 변수 HELL_SURVIVE_BUILD 에 파일 경로를 넣는다.
장면 JS는 게임 저장소 tools/steam_trailer.py · tools/h301.py 의 방식을 옮긴 것이다 (게임 코드는 건드리지 않는다).
"""
import os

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
