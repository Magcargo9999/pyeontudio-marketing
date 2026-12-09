"""3편 #002 「그 먹이가 다시 내려왔다」 — 웹소설 뷰어형 2화.
같은 늑대(난수 9)가 공격 스킬 카드만, 조합 카드 3장(칼날 폭풍·급소 사냥꾼·달궈진 칼날)을 맞춰 Lv.30으로 지하 1층 원숭이 마왕을 잡는다(실제 결과).
장면 ep4_boss(880~1180, 1960~2273) · ep4_boss_end(2200~, 처치 뒤 승리 화면). 문구는 글쓰기 스킬 승인 전 임시.
사용: python3 games/hell-survive/video/ep04_make.py → out/ep4/edl.json, core/shorts/src/ep04.json
"""
import json, os

ROOT = os.path.dirname(os.path.abspath(__file__)) + '/../../..'
B = 'out/hell-survive/ep4_boss'
E = 'out/hell-survive/ep4_boss_end'
BM = json.load(open(f'{ROOT}/{B}/meta.json'))
EM = json.load(open(f'{ROOT}/{E}/meta.json'))
POS = {p[0]: p for p in json.load(open(f'{ROOT}/{B}/pos.json'))}
ALL = BM[0]['all']                                     # 마왕전 전에 고른 카드 (레벨:이름)
SYN = [(a.split(':')[0], a.split(':')[1].replace('★', '').strip()) for a in ALL if '★' in a]
WIN = next(i for i, m in enumerate(EM) if m['st'] == 'win')
PANEL = 2345                                           # 승리 창(화면 밝기로 확인)
TOP = 760

def hp(i):
    return round(BM[i]['bhp'] / BM[i]['bmax'] * 100)

def bcrop(a, b):
    xs = [((POS[i][1] + POS[i][3]) / 2) * 2 + 1920 for i in range(a, b) if i in POS and POS[i][3] is not None]
    cx = sum(xs) / len(xs) if xs else 1920
    return max(0, min(3840 - 1080, int(cx - 540))), 560

shots, lines = [], []
cur = [0]
def shot(src, a, b, x=None, y=None, pad=0):
    if x is None:
        x, y = bcrop(a, b)
    shots.append({'src': src, 'a': a, 'b': b, 'x': x, 'y': y, 'pad': pad})
    s = cur[0]
    cur[0] += b - a + pad
    return s
def say(at, page, kind, text, sub=None):
    l = {'at': at, 'page': page, 'kind': kind, 'text': text}
    if sub:
        l['sub'] = sub
    lines.append(l)

# v2(2026-12-09, 글쓰기 스킬 pyeon-post 적용): 1화와 다른 첫 줄(1화 끝 예고를 받음) · 1화 사실과 맞춤(발톱만 → 공격 카드면 다) ·
# 숫자로 구체화(Lv.25 → 30) · 게임 몰라도 아는 말(조합…? → 공부를 해 왔네) · 1화 대사 되받기(넣어 두자 → 꺼내야겠다)
t = shot(B, 890, 960)
say(t - 6, 0, 'sys', '[알림] 그 먹이가 다시 내려왔습니다', '지하 1층')
say(t + 10, 0, 'line', 'Lv.30.')
say(t + 30, 0, 'line', '지난번엔 25였다.')
t = shot(B, 960, 1060)
say(t + 2, 1, 'line', '지난번엔 공격 카드면 다 집더니,')
for k, (lv, nm) in enumerate(SYN):
    say(t + 34 + 14 * k, 1, 'log', nm, f'조합 · Lv.{lv}')
t = shot(B, 1060, 1180)
say(t + 2, 1, 'line', '이번엔 짝을 맞춰 왔다.')
say(t + 34, 1, 'big', '공부를 해 왔네.')
say(t + 70, 2, 'line', '괜찮다. 지난번엔 이겼다.')
t = shot(B, 1960, 2100)
say(t + 2, 2, 'sys', f'[원숭이 마왕] 남은 체력 {hp(1960)}%')
say(t + 40, 2, 'line', '…아프다.')
say(t + 76, 2, 'line', '이건 진짜 아프다.')
t = shot(B, 2100, 2200)
say(t + 2, 3, 'sys', f'[원숭이 마왕] 남은 체력 {hp(2100)}%')
say(t + 44, 3, 'big', '잠깐만.')
t = shot(E, 2200, PANEL - 1)
say(t + 32, 4, 'sys', f'[원숭이 마왕] 남은 체력 {hp(2232)}%')
say(t + 52, 4, 'line', '말로 하자.')
say(t + (WIN - 2200), 4, 'sys', '[원숭이 마왕이 쓰러졌습니다]')
say(t + (WIN - 2200) + 30, 5, 'line', '넣어 뒀던 인수인계서.')
say(t + (WIN - 2200) + 52, 5, 'big', '꺼내야겠다.')
t = shot(E, PANEL, PANEL + 25, 1380, 500, pad=56)
END = t + 22

edl = {'fps': 30, 'top': TOP, 'shots': shots}
os.makedirs(f'{ROOT}/out/ep4', exist_ok=True)
json.dump(edl, open(f'{ROOT}/out/ep4/edl.json', 'w'))
ov = {'total': cur[0], 'top': TOP, 'ep': '#002', 'epTitle': '다시 내려온 먹이', 'pov': '지하 1층 마왕 시점', 'portrait': 'ep03_monkey.png',
      'lines': lines, 'end': {'from': END, 'next': '다음 화 · 지하 2층 마왕에게 인수인계', 'title': ['먹이에서', '마왕까지'], 'sub': '웹 데모 · preytodemonlord.org'}}
json.dump(ov, open(f'{ROOT}/core/shorts/src/ep04.json', 'w'), ensure_ascii=False)
print(f'{len(shots)}컷 {cur[0]}프레임 ({cur[0] / 30:.1f}초) · 처치 {WIN} · 조합 {SYN} · 체력 {hp(1960)}% {hp(2100)}%')
