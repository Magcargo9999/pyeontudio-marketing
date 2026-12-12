"""평행세계 2편 다시(빌드 비교): 캡처 메타(build_a·build_b)에서 편집표(EDL)와 글자층 JSON을 만든다.
사용: python3 games/hell-survive/video/ep02b_make.py   → out/ep2b/edl.json, core/shorts/src/ep02b.json
"""
import json, os

ROOT = os.path.dirname(os.path.abspath(__file__)) + '/../../..'
A = json.load(open(f'{ROOT}/out/hell-survive/build_a/meta.json'))
B = json.load(open(f'{ROOT}/out/hell-survive/build_b/meta.json'))
DEAD_A = next(i for i, m in enumerate(A) if m['st'] == 'dead')
DEAD_B = next((i for i, m in enumerate(B) if m['st'] == 'dead'), -1)
PICK = [i for i in range(1, len(A)) if len(A[i]['picks']) != len(A[i - 1]['picks'])]  # 고른 직후 프레임 (A·B 같음)

N, H = (1380, 440), (420, 60)  # 보통 컷 창(4K), 카드 화면 창(1/2 축소 1920x1080 기준)
BN = (1380, 560)               # 아래 판은 늑대를 조금 위로(아래쪽 인스타 글자 피함)
shots = []
def sh(a, b, half=False):
    s = {'a': a, 'b': b, 'x': (H if half else N)[0], 'y': (H if half else N)[1]}
    if not half:
        s['bx'], s['by'] = BN
    else:
        s['bx'], s['by'] = H
        s['half'] = True
    shots.append(s)

sh(DEAD_A - 38, DEAD_A + 8)                 # 미리 보기: 위 판이 쓰러지는 순간
sh(0, 30)                                   # 처음
sh(30, PICK[0] + 2, half=True)              # 레벨업 1 카드 화면
sh(PICK[0] + 2, PICK[0] + 32)
sh(PICK[1] - 12, PICK[1] + 2, half=True)    # 레벨업 2 카드 화면
sh(PICK[1] + 2, PICK[1] + 32)
for p in PICK[2:]:                          # 레벨업 3~12: 고른 직후 14프레임씩
    sh(p, p + 14)
sh(1040, 1100)                              # 다 갖춘 뒤 몰아 잡기
sh(DEAD_A - 50, DEAD_A + 10)                # 막바지: 위 판 쓰러짐
sh(DEAD_A + 10, DEAD_A + 50)                # 끝 화면 밑 (게임 결과 창이 +52에 떠서 그 전에 끊고 멈춰 둠)
shots[-1]['pad'] = 46   # 끝 화면 1.5초 이상(pyeon-shorts 3절 7번, 2026-12-12)

edl = {'fps': 30, 'top': 'out/hell-survive/build_a', 'bottom': 'out/hell-survive/build_b', 'shots': shots}
os.makedirs(f'{ROOT}/out/ep2b', exist_ok=True)
json.dump(edl, open(f'{ROOT}/out/ep2b/edl.json', 'w'))

# 출력 프레임 → 원본 프레임
src = []
starts = []
for s in shots:
    starts.append(len(src))
    src += list(range(s['a'], s['b'])) + [s['b'] - 1] * s.get('pad', 0)
total = len(src)
TEASE = shots[0]['b'] - shots[0]['a']

def nm(n):
    if '(' in n:
        return '진화 · ' + n.split('(')[0].strip(), True
    return n, False

def side(M, dead_src):
    kills = [M[s]['kills'] for s in src]
    picks = []
    final = M[-1]['picks']
    for o, s in enumerate(src):
        if o < TEASE:
            continue
        have = len(M[s]['picks'])
        while len(picks) < have:
            name, evo = nm(final[len(picks)])
            picks.append({'at': o, 'name': name, 'evo': evo})
    dead = []
    if dead_src >= 0:
        run = None
        for o, s in enumerate(src):
            d = s >= dead_src
            if d and run is None:
                run = o
            if not d and run is not None:
                dead.append([run, o]); run = None
        if run is not None:
            dead.append([run, total])
    return kills, picks, dead

ka, pa, da = side(A, DEAD_A)
kb, pb, db = side(B, DEAD_B)
c0, c1 = starts[2], starts[4]
card_y = 424 - H[1]
def rect(k, bottom):
    return [244 + 204 * k, card_y + (960 if bottom else 0), 184, 236]

ov = {
    'total': total, 'accent': '#e0384c',
    'hud': {'from': 0, 'to': starts[-1] + 22},
    'teaser': TEASE,
    'cards': [[c0, c0 + shots[2]['b'] - shots[2]['a']], [c1, c1 + shots[4]['b'] - shots[4]['a']]],
    'boxes': [],  # 아래에서 채움(카드 위치는 화면 보고 정함)
    'top': {'label': 'A', 'sub': '공격 카드만', 'deadText': '쓰러짐', 'kills': ka, 'picks': pa, 'dead': da},
    'bottom': {'label': 'B', 'sub': '생존 카드만', 'deadText': '쓰러짐', 'kills': kb, 'picks': pb, 'dead': db},
    'bands': [
        {'from': 0, 'dur': TEASE, 'text': f"{A[-1]['kills']}마리 잡은 쪽이 먼저 쓰러졌습니다"},
        {'from': TEASE + 4, 'dur': 70, 'text': '같은 판, 같은 조종', 'sub': '레벨업 12번만 다르게 골랐습니다'},
        {'from': starts[-2] + (DEAD_A - shots[-2]['a']) + 2, 'dur': 26, 'text': f"B는 살아남음 · 처치 {B[src[-1]]['kills']}"},
    ],
    'cuts': [{'at': starts[6], 'text': '레벨업 3 → 12'}, {'at': starts[-2], 'text': f"{shots[-2]['a'] // 30}초 지점"}],
    'end': {'from': starts[-1] + 19, 'title': ['먹이에서', '마왕까지'], 'sub': ''}   # 데모 주소는 빼 둠(사용자 2026-12-12),
}
# 카드 위치: 레벨업 1·2에서 고른 카드가 몇 번째였는지 (화면 확인값, 0부터)
POS = json.load(open(f'{ROOT}/out/ep2b/pos.json')) if os.path.exists(f'{ROOT}/out/ep2b/pos.json') else {}
for i, (c, sidx) in enumerate([(c0, 2), (c1, 4)]):
    r = []
    if f'a{i}' in POS: r.append(rect(POS[f'a{i}'], False))
    if f'b{i}' in POS: r.append(rect(POS[f'b{i}'], True))
    n = shots[sidx]['b'] - shots[sidx]['a']
    ov['boxes'].append({'from': c + 3, 'dur': n - 4, 'rects': r})
json.dump(ov, open(f'{ROOT}/core/shorts/src/ep02b.json', 'w'), ensure_ascii=False)
print(f'{len(shots)}컷 {total}프레임 ({total / 30:.1f}초) · A 쓰러짐 {DEAD_A} · B 쓰러짐 {DEAD_B} · 고른 프레임 {PICK}')
print('A', A[-1]['kills'], [p['name'] for p in pa]); print('B', B[-1]['kills'], [p['name'] for p in pb])
