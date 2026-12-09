"""seed_search 결과(jsonl)를 사람이 보는 표(seed-bank.md)로. 사용: python3 core/capture/seed_bank.py 결과.jsonl … > games/<게임>/seed-bank.md"""
import json, sys, collections
NAME = {'wolf': '늑대', 'snail': '달팽이', 'archer': '궁수', 'chimera': '키메라', 'lizard': '리자드', 'gun': '악마 총잡이', 'octo': '문어',
        'ghost': '구슬 유령', 'twins': '사슬 악마', 'fish': '물고기'}
BOSS = {'monkey': '원숭이 마왕(지하 1층)', 'eye': '심연의 마안군주(지하 2층)'}
rs = {}
for p in sys.argv[1:]:
    for l in open(p):
        r = json.loads(l); rs[r['scene']] = r
def key(s):
    _, c, b, sd, L = s.split('_'); return c, b, int(sd), int(L)
print('# 판 찾기 결과 (몰아 찍기)\n')
print('자동 생성: `python3 core/capture/seed_bank.py out/seedbank/*.jsonl`. 카드 고르는 기준은 `pick-rules.md`. 화면 없이 돌린 결과라 캡처하면 같은 판이 나온다(난수·시계 고정).')
print('장면 이름 `f_<캐릭터>_<마왕>_<난수>_<레벨>`을 그대로 `capture.py`에 넣으면 찍힌다. 프레임은 30fps 기준 마왕방 입장부터.\n')
by = collections.defaultdict(list)
for s, r in rs.items():
    if 'error' in r: continue
    c, b, sd, L = key(s); by[(b, c)].append((sd, L, r))
for b in BOSS:
    rows = [(c, v) for (bb, c), v in by.items() if bb == b]
    if not rows: continue
    n = sum(len(v) for _, v in rows); w = sum(1 for _, v in rows for x in v if x[2].get('win', -1) > 0)
    print(f'## {BOSS[b]} — {n}판 중 {w}승\n')
    print('| 캐릭터 | 판 | 승 | 이긴 판 (걸린 시간 · 남은 체력 · 조합) | 진 판 마왕 최저 체력 |')
    print('|---|---|---|---|---|')
    for c, v in sorted(rows, key=lambda x: list(NAME).index(x[0]) if x[0] in NAME else 99):
        wins = [f"`f_{c}_{b}_{sd}_{L}` {x['win']/30:.0f}초 · {x['hp']}/{x['max']} · {'+'.join(x['syn']) or '-'}" for sd, L, x in sorted(v, key=lambda t: t[0]) if x.get('win', -1) > 0]
        lose = [f"{x['boss_min']}%" for sd, L, x in sorted(v, key=lambda t: t[0]) if x.get('win', -1) <= 0]
        print(f"| {NAME.get(c, c)} | {len(v)} | {len(wins)} | {'<br>'.join(wins) or '-'} | {' '.join(lose) or '-'} |")
    print()
