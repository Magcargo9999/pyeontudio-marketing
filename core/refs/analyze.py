"""레퍼런스 영상 하나를 분석한다: 컷, 1초 간격 장면표, 음량, 박자, 말소리.
사용: python3 analyze.py r1 [r2 ...]   (r1/ref.mp4가 있는 폴더에서, out/refs/ 아래 권장)
준비: pip install --break-system-packages sherpa-onnx librosa
      받아쓰기 모델(허깅페이스는 막혀 있어 GitHub에서 받음):
      curl -L -o /tmp/w.tar.bz2 https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-whisper-small.tar.bz2 && tar xjf /tmp/w.tar.bz2 -C /tmp
      음악만 있는 구간은 '[두 번째 도전]' 같은 헛말이 나온다 — 말소리가 아니다
"""
import sys, subprocess, json, re, os
import numpy as np, soundfile as sf, librosa

D = '/tmp/sherpa-onnx-whisper-small/'
_rec = None


def rec():
    global _rec
    if _rec is None:
        import sherpa_onnx
        _rec = sherpa_onnx.OfflineRecognizer.from_whisper(
            encoder=D + 'small-encoder.int8.onnx', decoder=D + 'small-decoder.int8.onnx',
            tokens=D + 'small-tokens.txt', language='ko', task='transcribe')
    return _rec


def sh(*a):
    return subprocess.run(a, capture_output=True, text=True).stderr


for r in sys.argv[1:]:
    v = f'{r}/ref.mp4'
    info = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration:stream=width,height,r_frame_rate,codec_type',
                                      '-of', 'json', v], capture_output=True, text=True).stdout)
    dur = float(info['format']['duration'])
    vs = [s for s in info['streams'] if s['codec_type'] == 'video'][0]
    # 컷
    cuts = [float(x) for x in re.findall(r'pts_time:([0-9.]+)', sh('ffmpeg', '-i', v, '-filter:v', "select='gt(scene,0.28)',showinfo", '-f', 'null', '-'))]
    shots = np.diff([0] + cuts + [dur])
    # 장면표: 1초 간격, 칸마다 초 표시
    n = int(dur)
    cols = 6
    for part, start in enumerate(range(0, n, 24)):
        cnt = min(24, n - start)
        sh('ffmpeg', '-y', '-ss', str(start), '-i', v, '-frames:v', '1',
           '-vf', f"fps=1,scale=240:-2,drawtext=text='%{{eif\\:t+{start}\\:d}}s':x=6:y=6:fontsize=22:fontcolor=yellow:box=1:boxcolor=black@0.6,tile={cols}x{(cnt + cols - 1) // cols}",
           '-t', str(cnt), f'{r}/sheet_{part}.jpg')
    # 소리
    sh('ffmpeg', '-y', '-i', v, '-vn', '-ac', '1', '-ar', '16000', f'{r}/a16.wav')
    y, sr = sf.read(f'{r}/a16.wav', dtype='float32')
    rms = librosa.feature.rms(y=y, frame_length=8000, hop_length=8000)[0]
    db = librosa.amplitude_to_db(rms + 1e-6, ref=np.max(rms) + 1e-6)
    tempo = float(np.atleast_1d(librosa.beat.beat_track(y=y, sr=sr)[0])[0]) if np.max(np.abs(y)) > 0.01 else 0
    onset = librosa.onset.onset_detect(y=y, sr=sr, units='time')
    peak = float(np.max(np.abs(y)))
    lufs = re.findall(r'I:\s+(-?[0-9.]+) LUFS', sh('ffmpeg', '-i', v, '-af', 'ebur128', '-f', 'null', '-'))
    # 말소리 (10초씩)
    text = []
    if peak > 0.01:
        for s in range(0, len(y), sr * 10):
            st = rec().create_stream()
            st.accept_waveform(sr, y[s:s + sr * 10])
            rec().decode_stream(st)
            t = st.result.text.strip()
            if t:
                text.append(f'{s // sr:>3}s {t}')
    out = dict(ref=r, dur=round(dur, 1), size=f"{vs['width']}x{vs['height']}", fps=vs['r_frame_rate'],
               cuts=[round(c, 2) for c in cuts], n_shots=len(shots), avg_shot=round(float(np.mean(shots)), 2),
               max_shot=round(float(np.max(shots)), 2), lufs=lufs[-1] if lufs else None, tempo=round(tempo, 1),
               onsets_per_sec=round(len(onset) / dur, 2), loud_halfsec=' '.join(str(int(x)) for x in db),
               speech=text)
    json.dump(out, open(f'{r}/analysis.json', 'w'), ensure_ascii=False, indent=1)
    print(json.dumps({k: out[k] for k in out if k not in ('speech', 'loud_halfsec')}, ensure_ascii=False))
    print('  loud:', out['loud_halfsec'][:240])
    for t in text:
        print('  ', t)
