"""커뮤니티 글 계측 데이터(research/data/posts-*.csv)를 요약한다.

글 본문은 저장하지 않는다. CSV에는 숫자로 된 구조 지표와 반응(조회·추천·댓글)만 있다.
사용:
  python3 core/skills/corpus_stats.py research/data/posts-batch1.csv
출력: 출처별 기본값(중앙값·비율)과, 출처·연도 안에서 반응 상위 25% vs 하위 25%의 차이.
"""
import csv, sys, statistics as st
from collections import defaultdict

NUM = ['view', 'rec', 'reply', 'tlen', 'tNum', 'tQ', 'tBr', 'chars', 'lines', 'paras', 'med', 'max', 'short',
       'fPct', 'pPct', 'uPct', 'nPct', 'bullet', 'sect', 'greet', 'intro', 'ai', 'link', 'qEnd', 'qCount', 'bang',
       'kk', 'emoji', 'imgs', 'vids']


def load(paths):
    rows = []
    for p in paths:
        with open(p, encoding='utf-8') as f:
            for r in csv.DictReader(f):
                for k in NUM:
                    if k in r and r[k] != '':
                        r[k] = float(r[k])
                rows.append(r)
    return rows


def feats(r):
    """사람이 읽을 수 있는 특징으로 바꾼다."""
    reg = max((('존댓말', r['fPct']), ('반말', r['pPct']), ('음슴체', r['uPct']), ('명사형', r['nPct'])), key=lambda x: x[1])[0]
    return {
        '본문 글자(공백 제외)': r['chars'],
        '줄 수': r['lines'],
        '문단 수': r['paras'],
        '줄 길이 중앙값': r['med'],
        '30자 이하 줄 %': r['short'],
        '존댓말 끝 %': r['fPct'],
        '반말 끝 %': r['pPct'],
        '음슴체 끝 %': r['uPct'],
        '제목 글자': r['tlen'],
        '그림 장수': r['imgs'],
        '영상 수': r['vids'],
        # 있다/없다 비율
        '[비율] 주 말투 존댓말': 1 if reg == '존댓말' else 0,
        '[비율] 주 말투 반말': 1 if reg == '반말' else 0,
        '[비율] 주 말투 음슴체': 1 if reg == '음슴체' else 0,
        '[비율] 인사로 시작': r['greet'],
        '[비율] 첫 두 줄에 자기소개(~입니다)': r['intro'],
        '[비율] 개조식 줄(-, 1.) 3개 이상': 1 if r['bullet'] >= 3 else 0,
        '[비율] ■·[ ] 소제목 있음': 1 if r['sect'] >= 1 else 0,
        '[비율] AI 언급': 1 if r['ai'] >= 1 else 0,
        '[비율] 본문 링크': 1 if r['link'] >= 1 else 0,
        '[비율] 질문으로 끝남': r['qEnd'],
        '[비율] 느낌표 있음': 1 if r['bang'] >= 1 else 0,
        '[비율] ㅋㅋ·ㅎㅎ 있음': 1 if r['kk'] >= 1 else 0,
        '[비율] 이모지 있음': 1 if r['emoji'] >= 1 else 0,
        '[비율] 영상·움짤 있음': 1 if r['vids'] >= 1 else 0,
        '[비율] 그림 없음': 1 if r['imgs'] + r['vids'] == 0 else 0,
        '[비율] 제목에 숫자': r['tNum'],
        '[비율] 제목에 [ ]·( )': r['tBr'],
        '[비율] 제목이 질문': r['tQ'],
    }


def summarize(vals, key):
    if key.startswith('[비율]'):
        return f"{round(100 * sum(vals) / len(vals))}%"
    return f"{st.median(vals):g}"


def score(r):
    # 반응: 추천을 주로, 댓글을 보조로 (조회는 노출 위치·시기에 크게 흔들려서 보조로만)
    return r['rec'] * 3 + r['reply'] + r['view'] / 200


def main(paths):
    rows = load(paths)
    by = defaultdict(list)
    for r in rows:
        by[r['src']].append(r)
    print(f"# 전체 {len(rows)}개 글\n")
    keys = list(feats(rows[0]).keys())
    # 1. 출처별 기본값
    print('## 출처별 기본값 (중앙값 또는 비율)\n')
    srcs = sorted(by)
    print('| 지표 | ' + ' | '.join(f"{s} ({len(by[s])})" for s in srcs) + ' |')
    print('|---|' + '---|' * len(srcs))
    for k in ['조회', '추천', '댓글']:
        f = {'조회': 'view', '추천': 'rec', '댓글': 'reply'}[k]
        print(f"| {k} 중앙값 | " + ' | '.join(f"{st.median([r[f] for r in by[s]]):g}" for s in srcs) + ' |')
    for k in keys:
        print(f"| {k} | " + ' | '.join(summarize([feats(r)[k] for r in by[s]], k) for s in srcs) + ' |')
    # 2. 반응 상위 vs 하위 (출처·연도 안에서 순위를 매겨 섞음)
    # 같은 달(글이 8개 미만이면 같은 해) 안에서 순위 — 오래된 글일수록 조회가 쌓이는 문제를 줄인다
    by_m = defaultdict(list)
    for r in rows:
        by_m[(r['src'], (r.get('date') or '')[:7])].append(r)
    groups = defaultdict(list)
    for (src, m), rs in by_m.items():
        groups[(src, m if len(rs) >= 8 else m[:4])].extend(rs)
    top, bot = [], []
    for g, rs in groups.items():
        if len(rs) < 8:
            continue
        rs = sorted(rs, key=score)
        q = max(1, len(rs) // 4)
        bot += rs[:q]
        top += rs[-q:]
    print(f"\n## 반응 상위 25% vs 하위 25% (출처·연도 안에서 순위, 상위 {len(top)} / 하위 {len(bot)})\n")
    print('반응 점수 = 추천×3 + 댓글 + 조회/200. 차이가 큰 줄만 의미 있게 본다(표본이 작고 인과가 아님).\n')
    print('| 지표 | 상위 | 하위 |')
    print('|---|---|---|')
    for k in keys:
        print(f"| {k} | {summarize([feats(r)[k] for r in top], k)} | {summarize([feats(r)[k] for r in bot], k)} |")


if __name__ == '__main__':
    main(sys.argv[1:])
