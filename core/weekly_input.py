"""주간 패키지 ① 입력 — 게임 저장소에서 그 주 변경점을 뽑아 소재 후보 목록을 만든다 (읽기만 한다).
사용:
  python3 core/weekly_input.py hell-survive --since 2026-11-25            # 날짜 이후 커밋
  python3 core/weekly_input.py hell-survive --since 2026-11-25 --write    # games/<게임>/weekly/<연-주차>/input.md 로 저장
설정: games/<게임>/weekly/config.json  {"repo": 게임 저장소 경로, "changelog": 저장소 안 변경 기록 경로}
분류는 낱말 기준 추정이다(사람이 다시 본다). '홍보 후보'는 새 마왕·캐릭터·지옥·모드처럼 화면으로 보여 줄 수 있는 것.
"""
import argparse, datetime, json, os, re, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KINDS = [
    ('새 콘텐츠', r'신규|새 |추가|해금|지옥|마왕|캐릭터|보스|모드|스킨|업적'),
    ('밸런스', r'상향|하향|밸런스|체력|공격력|쿨|확률|%|배율'),
    ('버그', r'버그|수정|오류|렉|고침|정정'),
    ('UI·표시', r'UI|창|표시|도트 UI|글꼴|아이콘|설명'),
]
PROMO = r'신규|새 [^ ,·]*(마왕|캐릭터|천사|보스|지옥|모드|맵)|\d+지옥으로|마왕 재배치|모드 추가|보스 러시|진화|기믹|반전|패턴'


def kind_of(s):
    ks = [k for k, p in KINDS if re.search(p, s)]
    return ks or ['기타']


def main():
    a = argparse.ArgumentParser()
    a.add_argument('game')
    a.add_argument('--since', required=True, help='YYYY-MM-DD')
    a.add_argument('--write', action='store_true')
    o = a.parse_args()
    cfg = json.load(open(os.path.join(ROOT, 'games', o.game, 'weekly', 'config.json'), encoding='utf-8'))
    repo = cfg['repo']
    log = subprocess.run(['git', '-C', repo, 'log', f'--since={o.since} 00:00:00', '--pretty=format:%ad\t%h\t%s', '--date=short'],
                         capture_output=True, text=True).stdout.strip().splitlines()
    commits = [l.split('\t', 2) for l in log if l]
    # CHANGELOG에서 그 기간 커밋 제목에 나온 버전 줄을 찾아 붙인다
    ch = open(os.path.join(repo, cfg['changelog']), encoding='utf-8').read() if cfg.get('changelog') else ''
    rows = []
    for d, h, s in commits:
        v = re.match(r'v?(\d+\.\d+)', s)
        extra = ''
        if v and ch:
            m = re.search(r'^- ' + re.escape(v.group(1)) + r' (.+)$', ch, re.M)
            if m:
                extra = m.group(1)[:300]
        text = s + ' ' + extra
        rows.append((d, h, s, extra, kind_of(text), bool(re.search(PROMO, text))))
    today = datetime.date.today()
    y, w, _ = today.isocalendar()
    out = [f'# 주간 입력 — {o.game} ({o.since} ~ {today}, {y}-W{w:02d})', '',
           f'커밋 {len(rows)}개. 분류·홍보 후보는 낱말로 추정한 것 — 사람이 확인. 수치·이름은 facts.md와 대조 후 사용.', '',
           '| 날짜 | 커밋 | 내용 | 분류 | 홍보 후보 |', '|---|---|---|---|---|']
    for d, h, s, extra, ks, promo in rows:
        out.append(f"| {d} | {h} | {s.replace('|', '/')} | {'·'.join(ks)} | {'●' if promo else ''} |")
    out += ['', '## 홍보 후보 메모 (영상 장면 연결)',
            '- 새 마왕 → `boss_<id>` 장면 / 새 지옥·기믹 → `hellN`·전용 장면 / 새 캐릭터 → `<id>_horde` (games/<게임>/content-bank.md)',
            '- 버그·밸런스만 있는 주 → 디시 일지("고친 것 하나") 소재, SNS는 #ScreenshotSaturday 진행 화면']
    md = '\n'.join(out) + '\n'
    if o.write:
        d = os.path.join(ROOT, 'games', o.game, 'weekly', f'{y}-W{w:02d}')
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, 'input.md'), 'w', encoding='utf-8').write(md)
        print('저장:', os.path.join(d, 'input.md'))
    else:
        print(md)


if __name__ == '__main__':
    main()
