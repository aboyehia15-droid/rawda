/* روضة الدروس — مدقق التجويد: يحوّل صوت الطالب إلى «الخط الصوتي القرآني» بنموذج HisnLabs Tajweed v2 (Apache-2.0).
   Runs off the main thread: Whisper log-mel (as faster-whisper computes it) → ONNX model → CTC best path. */
const ORT_BASE = "https://cdn.jsdelivr.net/npm/onnxruntime-web@1.20.1/dist/";
let sess = null, PH = null;
const SR = 16000, NFFT = 400, HOP = 160, NMEL = 80, LEAD = Math.round(SR * 0.4);

/* ---- mel filters: faster_whisper.FeatureExtractor.get_mel_filters(16000, 400, 80) (Slaney) ---- */
const MEL = (() => {
  const nb = NFFT / 2 + 1, fft = new Float64Array(nb);
  for (let i = 0; i < nb; i++) fft[i] = i * SR / NFFT;
  const mels = new Float64Array(NMEL + 2), maxMel = 45.245640471924965;
  for (let i = 0; i < NMEL + 2; i++) mels[i] = maxMel * i / (NMEL + 1);
  const fsp = 200 / 3, minLogHz = 1000, minLogMel = minLogHz / fsp, logstep = Math.log(6.4) / 27;
  const fr = mels.map(m => m >= minLogMel ? minLogHz * Math.exp(logstep * (m - minLogMel)) : fsp * m);
  const W = new Float32Array(NMEL * nb);
  for (let m = 0; m < NMEL; m++) {
    const enorm = 2 / (fr[m + 2] - fr[m]);
    for (let k = 0; k < nb; k++) {
      const lower = -(fr[m] - fft[k]) / (fr[m + 1] - fr[m]), upper = (fr[m + 2] - fft[k]) / (fr[m + 2] - fr[m + 1]);
      W[m * nb + k] = Math.max(0, Math.min(lower, upper)) * enorm;
    }
  }
  return W;
})();
const WIN = (() => { const w = new Float32Array(NFFT); for (let n = 0; n < NFFT; n++) w[n] = 0.5 - 0.5 * Math.cos(2 * Math.PI * n / NFFT); return w })();

/* ---- mixed-radix FFT for N = 400 = 2^4 · 5^2 ---- */
function factors(n) { const f = []; for (const p of [2, 5, 3]) while (n % p === 0) { f.push(p); n /= p } if (n > 1) f.push(n); return f }
const FAC = factors(NFFT);
const TW_RE = new Float64Array(NFFT), TW_IM = new Float64Array(NFFT);
for (let k = 0; k < NFFT; k++) { TW_RE[k] = Math.cos(-2 * Math.PI * k / NFFT); TW_IM[k] = Math.sin(-2 * Math.PI * k / NFFT) }
function fftRec(re, im, off, stride, n, fi, oRe, oIm, oOff) {
  if (n === 1) { oRe[oOff] = re[off]; oIm[oOff] = im[off]; return }
  const p = FAC[fi], m = n / p;
  for (let r = 0; r < p; r++) fftRec(re, im, off + r * stride, stride * p, m, fi + 1, oRe, oIm, oOff + r * m);
  const tRe = new Float64Array(p), tIm = new Float64Array(p), step = NFFT / n;
  for (let k = 0; k < m; k++) {
    for (let r = 0; r < p; r++) {
      const a = oRe[oOff + r * m + k], b = oIm[oOff + r * m + k], ti = (r * k * step) % NFFT;
      tRe[r] = a * TW_RE[ti] - b * TW_IM[ti]; tIm[r] = a * TW_IM[ti] + b * TW_RE[ti];
    }
    for (let q = 0; q < p; q++) {
      let sr = 0, si = 0;
      for (let r = 0; r < p; r++) { const ti = (r * q * m * step) % NFFT; sr += tRe[r] * TW_RE[ti] - tIm[r] * TW_IM[ti]; si += tRe[r] * TW_IM[ti] + tIm[r] * TW_RE[ti] }
      oRe[oOff + q * m + k] = sr; oIm[oOff + q * m + k] = si;
    }
  }
}
function logMel(x) {
  // center=True reflect padding, frames of 400 every 160, last frame dropped
  const pad = NFFT / 2, L = x.length, P = new Float32Array(L + 2 * pad);
  for (let i = 0; i < L; i++) P[pad + i] = x[i];
  for (let i = 1; i <= pad; i++) { P[pad - i] = x[Math.min(i, L - 1)]; P[pad + L - 1 + i] = x[Math.max(0, L - 1 - i)] }
  const nF = 1 + Math.floor((P.length - NFFT) / HOP) - 1, nb = NFFT / 2 + 1;
  const out = new Float32Array(NMEL * nF), re = new Float64Array(NFFT), im = new Float64Array(NFFT),
    oRe = new Float64Array(NFFT), oIm = new Float64Array(NFFT), pw = new Float64Array(nb);
  let mx = -Infinity;
  for (let f = 0; f < nF; f++) {
    const o = f * HOP;
    for (let n = 0; n < NFFT; n++) { re[n] = P[o + n] * WIN[n]; im[n] = 0 }
    fftRec(re, im, 0, 1, NFFT, 0, oRe, oIm, 0);
    for (let k = 0; k < nb; k++) pw[k] = oRe[k] * oRe[k] + oIm[k] * oIm[k];
    for (let m = 0; m < NMEL; m++) {
      let s = 0; const row = m * nb;
      for (let k = 0; k < nb; k++) s += MEL[row + k] * pw[k];
      const v = Math.log10(Math.max(s, 1e-10)); out[m * nF + f] = v; if (v > mx) mx = v;
    }
  }
  for (let i = 0; i < out.length; i++) out[i] = (Math.max(out[i], mx - 8) + 4) / 4;
  return { mel: out, T: nF };
}

