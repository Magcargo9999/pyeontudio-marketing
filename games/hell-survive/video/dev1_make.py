"""개발 이야기 1편 「이 마왕 소리, 뭘로 만들었을까요?」 — 바탕 영상 · 소리 · 글자층 자료를 한 번에 만든다.
캡처: core/capture/cap_when.py (장면 정의는 dev1-shots.json, v10.95 도트 확인 빌드 + 현재 빌드)
  python3 games/hell-survive/video/dev1_make.py <캡처 폴더> <v10.95 sfxb.ogg> <burp.ogg> <지금 sfxb.ogg> <결과 폴더>
화면은 정수 픽셀 오려내기만(확대 없음). 화면 흔들림 = 그 순간 소리 크기. 어둡게·글자는 글자층(SoundOverlay)에서."""
import json, os, subprocess, sys
import cv2, numpy as np
SR = 48000; FPS = 30
CAP, OLD, BURP, NOW, OUT = sys.argv[1:6]
os.makedirs(OUT, exist_ok=True)

def rd(p, ss=None, t=None):
    c = ['ffmpeg', '-v', 'error'] + (['-ss', str(ss), '-t', str(t)] if ss is not None else []) + ['-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(c, capture_output=True, check=True).stdout, 'f4').copy()
def rate(x, r):
    n = int(len(x) / r); return np.interp(np.arange(n) * r, np.arange(len(x)), x).astype('f4')
def norm(x, pk=.9): return x / (abs(x).max() + 1e-9) * pk
def fade(x, ms=8):
    n = int(SR * ms / 1000); x = x.copy(); x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n); return x

burp = rd(BURP)
S = {'tox': rd(OLD, 61.164, .9742), 'vom': rd(OLD, 165.8277, 1.1), 'fw': rd(OLD, 22.1866, .3666), 'sn': rd(OLD, 125.9849, .3047),
     'whl': rd(OLD, 207.0614, .65), 'new': rd(NOW, 60.9749, 1.1), 'b8': rate(burp, .8), 'b1': burp}
S = {k: fade(norm(v)) for k, v in S.items()}

# 컷: [길이, 장면, 시작 프레임, x, y(시작), y(끝), [소리, 몇 프레임째]]
Y = 800
CUTS = [
 ('hook',   42, 'tox8', 3, 270, Y, Y - 10, ('tox', 1)),
 ('stare',  34, 'wolf8', 0, 270, Y, Y, None),
 ('w1',     44, 'tox6', 40, 270, Y, Y - 14, ('tox', 6)),
 ('w2',     36, 'tox6', 84 - 30, 270, Y - 14, Y - 26, ('b8', 4)),
 ('black',  11, None, 0, 0, 0, 0, None),
 ('reveal', 52, 'tox8', 4, 270, Y, Y, ('b1', 0)),
 ('dub',    46, 'tox4', 2, 270, 880, 880, ('b1', 3)),
 ('vom',    50, 'vft', 0, 270, Y, Y, ('vom', 5)),
 ('fw',     25, 'fw', 17, 440, 560, 560, ('fw', 10)),
 ('sn',     25, 'snk', 8, 60, 392, 392, ('sn', 9)),
 ('whl',    25, 'whl', 16, 540, 560, 560, ('whl', 4)),
 ('why1',   40, 'tox4', 28, 270, 760, 740, None),
 ('why2',   46, 'tox8', 4, 270, Y, Y - 12, None),
 ('why3',   66, 'tox6', 49, 270, Y, Y, None),
 ('now',    64, 'now4', 1, 270, 840, 840, ('new', 3)),
 ('end',    58, 'now4', 65, 270, 480, 470, None)]
total = sum(c[1] for c in CUTS)
A = np.zeros(int(total / FPS * SR) + SR, 'f4'); seg = {}; f = 0; snd = []
for c in CUTS:
    seg[c[0]] = [f, f + c[1]]
    if c[7]:
        k, d = c[7]; g = {'tox': 1., 'b8': 1., 'b1': 1.1, 'new': .95, 'vom': .95}.get(k, .9)
        s = int((f + d) / FPS * SR); A[s:s + len(S[k])] += S[k] * g; snd.append((f + d, k, c[0]))
    f += c[1]
env = np.array([np.sqrt((A[int(i / FPS * SR):int((i + 1) / FPS * SR)] ** 2).mean()) for i in range(total)]); env /= env.max()

# ---- 음악: 앞은 낮은 드론 + 심장 박동, 정체가 밝혀진 뒤는 능청스러운 피치카토 (코드로 만든 원본) ----
T = np.arange(len(A)) / SR; M = np.zeros_like(A); t0 = seg['black'][0] / FPS; t1 = seg['dub'][0] / FPS; tw = seg['now'][0] / FPS; te = total / FPS
dr = sum(np.sin(2 * np.pi * fr * T + 1.3 * np.sin(2 * np.pi * .23 * T + i)) * a for i, (fr, a) in enumerate([(55, .28), (110, .3), (164.8, .2), (116.5, .14)]))
M += dr * .20 * np.clip(T / .3, 0, 1) * (T < t0)
def hit(t, fr, d, g, k=0.):
    n = int(d * SR); s = int(t * SR); tt = np.arange(n) / SR
    x = np.sin(2 * np.pi * (fr * tt + k * (1 - np.exp(-tt * 30)))) * np.exp(-tt * 6 / d); x[:96] *= np.linspace(0, 1, 96); M[s:s + n] += (x * g)[:len(M) - s]
