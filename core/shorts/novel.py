"""웹소설 연재 틀: 대본 파일 하나 → 영상(게시용) · 유튜브용(맨 앞 표지 0.4초) · 표지 · 캡션 초안(점검기 결과 포함).

사용:
  python3 core/shorts/novel.py games/hell-survive/series/ep02.json            # 전부
  python3 core/shorts/novel.py <대본> --only cover                              # 표지만 (cover · video · caption)
  python3 core/shorts/novel.py <대본> --keep-base                               # 바탕 영상은 그대로 두고 글자층만 다시

대본 파일(JSON) — 문구는 글 세션(글쓰기 스킬 pyeon-post 3-1절)이, 판·컷은 영상 세션이 채운다:
{
  "game": "hell-survive", "no": 2, "name": "다시 내려온 먹이",
  "viewer": {"ep": "#002", "epTitle": "다시 내려온 먹이", "pov": "지하 1층 마왕 시점", "portrait": "ep03_monkey.png", "top": 760},
  "sources": {"B": "out/hell-survive/ep4_boss"},           # 캡처 폴더(frames/·audio.wav·meta.json, 마왕전이면 pos.json)
  "shots": [
    {"src": "B", "a": 890, "b": 960,                         # 원본 프레임 구간 [a, b)
     "crop": {"pair": true, "y": 560} | [x, y],               # pair = 늑대와 마왕 화면 위치의 가운데(pos.json), 아니면 4K 좌표
     "pad": 0,                                                # 끝 장면을 n프레임 멈춤
     "lines": [{"at": 10, "kind": "line", "text": "Lv.30.", "page": 0},     # at = 이 컷 시작부터 프레임(음수 = 앞 컷 끝)
               {"at": "win+30", ...}]}                         # "win"/"dead" = 이 컷 원본에서 이기거나 쓰러진 프레임 기준
  ],
  "end": {"at": 22, "next": "다음 화 · ...", "title": ["먹이에서", "마왕까지"], "sub": "웹 데모 · preytodemonlord.org"},  # at = 마지막 컷 기준
  "cover": {"comp": "CoverShock" | "CoverNovel", "props": {...}},
  "caption": {"instagram": "...", "tiktok": "...", "shorts_title": "..."}
}
문구 안의 {hp:B:1960} 은 그 캡처 1960프레임의 마왕 남은 체력 %로 바뀐다.
결과: out/series/<게임>/epNN/ (작업) · out/series/<게임>/post/ (게시용 파일 이름은 "웹소설 N화 이름 (…)")
"""
import argparse, json, os, re, shutil, subprocess, sys

ROOT = os.path.abspath(os.path.dirname(__file__) + '/../..')
SH = ROOT + '/core/shorts'


def load_meta(path):
    p = os.path.join(ROOT, path, 'meta.json')
    return json.load(open(p)) if os.path.exists(p) else []