async function hear(audio, riwaya) {
  const a = new Float32Array(audio.length + 2 * LEAD); a.set(audio, LEAD);
  const { mel, T } = logMel(a);
  const Tn = Math.min(3000, Math.floor(T / 2) * 2);
  const m = new Float32Array(NMEL * Tn);
  for (let r = 0; r < NMEL; r++) m.set(mel.subarray(r * T, r * T + Tn), r * Tn);
  const feeds = { mel: new ort.Tensor("float32", m, [1, NMEL, Tn]), riwaya: new ort.Tensor("int64", BigInt64Array.from([BigInt(riwaya || 0)]), [1]) };
  const res = await sess.run(feeds);
  const lp = res[sess.outputNames[0]], [, Tf, C] = lp.dims, d = lp.data;
  const step = a.length / SR / Tf;
  const out = [], probs = [], times = []; let prev = 0, last = -1;
  for (let t = 0; t < Tf; t++) {
    let bi = 0, bv = -Infinity;
    for (let c = 0; c < C; c++) { const v = d[t * C + c]; if (v > bv) { bv = v; bi = c } }
    if (bi !== 0) { last = t; if (bi !== prev) { out.push(PH[bi - 1]); probs.push(Math.exp(bv)); times.push((t + 0.5) * step - LEAD / SR) } }
    prev = bi;
  }
  times.push(last >= 0 ? (last + 1) * step - LEAD / SR : 0);
  return { heard: out.join(""), probs, times };
}

self.onmessage = async e => {
  const m = e.data;
  try {
    if (m.t === "init") {
      if (typeof ort === "undefined") importScripts((m.ortBase || ORT_BASE) + "ort.wasm.min.js");
      ort.env.wasm.wasmPaths = m.ortBase || ORT_BASE; ort.env.wasm.numThreads = 1;
      PH = m.phonemes;
      sess = await ort.InferenceSession.create(new Uint8Array(m.model), { executionProviders: ["wasm"], graphOptimizationLevel: "all" });
      postMessage({ t: "ready" });
    } else if (m.t === "hear") {
      const t0 = Date.now(); const r = await hear(m.audio, m.riwaya);
      postMessage({ t: "heard", id: m.id, ms: Date.now() - t0, ...r });
    } else if (m.t === "mel") { const r = logMel(m.audio); postMessage({ t: "mel", id: m.id, ...r }) }
    else if (m.t === "melx") { // the model's input exactly as hear() builds it, for the app's own engine
      const a = new Float32Array(m.audio.length + 2 * LEAD); a.set(m.audio, LEAD);
      const { mel, T } = logMel(a); const Tn = Math.min(3000, Math.floor(T / 2) * 2), x = new Float32Array(NMEL * Tn);
      for (let r = 0; r < NMEL; r++) x.set(mel.subarray(r * T, r * T + Tn), r * Tn);
      postMessage({ t: "melx", id: m.id, mel: x, Tn, n: a.length }, [x.buffer]);
    }
  } catch (err) { postMessage({ t: "error", id: m.id, msg: String(err && err.message || err) }) }
};