t = .1
while t < t0 - .2: hit(t, 48, .28, .30, 2.); hit(t + .2, 44, .24, .20, 2.); t += .8
def pluck(t, m, g=.16, d=.32):
    fr = 440 * 2 ** ((m - 69) / 12); n = int(d * SR); s = int(t * SR); tt = np.arange(n) / SR
    x = sum(np.sin(2 * np.pi * fr * h * tt) * a * np.exp(-tt * (9 + 5 * h)) for h, a in ((1, 1), (2, .5), (3, .28), (4, .12))); x[:48] *= np.linspace(0, 1, 48)
    M[s:s + n] += (x * g)[:len(M) - s]
B = 60 / 112 / 2; bass = [45, None, 52, None, 44, None, 52, None, 43, None, 50, None, 44, 45, None, None]; top = [None, 60, None, 64, None, 59, None, 64, None, 58, None, 62, 63, None, 64, None]
i = 0; t = t1
while t < te - .75:
    if bass[i % 16]: pluck(t, bass[i % 16], .46, .4)
    if top[i % 16]: pluck(t, top[i % 16], .19)
    i += 1; t += B
pluck(te - .62, 45, .3, .6); pluck(te - .62, 57, .14, .6)
duck = np.interp(T, np.arange(total) / FPS, np.clip(1 - .55 * np.convolve(env, np.ones(3) / 3, 'same'), .4, 1))
mix = A * .8 + M * duck * .48
for q, k, c in snd:
    a, b = int(q / FPS * SR), int(q / FPS * SR) + int(.3 * SR); r = lambda z: 20 * np.log10(np.sqrt((z[a:b] ** 2).mean()) + 1e-9); print(c, '소리-음악 dB', round(r(A * .8) - r(M * duck * .48), 1))
def thud(t, g=.6):
    n = int(.45 * SR); s = int(t * SR); tt = np.arange(n) / SR; mix[s:s + n] += np.sin(2 * np.pi * (46 * tt + 3 * (1 - np.exp(-tt * 28)))) * np.exp(-tt * 9) * g
thud(seg['reveal'][0] / FPS, .5)
mix = mix[:int(total / FPS * SR)]; mix = np.tanh(mix * 1.05)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-ac', '2', f'{OUT}/base.wav'], input=mix.astype('f4').tobytes(), check=True)

# ---- 파형 막대(실제 소리에서) ----
def bars(x, dur_f, bw=.0225):
    n = max(8, round(len(x) / SR / bw)); c = np.array_split(x, n); v = np.array([np.sqrt((s ** 2).mean()) for s in c]); v /= v.max()
    k = int(np.nonzero(v > .05)[0].max()) + 1; return [round(float(q), 3) for q in v[:k]], k / n   # 꼬리의 빈 막대는 뺀다
W = {}
for k, snm, d in (('w1', 'tox', 6), ('w2', 'b8', 4), ('reveal', 'b1', 0)):
    b, q = bars(S[snm], 0); W[k] = {'bars': b, 'at': seg[k][0] + d, 'len': len(S[snm]) / SR * FPS * q}
json.dump({'total': total, 'seg': seg, 'wave': W, 'env': [round(float(e), 3) for e in env], 'ai': True}, open('core/shorts/src/dev1.json', 'w'), ensure_ascii=False)

# ---- 바탕 ----
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1080x1920', '-r', '30', '-i', '-', '-c:v', 'libx264', '-qp', '0', '-preset', 'ultrafast', f'{OUT}/base.mkv'], stdin=subprocess.PIPE)
f = 0; cache = {}
for name, n, sc, s0, x, y0, y1, _ in CUTS:
    N = len(os.listdir(f'{CAP}/{sc}/frames')) if sc else 0
    for i in range(n):
        if sc is None: im = np.zeros((1920, 1080, 3), 'u1')
        else:
            k = min(N - 1, s0 + i); src = cv2.imread(f'{CAP}/{sc}/frames/{k:05d}.jpg')
            a = env[f + i] * (26 if name in ('hook', 'reveal') else 16 if name in ('dub', 'vom', 'fw', 'sn', 'whl') else 8 if name == 'now' else 0)
            dx = int(round(a * np.sin(i * 2.4))); dy = int(round(a * np.cos(i * 3.1)))
            yy = int(np.clip(y0 + (y1 - y0) * i / n + dy, 0, 960)); xx = int(np.clip(x + dx, 0, 540)); im = src[yy:yy + 1920, xx:xx + 1080]
        p.stdin.write(im.tobytes())
    f += n
p.stdin.close(); p.wait()
print(total, round(total / FPS, 2), seg, snd)