def load_pos(path):
    p = os.path.join(ROOT, path, 'pos.json')
    return {r[0]: r for r in json.load(open(p))} if os.path.exists(p) else {}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('script')
    ap.add_argument('--only', choices=['cover', 'video', 'caption'])
    ap.add_argument('--keep-base', action='store_true')
    o = ap.parse_args()
    S = json.load(open(o.script))
    V = S['viewer']
    top = V.get('top', 760)
    key = 'ep%02d' % S['no']
    work = os.path.join(ROOT, 'out/series', S['game'], key)
    post = os.path.join(ROOT, 'out/series', S['game'], 'post')
    os.makedirs(work, exist_ok=True)
    os.makedirs(post, exist_ok=True)
    base_name = f"웹소설 {S['no']}화 {S['name']}"
    metas = {k: load_meta(v) for k, v in S['sources'].items()}
    poss = {k: load_pos(v) for k, v in S['sources'].items()}

    def mark(src, name):
        st = 'win' if name == 'win' else 'dead'
        return next(i for i, m in enumerate(metas[src]) if m.get('st') == st)

    def fill(text, src):
        def hp(m):
            s_, f = m.group(1), int(m.group(2))
            r = metas[s_][f]
            return str(round(r['bhp'] / r['bmax'] * 100))
        return re.sub(r'\{hp:(\w+):(\d+)\}', hp, text)

    # 컷 → EDL, 줄 → 출력 프레임
    shots, lines, cur = [], [], 0
    for s in S['shots']:
        src = s['src']
        c = s.get('crop', [1380, 500])
        if isinstance(c, dict) and c.get('pair'):
            P = poss[src]
            xs = [((P[i][1] + P[i][3]) / 2) * 2 + 1920 for i in range(s['a'], s['b']) if i in P and P[i][3] is not None]
            cx = sum(xs) / len(xs) if xs else 1920
            x, y = max(0, min(3840 - 1080, int(cx - 540))), c.get('y', 560)
        else:
            x, y = c
        e = {'src': S['sources'][src], 'a': s['a'], 'b': s['b'], 'x': x, 'y': y, 'pad': s.get('pad', 0)}
        if s.get('half'):
            e['half'] = True
        shots.append(e)
        for l in s.get('lines', []):
            at = l['at']
            if isinstance(at, str):
                m = re.match(r'(win|dead)([+-]\d+)?$', at)
                at = mark(src, m.group(1)) - s['a'] + int(m.group(2) or 0)
            row = {'at': cur + at, 'page': l.get('page', 0), 'kind': l['kind'], 'text': fill(l['text'], src)}
            if l.get('sub'):
                row['sub'] = fill(l['sub'], src)
            lines.append(row)
        last_start = cur
        cur += s['b'] - s['a'] + s.get('pad', 0)
    E = S['end']
    props = {'total': cur, 'top': top, 'ep': V['ep'], 'epTitle': V['epTitle'], 'pov': V['pov'], 'portrait': V['portrait'],
             'lines': lines, 'end': {'from': last_start + E['at'], 'next': E['next'], 'title': E['title'], 'sub': E['sub']}}
    edl_p, props_p = os.path.join(work, 'edl.json'), os.path.join(work, 'props.json')
    json.dump({'fps': 30, 'top': top, 'shots': shots}, open(edl_p, 'w'))
    json.dump(props, open(props_p, 'w'), ensure_ascii=False)
    print(f'{key}: {len(shots)}컷 {cur}프레임 ({cur / 30:.1f}초), 줄 {len(lines)}개')

    game_mp4 = os.path.join(post, base_name + ' (게시용).mp4')
    yt_mp4 = os.path.join(post, base_name + ' (유튜브용).mp4')
    cover_png = os.path.join(post, base_name + ' 표지.png')

    if o.only in (None, 'video'):
        if not (o.keep_base and os.path.exists(os.path.join(work, 'base.mkv'))):
            subprocess.run([sys.executable, SH + '/novel_cut.py', edl_p, work], check=True, cwd=ROOT)
            for f in os.listdir(work):
                if re.match(r'p\d+\.(mkv|wav)$', f):
                    os.remove(os.path.join(work, f))
        env = dict(os.environ, PROPS=props_p)
        subprocess.run([SH + '/finish.sh', work, 'Novel', game_mp4], check=True, env=env)
        shutil.rmtree(os.path.join(work, 'ov'), ignore_errors=True)
    if o.only in (None, 'cover', 'video'):
        if o.only != 'video' or not os.path.exists(cover_png):
            cp = os.path.join(work, 'cover_props.json')
            json.dump(S['cover']['props'], open(cp, 'w'), ensure_ascii=False)
            subprocess.run(['npx', 'remotion', 'still', S['cover']['comp'], cover_png, f'--props={cp}', '--log=error'], check=True, cwd=SH)
    if o.only in (None, 'video') and os.path.exists(game_mp4):
        sec = S.get('youtube_cover_sec', 0.4)
        ms = int(sec * 1000)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-framerate', '30', '-t', str(sec), '-i', cover_png, '-i', game_mp4,
                        '-filter_complex', f'[0:v]scale=1080:1920,setsar=1,format=yuv420p,fps=30[c];[1:v]fps=30,format=yuv420p,setsar=1[m];[c][m]concat=n=2:v=1:a=0[v];[1:a]adelay={ms}|{ms}[a]',
                        '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', yt_mp4], check=True)
    if o.only in (None, 'caption'):
        cap = S.get('caption', {})
        out = [f'# {base_name} 캡션 초안 (글쓰기 스킬 pyeon-post, 게시는 건별 승인)\n']
        for ch, lint_ch in (('instagram', 'instagram'), ('tiktok', 'instagram'), ('shorts_title', 'shorts_title')):
            if ch not in cap:
                continue
            tmp = os.path.join(work, f'cap_{ch}.txt')
            open(tmp, 'w').write(cap[ch])
            r = subprocess.run([sys.executable, ROOT + '/core/skills/lint.py', S['game'], lint_ch, tmp], capture_output=True, text=True, cwd=ROOT)
            out.append(f'## {ch}\n{cap[ch]}\n\n점검: {r.stdout.strip()}\n')
        open(os.path.join(post, base_name + ' 캡션.md'), 'w').write('\n'.join(out))
    print('결과:', post)


if __name__ == '__main__':
    main()
