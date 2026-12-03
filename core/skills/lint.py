"""원고 점검기 — 글쓰기 스킬이 만든 원고를 내보내기 전에 기계적으로 확인한다.
사람이 읽어야 하는 것(재미, 어색함)은 못 본다. 규칙에 어긋나는 것만 잡는다.

사용:
  python3 core/skills/lint.py hell-survive x 원고.txt
  python3 core/skills/lint.py hell-survive threads - < 원고.txt
채널: x, threads, instagram, shorts_title, reddit_title, dc, community, note, bahamut (core/skills/lint_rules.json)

확인하는 것
 1. 길이 — 채널 상한(X는 한·중·일 글자를 2로 세는 가중 길이)
 2. 링크 — X·쓰레드 본문 링크 금지(첫 답글로)
 3. 용어 — 게임별 금지어·바꿀 말 (games/<게임>/lint_terms.json)
 4. 숫자 — 원고의 숫자가 facts.md에 있는지(없으면 경고: 사실 확인 필요)
 5. 공통 금지 표현 — 과장 최상급, 미끼 문구, 해시태그 과다
 6. 고지 — 디시 등 AI 고지 의무 채널에서 고지 문구가 있는지
종료 코드: 오류가 하나라도 있으면 1.
"""
import json, os, re, sys, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def x_weight(s):
    """X 가중 길이: 한·중·일·전각 문자는 2, 나머지 1 (URL은 23으로 친다)."""
    s2 = re.sub(r'https?://\S+', 'U' * 23, s)
    n = 0
    for ch in s2:
        ea = unicodedata.east_asian_width(ch)
        n += 2 if ea in ('W', 'F') else 1
    return n


def load(path, default):
    try:
        with open(path, encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return default


def main():
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    game, channel, src = sys.argv[1:4]
    text = sys.stdin.read() if src == '-' else open(src, encoding='utf-8').read()
    rules = load(os.path.join(ROOT, 'core', 'skills', 'lint_rules.json'), {})
    ch = rules.get('channels', {}).get(channel)
    if ch is None:
        sys.exit(f'모르는 채널: {channel} — lint_rules.json에 추가')
    terms = load(os.path.join(ROOT, 'games', game, 'lint_terms.json'), {})
    facts_path = os.path.join(ROOT, 'games', game, 'facts.md')
    facts = open(facts_path, encoding='utf-8').read() if os.path.exists(facts_path) else ''

    errs, warns = [], []
    # 1 길이
    body = text.strip()
    n = x_weight(body) if ch.get('weighted') else len(body)
    if ch.get('max') and n > ch['max']:
        errs.append(f"길이 {n} > 상한 {ch['max']}" + (' (X 가중 길이)' if ch.get('weighted') else ''))
    if ch.get('soft_max') and n > ch['soft_max']:
        warns.append(f"길이 {n} — 권장 {ch['soft_max']} 이하 ({ch.get('soft_note', '')})")
    if ch.get('min_len') and n < ch['min_len']:
        warns.append(f"길이 {n} — 권장 {ch['min_len']} 이상 ({ch.get('min_note', '')})")
    if ch.get('needs_greeting') and not re.search(r'안녕하세요|안녕하십니까|반갑습니다', '\n'.join(body.splitlines()[:3])):
        warns.append('인사로 시작하지 않음 — 반응 상위 글은 인사와 이름으로 시작하는 비율이 높음(research/post-corpus.md)')
    if ch.get('warn_eumseum'):
        ends = [re.sub(r'[\s.!?~…ㅋㅎ]+$', '', s) for s in body.splitlines() if s.strip()]
        eum = [e for e in ends if re.search(r'(음|함|임|됨|짐|봄|듯|같음|있음|없음|했음|됐음)$', e)]
        if ends and len(eum) / len(ends) >= 0.3:
            warns.append(f'음슴체 끝맺음 {len(eum)}줄 — 디시에서 반응 하위에 3~5배 많음. 존댓말 문장이나 명사로 끝나는 목록으로(research/post-corpus.md 2회차)')
    # 2 링크
    if ch.get('no_link') and re.search(r'https?://|www\.', body):
        errs.append('본문에 링크 — 이 채널은 첫 답글에 둔다(운영 규칙 9)')
    # 3 용어
    for bad, good in terms.get('replace', {}).items():
        m = re.search(bad, body)
        if m:
            errs.append(f"용어: '{m.group(0)}' → {good}")
    for bad in terms.get('ban', []):
        m = re.search(bad, body)
        if m:
            errs.append(f"쓰지 않는 말: '{m.group(0)}'")
    # 4 숫자
    for num in sorted(set(re.findall(r'\d[\d,.]*', body))):
        core = num.strip('.,')
        if len(core) >= 2 and core not in facts:
            warns.append(f"숫자 '{core}' 가 facts.md에 없음 — 사실 확인")
    # 5 공통 금지
    for pat, why in rules.get('common_ban', {}).items():
        m = re.search(pat, body)
        if m:
            errs.append(f"{why}: '{m.group(0).strip()}'")
    tags = re.findall(r'(?<!\w)#\w+', body)
    if len(tags) > ch.get('max_hashtags', 3):
        errs.append(f"해시태그 {len(tags)}개 > {ch.get('max_hashtags', 3)}")
    # 5-2 톤(게임 톤앤매너 문서: 이모지 금지·느낌표 절제) — 채널 말투가 정해지기 전이라 경고만
    emo = re.findall(r'[\U0001F300-\U0001FAFF\u2600-\u27BF]', body)
    if emo and ch.get('warn_emoji', True):
        warns.append(f"이모지 {len(emo)}개 — 게임 톤앤매너는 이모지 금지(홍보에도 적용할지 스킬에서 정함)")
    bangs = body.count('!') + body.count('！')
    if bangs > ch.get('max_bang', 1):
        warns.append(f"느낌표 {bangs}개 — 톤앤매너는 진짜 경고에만")
    # 5-2b 줄표 — 한 글에 반복되면 AI 신호(사용자 참고 자료 2026-12-03). 쉼표·마침표로 바꿀 수 있으면 바꾼다
    dashes = len(re.findall(r'[—–]|(?<=\S) - (?=\S)', body))
    if dashes > rules.get('dash_max', 1):
        warns.append(f"줄표 {dashes}개 — 한 글에 반복되면 AI 글로 읽힘. 쉼표·마침표로 바꿀 수 있으면 바꾸기")
    # 5-3 AI 말투(사용자 지정: 수식어 많음·주어 안 뺌·번역투) — 경고만
    for pat, why in rules.get('ai_tone_warn', {}).items():
        hits = re.findall(pat, body)
        if hits:
            warns.append(f"AI 말투 의심 {len(hits)}곳 — {why}")
    # 6 고지
    if ch.get('needs_ai_notice') and terms.get('uses_ai') is not False:
        if not re.search(rules.get('ai_notice_pattern', 'AI'), body):
            warns.append('AI 고지 문구가 안 보임 — 이 채널은 AI를 썼으면 고지 필수 (lint_terms.json uses_ai를 false로 두면 끔)')

    for e in errs:
        print('오류 ', e)
    for w in warns:
        print('경고 ', w)
    print(f'— {channel}: 길이 {n}, 오류 {len(errs)}, 경고 {len(warns)}')
    sys.exit(1 if errs else 0)


if __name__ == '__main__':
    main()
