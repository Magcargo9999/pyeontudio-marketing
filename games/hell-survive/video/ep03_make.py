"""3편 「지하 1층 마왕인데 신입 먹이가 이상하다」 #001 — 웹소설 뷰어형.
장면 ep3_field(성장) · ep3_boss(원숭이 마왕전)의 캡처로 편집표(EDL)와 글자층(core/shorts/src/ep03.json)을 만든다.
문구는 글쓰기 스킬 승인 전 임시. 사실(카드·진화 이름, 결과)은 캡처 메타와 facts.md 기준.
사용: python3 games/hell-survive/video/ep03_make.py → out/ep3/edl.json
"""
import json, os

ROOT = os.path.dirname(os.path.abspath(__file__)) + '/../../..'
F = 'out/hell-survive/ep3_field'
B = 'out/hell-survive/ep3_boss'
FM = json.load(open(f'{ROOT}/{F}/meta.json'))
BM = json.load(open(f'{ROOT}/{B}/meta.json'))
POS = {p[0]: p for p in json.load(open(f'{ROOT}/{B}/pos.json'))}
DEAD = next(i for i, m in enumerate(BM) if m['st'] == 'dead')
PANEL = DEAD + 52                                     # 게임 결과 창이 뜨는 프레임(화면 밝기로 확인 1000)
PICK = [i for i in range(1, len(FM)) if len(FM[i]['picks']) != len(FM[i - 1]['picks'])]
PN = FM[-1]['picks']
TOP = 760

def bcrop(a, b):
    """마왕전: 늑대와 마왕이 같이 들어오게 두 위치의 가운데로 창을 둔다(4K = 위치×2 + 화면 가운데)."""
    xs = []
    for i in range(a, b):
        p = POS.get(i)
        if p and p[3] is not None:
            xs.append(((p[1] + p[3]) / 2) * 2 + 1920)
    cx = sum(xs) / len(xs) if xs else 1920
    return max(0, min(3840 - 1080, int(cx - 540))), 560

shots, lines = [], []
cur = [0]
def shot(src, a, b, x=1380, y=500, pad=0):
    shots.append({'src': src, 'a': a, 'b': b, 'x': x, 'y': y, 'pad': pad})
    s = cur[0]
    cur[0] += b - a + pad
    return s
def say(at, page, kind, text, sub=None):
    l = {'at': at, 'page': page, 'kind': kind, 'text': text}
    if sub:
        l['sub'] = sub
    lines.append(l)

# 1. 지금(마왕전) → 회상. 첫 화면부터 시스템 창
t = shot(B, 30, 80, bcrop(30, 80)[0], 210)   # 마왕 HUD·안내 줄은 창 위로 빠지게
say(t - 6, 0, 'sys', '[마왕전] 원숭이 마왕', '지하 1층')   # 첫 프레임부터 다 보이게
say(t + 10, 0, 'line', '녀석이 내 방까지 왔다.')
say(t + 32, 0, 'line', '처음 떨어졌을 땐,')
# 2. 새끼 늑대 Lv.1
t = shot(F, 0, 19); say(t + 2, 0, 'line', '새끼 늑대. Lv.1.')
t = shot(F, PICK[0] + 1, PICK[1] - 13); say(t + 2, 0, 'big', '먹이였다.')
# 3. 레벨업 기록 (발톱만 네 번)
say(cur[0], 1, 'log', PN[0], 'Lv.2')
for k in range(1, 5):
    t = shot(F, PICK[k] + 1, PICK[k] + 19)
    say(t + 1, 1, 'log', PN[k], f'Lv.{k + 2}')
say(cur[0] - 6, 1, 'line', '발톱만 네 번 갈았다.')
t = shot(F, PICK[4] + 19, PICK[4] + 40); say(t + 8, 1, 'line', '…성실하네.')
# 4. 회전 칼날
t = shot(F, PICK[5] + 1, PICK[5] + 44)
say(t + 1, 1, 'log', PN[5], 'Lv.7'); say(t + 12, 1, 'line', '…잠깐.'); say(t + 26, 1, 'big', '칼을 돌린다고?')
# 5. 급소·불길 → 진화
t = shot(F, PICK[6] + 1, PICK[6] + 22); say(t + 1, 2, 'log', PN[6], 'Lv.8')
t = shot(F, PICK[7] + 1, PICK[8] - 2); say(t + 1, 2, 'log', PN[7], 'Lv.9'); say(t + 12, 2, 'line', '불도 붙였고.')
t = shot(F, PICK[8], PICK[9] - 13)   # Lv.11 카드 화면 전까지
say(t + 4, 2, 'sys', '[진화] 새끼 늑대 → 지옥늑대'); say(t + 30, 2, 'line', '진화까지 해?'); say(t + 48, 2, 'line', '인수인계서 어디 뒀더라.')
# 6. 마왕전
a, b = 60, 126
t = shot(B, a, b, *bcrop(a, b))
say(t + 2, 3, 'line', '그리고 지금.'); say(t + 22, 3, 'line', '여기가 내 방이다.'); say(t + 44, 3, 'line', '물러설 곳은 없다.')
a, b = 176, 236
t = shot(B, a, b, *bcrop(a, b))
say(t + 4, 3, 'line', '칼날. 불. 발톱 네 번.'); say(t + 34, 3, 'big', '…무섭네.')
a, b = 860, DEAD
t = shot(B, a, b, *bcrop(a, b))
say(t, 4, 'line', '……'); say(t + 44, 4, 'line', '어라. 비틀거린다?')
a, b = DEAD, PANEL
t = shot(B, a, b, *bcrop(a, b))
say(t + 2, 4, 'sys', '[늑대가 쓰러졌습니다]'); say(t + 20, 4, 'big', '……어?'); say(t + 34, 4, 'line', '이겼다.')
# 7. 게임 결과 창: 다시 도전 (R)
t = shot(B, PANEL, PANEL + 36, 1380, 500, pad=50)
say(t + 2, 4, 'line', '인수인계서는 넣어 두자.'); say(t + 22, 5, 'line', '근데 저 버튼.'); say(t + 36, 5, 'big', '다시 도전?')
END = cur[0] - 34

edl = {'fps': 30, 'top': TOP, 'shots': shots}
os.makedirs(f'{ROOT}/out/ep3', exist_ok=True)
json.dump(edl, open(f'{ROOT}/out/ep3/edl.json', 'w'))
ov = {'total': cur[0], 'top': TOP, 'ep': '#001', 'epTitle': '신입 먹이', 'pov': '지하 1층 마왕 시점', 'portrait': 'ep03_monkey.png',
      'lines': lines, 'end': {'from': END, 'next': '다음 화 · 그 먹이가 다시 내려왔다', 'title': ['먹이에서', '마왕까지'], 'sub': '웹 데모 · preytodemonlord.org'}}
json.dump(ov, open(f'{ROOT}/core/shorts/src/ep03.json', 'w'), ensure_ascii=False)
print(f'{len(shots)}컷 {cur[0]}프레임 ({cur[0] / 30:.1f}초) · 쓰러짐 {DEAD} · 고른 프레임 {PICK}')
print(PN)
