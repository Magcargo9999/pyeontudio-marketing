/* WebAudio 녹음기 — 프레임 단위 캡처에 게임 소리를 맞춰 붙이기 위한 장치 (게임 코드를 고치지 않는다).

   원리
   1) 페이지가 열리기 전에 AudioContext를 "기록용 가짜"로 바꾼다.
      게임이 만드는 오실레이터·게인·필터·버퍼와 그 설정·연결·시작/정지 시각을 전부 기록한다.
   2) 가짜 AudioContext의 currentTime은 캡처 중인 "영상 속 시각"(window.__tape.vt)이다.
      setInterval(배경음 박자 등)과 performance.now(효과음 간격 제한)도 영상 속 시각으로 돌린다.
   3) 캡처가 끝나면 기록을 OfflineAudioContext에 그대로 다시 재생해 WAV로 뽑는다.
   → 화면 프레임과 소리가 정확히 같은 시각에 놓인다. 파일 음원이 아니라 WebAudio로 합성하는 게임에 쓴다.

   capture.py가 쓰는 함수
     __tape.arm()          준비 단계 직전: 가상 타이머·가상 시계를 켠다
     __tape.reset()        준비 단계가 끝난 뒤: 그동안의 기록을 버리고 시각 0부터 다시 잰다
     __tape.advance(sec)   매 프레임 전: 영상 속 시각을 옮기고, 그 사이 끝난 소리·타이머를 처리한다
     __tape.render(sec)    캡처 끝: WAV(base64)와 통계를 돌려준다
*/
(() => {
  const RealAC = window.AudioContext || window.webkitAudioContext;
  const realSetInterval = window.setInterval.bind(window), realClearInterval = window.clearInterval.bind(window);
  const realNow = performance.now.bind(performance);
  const T = window.__tape = { vt: 0, base: 0, armed: false, rec: [], nid: 0, ended: [], timers: new Map(), tid: 900000, nodes: 0 };
  const log = (o) => { if (T.armed) T.rec.push(o); };

  // ---- 가상 시계 ----
  Object.defineProperty(performance, 'now', { configurable: true, value: () => (T.armed ? T.base + T.vt * 1000 : realNow()) });
  window.setInterval = function (fn, ms, ...args) {
    if (!T.armed || typeof fn !== 'function') return realSetInterval(fn, ms, ...args);
    const id = T.tid++; T.timers.set(id, { fn, ms: Math.max(10, ms | 0), next: T.vt * 1000 + Math.max(10, ms | 0), args }); return id;
  };
  window.clearInterval = function (id) { if (T.timers.has(id)) T.timers.delete(id); else realClearInterval(id); };

  // ---- 가짜 AudioParam ----
  function Param(nodeId, name, def) {
    let v = def;
    const p = {
      get value() { return v; }, set value(x) { v = x; log({ k: 'pv', id: nodeId, p: name, v: x }); },
      defaultValue: def, minValue: -3.4e38, maxValue: 3.4e38,
    };
    for (const m of ['setValueAtTime', 'linearRampToValueAtTime', 'exponentialRampToValueAtTime', 'setTargetAtTime', 'cancelScheduledValues', 'cancelAndHoldAtTime', 'setValueCurveAtTime']) {
      p[m] = (...a) => { log({ k: 'pm', id: nodeId, p: name, m, a: a.map(x => (x instanceof Float32Array ? Array.from(x) : x)) }); return p; };
    }
    return p;
  }
  // ---- 가짜 노드 ----
  function Node(kind, params, props) {
    const id = ++T.nid; T.nodes++;
    log({ k: 'new', id, kind });
    const n = { __id: id, numberOfInputs: 1, numberOfOutputs: 1, channelCount: 2 };
    for (const [nm, def] of params) n[nm] = Param(id, nm, def);
    for (const [nm, def] of props) {
      let v = def;
      Object.defineProperty(n, nm, { enumerable: true, get: () => v, set: (x) => { v = x; log({ k: 'sp', id, p: nm, v: x && x.__bid ? { buf: x.__bid } : x }); } });
    }
    n.connect = (dst, ...r) => { log({ k: 'con', id, to: dst && dst.__id !== undefined ? dst.__id : (dst && dst.__param ? dst.__param : 'dest'), r }); return dst; };
    n.disconnect = () => { log({ k: 'dis', id }); };
    n.start = (when = 0, ...r) => { log({ k: 'start', id, when: when || T.vt, r }); };
    n.stop = (when = 0) => {
      const w = when || T.vt; log({ k: 'stop', id, when: w });
      T.ended.push({ at: w, n });
    };
    n.onended = null;
    n.addEventListener = (ev, fn) => { if (ev === 'ended') n.onended = fn; };
    return n;
  }
  class FakeAC {
    constructor() { this.__dest = { __id: 'dest', maxChannelCount: 2 }; this.state = 'running'; this.sampleRate = RealAC ? 44100 : 44100; this.onstatechange = null; }
    get currentTime() { return T.vt; }
    get destination() { return this.__dest; }
    resume() { return Promise.resolve(); } suspend() { return Promise.resolve(); } close() { return Promise.resolve(); }
    createGain() { return Node('gain', [['gain', 1]], []); }
    createOscillator() { return Node('osc', [['frequency', 440], ['detune', 0]], [['type', 'sine']]); }
    createBiquadFilter() { return Node('biquad', [['frequency', 350], ['Q', 1], ['gain', 0], ['detune', 0]], [['type', 'lowpass']]); }
    createBufferSource() { return Node('src', [['playbackRate', 1], ['detune', 0]], [['buffer', null], ['loop', false], ['loopStart', 0], ['loopEnd', 0]]); }
    createDynamicsCompressor() { return Node('comp', [['threshold', -24], ['knee', 30], ['ratio', 12], ['attack', 0.003], ['release', 0.25]], []); }
    createStereoPanner() { return Node('pan', [['pan', 0]], []); }
    createDelay(max) { const n = Node('delay', [['delayTime', 0]], []); log({ k: 'arg', id: n.__id, max }); return n; }
    createWaveShaper() { return Node('shaper', [], [['curve', null], ['oversample', 'none']]); }
    createBuffer(ch, len, sr) {
      const bid = ++T.nid, data = Array.from({ length: ch }, () => new Float32Array(len));
      const b = { __bid: bid, numberOfChannels: ch, length: len, sampleRate: sr, duration: len / sr, getChannelData: (i) => data[i] };
      T.bufs = T.bufs || {}; T.bufs[bid] = { ch, len, sr, data };
      return b;
    }
  }
  window.AudioContext = FakeAC; window.webkitAudioContext = FakeAC;

  T.arm = () => { T.armed = true; T.base = realNow(); };
  T.reset = () => {   // 준비 단계에서 "울린" 소리만 버리고, 계속 쓰이는 노드(볼륨 게인 등)의 생성·연결 기록은 남긴다
    for (const e of T.ended) { try { e.n.onended && e.n.onended({}); } catch (x) {} }   // 게임의 "동시에 울리는 소리 수"가 줄어들게
    const played = new Set(T.rec.filter((r) => r.k === 'start').map((r) => r.id));
    T.rec = T.rec.filter((r) => !played.has(r.id) && r.k !== 'start' && r.k !== 'stop');
    T.vt = 0; T.ended = []; T.base = realNow();
    for (const t of T.timers.values()) t.next = t.ms; };
  T.advance = (sec) => {
    T.vt = sec; const ms = sec * 1000;
    T.ended.sort((a, b) => a.at - b.at);
    while (T.ended.length && T.ended[0].at <= sec) { const e = T.ended.shift(); try { e.n.onended && e.n.onended({}); } catch (x) {} }
    for (const t of T.timers.values()) { let g = 0; while (t.next <= ms && g++ < 50) { try { t.fn(...t.args); } catch (x) {} t.next += t.ms; } }
  };

  // ---- 녹음 재생 → WAV ----
  T.render = async (dur) => {
    const sr = 44100, N = Math.ceil((dur + 0.8) * sr), OC = new OfflineAudioContext(2, N, sr);
    const map = { dest: OC.destination }, bufs = {}; let made = 0, skipped = 0;
    const getBuf = (bid) => {
      if (bufs[bid]) return bufs[bid];
      const b = T.bufs[bid], real = OC.createBuffer(b.ch, b.len, b.sr); for (let i = 0; i < b.ch; i++) real.copyToChannel(b.data[i], i);
      return (bufs[bid] = real);
    };
    const mk = { gain: () => OC.createGain(), osc: () => OC.createOscillator(), biquad: () => OC.createBiquadFilter(), src: () => OC.createBufferSource(),
      comp: () => OC.createDynamicsCompressor(), pan: () => OC.createStereoPanner(), delay: () => OC.createDelay(5), shaper: () => OC.createWaveShaper() };
    for (const r of T.rec) {
      try {
        if (r.k === 'new') { map[r.id] = mk[r.kind](); made++; }
        else if (r.k === 'pv') { map[r.id][r.p].value = r.v; }
        else if (r.k === 'pm') { const a = r.a.map((x) => (Array.isArray(x) ? new Float32Array(x) : x)); map[r.id][r.p][r.m](...a); }
        else if (r.k === 'sp') { map[r.id][r.p] = r.v && r.v.buf ? getBuf(r.v.buf) : r.v; }
        else if (r.k === 'con') { map[r.id].connect(map[r.to]); }
        else if (r.k === 'dis') { map[r.id].disconnect(); }
        else if (r.k === 'start') { map[r.id].start(Math.max(0, r.when)); }
        else if (r.k === 'stop') { map[r.id].stop(Math.max(0, r.when)); }
      } catch (e) { skipped++; }
    }
    const buf = await OC.startRendering();
    const L = buf.getChannelData(0), R = buf.getChannelData(1), n = buf.length;
    let peak = 0; for (let i = 0; i < n; i++) { const a = Math.abs(L[i]), b = Math.abs(R[i]); if (a > peak) peak = a; if (b > peak) peak = b; }
    const ab = new ArrayBuffer(44 + n * 4), v = new DataView(ab), ws = (o, s) => { for (let i = 0; i < s.length; i++) v.setUint8(o + i, s.charCodeAt(i)); };
    ws(0, 'RIFF'); v.setUint32(4, 36 + n * 4, true); ws(8, 'WAVE'); ws(12, 'fmt '); v.setUint32(16, 16, true); v.setUint16(20, 1, true); v.setUint16(22, 2, true);
    v.setUint32(24, sr, true); v.setUint32(28, sr * 4, true); v.setUint16(32, 4, true); v.setUint16(34, 16, true); ws(36, 'data'); v.setUint32(40, n * 4, true);
    let o = 44; for (let i = 0; i < n; i++) { v.setInt16(o, Math.max(-1, Math.min(1, L[i])) * 32767, true); v.setInt16(o + 2, Math.max(-1, Math.min(1, R[i])) * 32767, true); o += 4; }
    const u8 = new Uint8Array(ab); let s = ''; for (let i = 0; i < u8.length; i += 0x8000) s += String.fromCharCode.apply(null, u8.subarray(i, i + 0x8000));
    return { wav: btoa(s), nodes: made, skipped, peak, records: T.rec.length };
  };
})();
